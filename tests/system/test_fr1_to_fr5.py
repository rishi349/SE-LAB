"""System tests: one end-to-end HTTP scenario per functional requirement (SRS TQ-3).

Each test drives the real FastAPI app through HTTP on an isolated temporary database.
The race condition part of FR-3 over a real server is covered by
tests/system/test_simulate_transfer_skill.py.
"""

from tests.api.conftest import API
from tests.helpers import R


def test_fr1_wallet_initialization(api, client, admin_headers):
    """FR-1: registering creates exactly one ₹0 wallet; balance changes only via the ledger."""
    registered = api.register("Asha")
    assert registered["wallet"]["balance_paise"] == 0
    user = registered["user"]
    headers = api.headers(user["email"])
    assert client.get(f"{API}/wallets/me", headers=headers).json()["balance_paise"] == 0

    funding = api.fund(admin_headers, user["user_id"], 500 * R)
    assert funding["type"] == "ADMIN_FUNDING" and funding["status"] == "SUCCESS"
    assert client.get(f"{API}/wallets/me", headers=headers).json()["balance_paise"] == 500 * R
    history = client.get(f"{API}/transactions", headers=headers).json()["items"]
    assert [t["transaction_id"] for t in history] == [
        funding["transaction_id"]
    ]  # backed by a record


def test_fr2_idempotent_transfer(api, client, admin_headers):
    """FR-2: a transfer with a key executes once; a replay returns the same result."""
    sender, hs = api.new_user("Sender")
    recipient, hr = api.new_user("Recipient")
    api.fund(admin_headers, sender["user_id"], 1_000 * R)

    first = api.transfer(hs, recipient["user_id"], 250 * R, key="fr2-key-000001")
    replay = api.transfer(hs, recipient["user_id"], 250 * R, key="fr2-key-000001")
    assert first.status_code == replay.status_code == 201
    assert replay.json()["transaction_id"] == first.json()["transaction_id"]
    assert replay.headers["Idempotent-Replayed"] == "true"
    assert client.get(f"{API}/wallets/me", headers=hs).json()["balance_paise"] == 750 * R
    assert client.get(f"{API}/wallets/me", headers=hr).json()["balance_paise"] == 250 * R

    another = api.transfer(hs, recipient["user_id"], 250 * R, key="fr2-key-000002")
    assert another.status_code == 201
    assert another.json()["transaction_id"] != first.json()["transaction_id"]


def test_fr3_balance_can_never_be_overdrawn(api, client, admin_headers):
    """FR-3: transfers exceeding the balance cannot all succeed; nothing goes negative."""
    sender, hs = api.new_user()
    recipient, _ = api.new_user()
    api.fund(admin_headers, sender["user_id"], 700 * R)

    first = api.transfer(hs, recipient["user_id"], 500 * R)
    second = api.transfer(hs, recipient["user_id"], 500 * R)
    assert first.status_code == 201
    assert second.status_code == 422 and second.json()["error"]["code"] == "TRANSFER_FAILED"
    assert client.get(f"{API}/wallets/me", headers=hs).json()["balance_paise"] == 200 * R


def test_fr4_audit_trail_is_permanent(api, client, admin_headers):
    """FR-4: every attempt is recorded in history and records cannot be changed via the API."""
    sender, hs = api.new_user()
    recipient, hr = api.new_user()
    api.fund(admin_headers, sender["user_id"], 100 * R)
    ok = api.transfer(hs, recipient["user_id"], 40 * R).json()
    failed = api.transfer(hs, recipient["user_id"], 0).json()["error"]["details"]["transaction"]

    history = client.get(f"{API}/transactions", headers=hs).json()["items"]
    ids = [t["transaction_id"] for t in history]
    assert ok["transaction_id"] in ids and failed["transaction_id"] in ids
    assert client.get(f"{API}/transactions/{ok['transaction_id']}", headers=hr).status_code == 200

    path = f"{API}/transactions/{ok['transaction_id']}"
    for method in ("PUT", "PATCH", "DELETE"):
        response = client.request(method, path, headers=hs, json={"amount_paise": 1})
        assert response.status_code in (404, 405)  # no endpoint can edit or delete history
    again = client.get(path, headers=hs).json()
    assert again["amount_paise"] == 40 * R and again["status"] == "SUCCESS"


def test_fr5_reconciliation_reports_consistency(api, client, admin_headers):
    """FR-5: after real activity, reconciliation (read-only) reports a clean ledger."""
    sender, hs = api.new_user()
    recipient, _ = api.new_user()
    api.fund(admin_headers, sender["user_id"], 1_000 * R)
    api.transfer(hs, recipient["user_id"], 300 * R)
    api.transfer(hs, recipient["user_id"], 5_000 * R)  # fails: recorded, no money moves

    run = client.post(f"{API}/admin/reconciliation-runs", headers=admin_headers)
    assert run.status_code == 201
    report = run.json()
    assert report["status"] == "COMPLETED_CLEAN"
    assert report["discrepancy_count"] == 0
    assert report["wallets_checked"] >= 3 and report["transactions_checked"] >= 3
    assert client.get(f"{API}/wallets/me", headers=hs).json()["balance_paise"] == 700 * R
