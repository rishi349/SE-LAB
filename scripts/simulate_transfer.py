"""simulate-transfer (SRS SK-3, expected outcome §7.1).

Starts the API on a disposable database and, over HTTP:
  1. creates two test wallets (registers two users) and funds the sender through the admin,
  2. records the initial balances,
  3. executes a transfer with an idempotency key,
  4. replays the same request (must not create a second transfer),
  5. submits two concurrent transfers that together exceed the sender's balance,
  6. runs reconciliation,
  7. reports final balances against the expected arithmetic and the reconciliation status.

Usage:
    python -m scripts.simulate_transfer

Credentials are generated per run and never printed (SK-8). The temporary database is deleted at
the end; your .env and data/ledger.db are never read or modified.
"""

from __future__ import annotations

import json
import os
import secrets
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

from scripts.local_check import ROOT, free_port, stop, wait_until_up

API = "/api/v1"
FUNDING_PAISE = 1_000_00  # ₹1,000.00
TRANSFER_PAISE = 300_00  # ₹300.00
CONCURRENT_PAISE = 500_00  # ₹500.00 each; two together exceed the ₹700 left


@dataclass
class Response:
    status: int
    body: dict
    headers: dict


@dataclass
class Report:
    lines: list[tuple[str, bool, str]] = field(default_factory=list)

    def check(self, name: str, ok: bool, detail: str) -> bool:
        self.lines.append((name, ok, detail))
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}", flush=True)
        return ok

    @property
    def passed(self) -> bool:
        return bool(self.lines) and all(ok for _, ok, _ in self.lines)


class Client:
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url

    def call(
        self, method: str, path: str, body: dict | None = None, token: str | None = None, key=None
    ) -> Response:
        headers = {"Accept": "application/json"}
        data = None
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if key:
            headers["Idempotency-Key"] = key
        request = urllib.request.Request(
            self.base_url + API + path, data=data, headers=headers, method=method
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as resp:  # localhost only
                return Response(resp.status, json.loads(resp.read() or b"{}"), lower(resp.headers))
        except urllib.error.HTTPError as err:
            return Response(err.code, json.loads(err.read() or b"{}"), lower(err.headers))


def lower(headers) -> dict:
    """HTTP header names are case-insensitive; uvicorn sends them in lowercase."""
    return {name.lower(): value for name, value in headers.items()}


def rupees(paise: int) -> str:
    return f"₹{paise // 100:,}.{paise % 100:02d}"


def create_admin_account(database_path: str, password: str) -> str:
    """Admins cannot be created through the API (by design), so seed one in the temp DB."""
    from app.db.connection import connect, init_db
    from app.modules.auth.service import create_admin

    init_db(database_path)
    conn = connect(database_path)
    try:
        email = f"sim-admin-{secrets.token_hex(4)}@example.com"
        create_admin(conn, name="Sim Admin", email=email, password=password, bcrypt_rounds=4)
        return email
    finally:
        conn.close()


def register_and_login(client: Client, name: str, password: str) -> tuple[str, str]:
    email = f"sim-{secrets.token_hex(4)}@example.com"
    reg = client.call(
        "POST", "/auth/register", {"name": name, "email": email, "password": password}
    )
    if reg.status != 201:
        raise RuntimeError(f"register {name} failed: {reg.status} {reg.body}")
    return reg.body["user"]["user_id"], login(client, email, password)


def login(client: Client, email: str, password: str) -> str:
    resp = client.call("POST", "/auth/login", {"email": email, "password": password})
    if resp.status != 200:
        raise RuntimeError(f"login failed: {resp.status} {resp.body}")
    return resp.body["access_token"]


def balance(client: Client, token: str) -> int:
    return client.call("GET", "/wallets/me", token=token).body["balance_paise"]


def run_simulation(client: Client, admin_email: str, password: str) -> Report:
    report = Report()
    admin_token = login(client, admin_email, password)
    sender_id, sender_token = register_and_login(client, "Sim Sender", password)
    recipient_id, recipient_token = register_and_login(client, "Sim Recipient", password)
    report.check(
        "1. create two test wallets", True, f"sender {sender_id}, recipient {recipient_id}"
    )

    fund = client.call(
        "POST",
        "/admin/fundings",
        {"recipient_user_id": sender_id, "amount_paise": FUNDING_PAISE},
        token=admin_token,
        key="sim-fund-" + secrets.token_hex(6),
    )
    start_sender, start_recipient = balance(client, sender_token), balance(client, recipient_token)
    report.check(
        "2. initial balances",
        fund.status == 201 and (start_sender, start_recipient) == (FUNDING_PAISE, 0),
        f"sender {rupees(start_sender)}, recipient {rupees(start_recipient)}",
    )

    key = "sim-transfer-" + secrets.token_hex(6)
    body = {"recipient_user_id": recipient_id, "amount_paise": TRANSFER_PAISE}
    first = client.call("POST", "/transfers", body, token=sender_token, key=key)
    report.check(
        "3. transfer with idempotency key",
        first.status == 201 and first.body.get("status") == "SUCCESS",
        f"HTTP {first.status}, {first.body.get('status')}, {rupees(TRANSFER_PAISE)}",
    )

    replay = client.call("POST", "/transfers", body, token=sender_token, key=key)
    same_id = replay.body.get("transaction_id") == first.body.get("transaction_id")
    replay_flag = replay.headers.get("idempotent-replayed") == "true"
    after_replay = balance(client, sender_token)
    report.check(
        "4. replay does not create another transfer",
        replay.status == 201
        and same_id
        and replay_flag
        and after_replay == start_sender - TRANSFER_PAISE,
        f"HTTP {replay.status}, same transaction: {same_id}, Idempotent-Replayed: {replay_flag}, "
        f"sender balance {rupees(after_replay)}",
    )

    results: list[Response] = []
    barrier = threading.Barrier(2)

    def concurrent_transfer(n: int) -> None:
        barrier.wait()
        results.append(
            client.call(
                "POST",
                "/transfers",
                {"recipient_user_id": recipient_id, "amount_paise": CONCURRENT_PAISE},
                token=sender_token,
                key=f"sim-concurrent-{n}-{secrets.token_hex(6)}",
            )
        )

    threads = [threading.Thread(target=concurrent_transfer, args=(n,)) for n in (1, 2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    succeeded = [r for r in results if r.status == 201]
    failed = [
        r for r in results if r.status == 422 and r.body["error"]["code"] == "TRANSFER_FAILED"
    ]
    report.check(
        "5. two concurrent transfers (race prevention)",
        len(succeeded) == 1 and len(failed) == 1,
        f"{len(succeeded)} succeeded, {len(failed)} rejected as TRANSFER_FAILED "
        f"(each {rupees(CONCURRENT_PAISE)}, only {rupees(after_replay)} available)",
    )

    recon = client.call("POST", "/admin/reconciliation-runs", token=admin_token)
    status = recon.body.get("status")
    report.check(
        "6. reconciliation",
        recon.status == 201 and status == "COMPLETED_CLEAN",
        f"{status}, {recon.body.get('discrepancy_count')} discrepancies",
    )

    end_sender, end_recipient = balance(client, sender_token), balance(client, recipient_token)
    moved = TRANSFER_PAISE + CONCURRENT_PAISE * len(succeeded)
    expected = (FUNDING_PAISE - moved, moved)
    report.check(
        "7. final balances match expected arithmetic",
        (end_sender, end_recipient) == expected and end_sender >= 0,
        f"sender {rupees(end_sender)} (expected {rupees(expected[0])}), "
        f"recipient {rupees(end_recipient)} (expected {rupees(expected[1])}), "
        f"total {rupees(end_sender + end_recipient)} = funded {rupees(FUNDING_PAISE)}",
    )
    return report


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # ₹ on Windows pipes
    password = secrets.token_urlsafe(16)
    with tempfile.TemporaryDirectory(prefix="ledger-simulate-", ignore_cleanup_errors=True) as tmp:
        database_path = str(Path(tmp) / "simulate.db")
        env = {
            **os.environ,
            "DATABASE_PATH": database_path,
            "JWT_SECRET": secrets.token_urlsafe(48),
            "BCRYPT_ROUNDS": "4",
            "RATE_LIMIT_ENABLED": "false",
            "LOG_LEVEL": "WARNING",
        }
        admin_email = create_admin_account(database_path, password)
        port = free_port()
        command = [sys.executable, "-m", "uvicorn", "app.main:create_app", "--factory"]
        command += ["--host", "127.0.0.1", "--port", str(port)]
        server = subprocess.Popen(command, cwd=ROOT, env=env)
        try:
            up, detail = wait_until_up(f"http://127.0.0.1:{port}{API}/health", server)
            if not up:
                print(f"[FAIL] start server: {detail}")
                return 1
            report = run_simulation(Client(f"http://127.0.0.1:{port}"), admin_email, password)
        except Exception as exc:  # report, then still clean up
            print(f"[FAIL] simulation aborted: {exc}")
            return 1
        finally:
            print(stop(server) + "; temporary database deleted")

    print("\nsimulate-transfer summary")
    for name, ok, detail in report.lines:
        print(f"  {'PASS' if ok else 'FAIL':4}  {name}: {detail}")
    print("RESULT: " + ("PASS" if report.passed else "FAIL"))
    return 0 if report.passed else 1


if __name__ == "__main__":
    sys.exit(main())
