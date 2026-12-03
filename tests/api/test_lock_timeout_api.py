"""FR-3.6 over HTTP: when the write lock cannot be obtained in time, POST /transfers returns the
documented retryable 503 SERVICE_BUSY and changes nothing."""

from app.db import connection as db
from tests.helpers import R


def test_transfer_returns_503_when_database_is_locked(
    api, client, admin_headers, settings, monkeypatch
):
    a, ha = api.new_user()
    b, _ = api.new_user()
    api.fund(admin_headers, a["user_id"], 100 * R)
    monkeypatch.setattr(db, "BUSY_TIMEOUT_MS", 200)

    locker = db.connect(settings.database_path)
    locker.execute("BEGIN IMMEDIATE")
    try:
        busy = api.transfer(ha, b["user_id"], 10 * R, key="busy-key-0001")
    finally:
        locker.execute("ROLLBACK")
        locker.close()

    assert busy.status_code == 503
    assert busy.json()["error"]["code"] == "SERVICE_BUSY"
    wallet = client.get("/api/v1/wallets/me", headers=ha).json()
    assert wallet["balance_paise"] == 100 * R

    retry = api.transfer(ha, b["user_id"], 10 * R, key="busy-key-0001")  # same key, now free
    assert retry.status_code == 201
    assert "Idempotent-Replayed" not in retry.headers
