"""FR-3.6 (lock timeout → retryable error), FR-3.7 (no partial reads) and FR-3.8 (injected failure
before commit rolls back everything). Closes DEF-04 in docs/defects.md."""

import sqlite3

import pytest

from app.db import connection as db
from app.modules.admin.service import fund_wallet
from app.modules.ledger import service as ledger
from app.modules.reconciliation.service import run_checks
from app.modules.transfers.service import execute_transfer
from tests.helpers import R, balance, count, new_key, snapshot


@pytest.fixture
def pair(make_user, fund):
    a, b = make_user("Asha"), make_user("Ravi")
    fund(a["user_id"], 1_000 * R)
    return a, b


def transfer(conn, a, b, amount, key):
    return execute_transfer(
        conn,
        sender_user_id=a["user_id"],
        recipient_user_id=b["user_id"],
        amount_paise=amount,
        idempotency_key=key,
    )


# ---------------------------------------------------------------- FR-3.6


def test_lock_timeout_raises_busy_error_and_leaves_no_partial_effects(
    conn, settings, pair, monkeypatch
):
    a, b = pair
    monkeypatch.setattr(db, "BUSY_TIMEOUT_MS", 200)  # the configured timeout, shortened
    other = db.connect(settings.database_path)
    before = snapshot(conn)
    key = new_key()
    conn.execute("BEGIN IMMEDIATE")  # another writer holds the lock
    try:
        with pytest.raises(sqlite3.OperationalError, match="locked"):
            transfer(other, a, b, 100 * R, key)
    finally:
        conn.execute("ROLLBACK")
    assert snapshot(conn) == before  # nothing written

    # Retryable: once the lock is free the same request (same key) succeeds exactly once.
    retry = transfer(other, a, b, 100 * R, key)
    assert retry.succeeded and not retry.replayed
    assert balance(conn, a["user_id"]) == 900 * R
    other.close()


# ---------------------------------------------------------------- FR-3.8


def test_failure_after_debit_rolls_back_the_whole_transfer(conn, pair, monkeypatch):
    a, b = pair
    before = snapshot(conn)
    key = new_key()

    def broken_credit(*args, **kwargs):
        raise RuntimeError("injected failure before commit")

    monkeypatch.setattr(ledger, "credit", broken_credit)  # debit runs, credit fails
    with pytest.raises(RuntimeError, match="injected"):
        transfer(conn, a, b, 250 * R, key)
    assert snapshot(conn) == before  # no transaction row, no ledger entry, no balance change
    assert run_checks(conn).discrepancies == []

    monkeypatch.undo()  # failure removed: the same key was not consumed
    retry = transfer(conn, a, b, 250 * R, key)
    assert retry.succeeded and not retry.replayed
    assert (balance(conn, a["user_id"]), balance(conn, b["user_id"])) == (750 * R, 250 * R)


def test_failure_after_transaction_row_rolls_back_the_row(conn, pair, monkeypatch):
    a, b = pair
    txns_before = count(conn, "transactions")

    def broken_debit(*args, **kwargs):
        raise RuntimeError("injected failure before commit")

    monkeypatch.setattr(ledger, "debit", broken_debit)  # transaction row inserted, then failure
    with pytest.raises(RuntimeError):
        transfer(conn, a, b, 10 * R, new_key())
    assert count(conn, "transactions") == txns_before
    assert balance(conn, a["user_id"]) == 1_000 * R


def test_failure_during_admin_funding_rolls_back(conn, admin, make_user, monkeypatch):
    user = make_user()
    before = snapshot(conn)
    key = new_key()

    def broken_credit(*args, **kwargs):
        raise RuntimeError("injected failure before commit")

    monkeypatch.setattr(ledger, "credit", broken_credit)
    with pytest.raises(RuntimeError):
        fund_wallet(
            conn,
            admin_user_id=admin["user_id"],
            recipient_user_id=user["user_id"],
            amount_paise=500 * R,
            idempotency_key=key,
        )
    assert snapshot(conn) == before
    monkeypatch.undo()
    view, replayed = fund_wallet(
        conn,
        admin_user_id=admin["user_id"],
        recipient_user_id=user["user_id"],
        amount_paise=500 * R,
        idempotency_key=key,
    )
    assert view["status"] == "SUCCESS" and not replayed


# ---------------------------------------------------------------- FR-3.7


def test_reads_never_see_a_partially_applied_transfer(conn, settings, pair, monkeypatch):
    a, b = pair
    reader = db.connect(settings.database_path)
    seen = {}
    real_credit = ledger.credit

    def credit_after_peeking(*args, **kwargs):
        # The sender has already been debited inside the open transaction; another
        # connection must still see only committed balances.
        seen["sender"] = balance(reader, a["user_id"])
        seen["recipient"] = balance(reader, b["user_id"])
        return real_credit(*args, **kwargs)

    monkeypatch.setattr(ledger, "credit", credit_after_peeking)
    assert transfer(conn, a, b, 400 * R, new_key()).succeeded
    assert seen == {"sender": 1_000 * R, "recipient": 0}  # before: nothing half-applied
    assert (balance(reader, a["user_id"]), balance(reader, b["user_id"])) == (600 * R, 400 * R)
    reader.close()
