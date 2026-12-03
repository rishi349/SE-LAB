"""local-check (SRS SK-2): build, test, start the server, call a read-only endpoint, report.

Usage:
    python -m scripts.local_check              # all five steps
    python -m scripts.local_check --skip-tests # steps 1, 3, 4, 5 only

Uses a disposable temporary database and a throwaway JWT secret, never your .env values.
The server it starts is always stopped, and the temporary folder deleted, even on failure.
"""

from __future__ import annotations

import argparse
import compileall
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEALTH_PATH = "/api/v1/health"
STARTUP_TIMEOUT_S = 30


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def step_build() -> tuple[bool, str]:
    compiled = all(compileall.compile_dir(ROOT / d, quiet=1) for d in ("app", "scripts"))
    if not compiled:
        return False, "compilation errors (see output above)"
    probe = subprocess.run(
        [sys.executable, "-c", "import app.main"], cwd=ROOT, capture_output=True, text=True
    )
    if probe.returncode != 0:
        return False, "importing app.main failed:\n" + probe.stderr.strip()[-800:]
    return True, "compiled app/ and scripts/, app.main imports"


def step_tests() -> tuple[bool, str]:
    result = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT)
    return result.returncode == 0, f"pytest exit code {result.returncode}"


def get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=3) as response:  # local URL built above
        return json.loads(response.read().decode("utf-8"))


def wait_until_up(url: str, server: subprocess.Popen) -> tuple[bool, str]:
    deadline = time.monotonic() + STARTUP_TIMEOUT_S
    while time.monotonic() < deadline:
        if server.poll() is not None:
            return False, f"server exited early with code {server.returncode}"
        try:
            get_json(url)
            return True, "server is accepting requests"
        except OSError:
            time.sleep(0.3)
    return False, f"server did not respond within {STARTUP_TIMEOUT_S}s"


def stop(server: subprocess.Popen | None) -> str:
    if server is None or server.poll() is not None:
        return "no server running"
    server.terminate()
    try:
        server.wait(timeout=10)
    except subprocess.TimeoutExpired:
        server.kill()
        server.wait(timeout=10)
    return "server stopped"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the local-check skill.")
    parser.add_argument("--skip-tests", action="store_true", help="skip step 2 (pytest)")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows pipes

    results: list[tuple[str, str, str]] = []

    def record(name: str, ok: bool | None, detail: str) -> None:
        label = "SKIP" if ok is None else ("PASS" if ok else "FAIL")
        results.append((label, name, detail))
        print(f"[{label}] {name}: {detail}", flush=True)

    ok, detail = step_build()
    record("1. build", ok, detail)
    if args.skip_tests:
        record("2. tests", None, "skipped (--skip-tests)")
    else:
        ok, detail = step_tests()
        record("2. tests", ok, detail)

    server = None
    with tempfile.TemporaryDirectory(prefix="ledger-local-check-") as tmp:
        port = free_port()
        url = f"http://127.0.0.1:{port}{HEALTH_PATH}"
        env = {
            **os.environ,
            "DATABASE_PATH": str(Path(tmp) / "local-check.db"),
            "JWT_SECRET": secrets.token_urlsafe(48),
            "BCRYPT_ROUNDS": "4",
            "LOG_LEVEL": "WARNING",
        }
        command = [sys.executable, "-m", "uvicorn", "app.main:create_app", "--factory"]
        command += ["--host", "127.0.0.1", "--port", str(port)]
        try:
            server = subprocess.Popen(command, cwd=ROOT, env=env)
            ok, detail = wait_until_up(url, server)
            record("3. start server", ok, f"{detail} (port {port}, temporary database)")
            if ok:
                try:
                    body = get_json(url)
                    ok = body == {"status": "ok"}
                    record("4. GET " + HEALTH_PATH, ok, f"response {body}")
                except OSError as exc:
                    record("4. GET " + HEALTH_PATH, False, f"request failed: {exc}")
            else:
                record("4. GET " + HEALTH_PATH, False, "not attempted, server not running")
        finally:
            stopped = stop(server)
    record("5. report and clean up", True, f"{stopped}; temporary database deleted")

    failed = [name for label, name, _ in results if label == "FAIL"]
    print("\nlocal-check summary")
    for label, name, _ in results:
        print(f"  {label:4}  {name}")
    print("RESULT: " + ("PASS" if not failed else "FAIL (" + ", ".join(failed) + ")"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
