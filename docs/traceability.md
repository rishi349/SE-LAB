# Traceability Matrix: SRS v1.2 → Tests

**Project:** Financial Ledger & Digital Wallet API · **Team:** Paradise
**Baseline:** SRS v1.2 (12 Nov 2026), FR-1 to FR-5
**Last full run:** `pytest -q` → 172 passed (see `docs/testing.md`); `ruff check .` and `ruff format --check .` clean.

How to read this: each FR group is traced to the test files that exercise it. Test files are listed where the test function name is not yet recorded in `docs/testing.md`. Function-level names are given only where `docs/testing.md` already names them. "Gap" means the SRS requirement has no matching test, or the feature is not implemented. Fill in the Status column from your own review before submitting.

Verification codes (from the SRS): U unit · I integration · S system/HTTP · N negative/security.

---

## FR-1: Wallet initialization

| SRS ID | Requirement (short) | Test evidence | Status |
|---|---|---|---|
| FR-1.1 | Create user with unique identifier | `tests/api/test_auth_api.py`, `tests/api/test_users_wallet_api.py` | Covered (file-level) |
| FR-1.2 / 1.10 | Wallet per currency, no duplicates | `tests/integration/test_wallet_lifecycle.py` | Covered (file-level). Note: the build is INR-only, so "multiple currencies" is out of scope |
| FR-1.3 / 1.4 | Unique wallet id, one user, one currency, currency fixed | `tests/integration/test_database.py`, `test_wallet_lifecycle.py` | Covered (file-level) |
| FR-1.5 | New wallet has zero balance | `tests/integration/test_wallet_lifecycle.py`, `tests/api/test_users_wallet_api.py` | Covered (file-level) |
| FR-1.6 | Non-zero balance backed by ledger entries | `tests/integration/test_admin_funding.py`, reconciliation checks after funding | Covered (file-level) |
| FR-1.7 | Wallet creation atomic | `tests/integration/test_wallet_lifecycle.py::test_duplicate_email_rejected_without_creating_anything`, `tests/integration/test_database.py::test_foreign_keys_are_enforced` | Covered |
| FR-1.8 | Wallet response fields | `tests/api/test_users_wallet_api.py` | Covered (file-level) |
| FR-1.9 | Reject unknown user / unsupported currency | `tests/api/test_users_wallet_api.py::test_recipient_lookup_returns_only_id_and_name` (unknown user → 404; currency N/A, INR-only) | Covered |

## FR-2: Idempotent transfers

| SRS ID | Requirement (short) | Test evidence | Status |
|---|---|---|---|
| FR-2.1 / 2.6 / 2.7 | Transfer debits source, credits destination, balanced entries | `integration/test_transfers.py::test_successful_transfer_moves_money_with_debit_and_credit` | Covered |
| FR-2.2 | Idempotency-Key header required | `tests/api/test_transfers_api.py::test_idempotency_key_is_required` | Covered |
| FR-2.3 | Key tied to request fingerprint | `tests/integration/test_idempotency.py` | **Gap**: the test plan says key-only (Phase 2/4) semantics, no fingerprint (see defect DEF-02) |
| FR-2.4 | Same key + same request → no second transfer | `integration/test_idempotency.py`, `api/test_transfers_api.py::test_idempotent_replay_returns_original` | Covered |
| FR-2.5 | Same key + different payload → rejected | none identified | **Gap** (DEF-02) |
| FR-2.8 | Reject same-wallet transfer | `integration/test_transfers.py::test_self_transfer_fails` | Covered |
| FR-2.9 | Reject currency mismatch | none identified | Likely N/A (INR-only), state this in the report |
| FR-2.10 | Reject zero / negative / malformed amounts | `integration/test_transfers.py::test_zero_and_negative_amounts_fail`, `tests/unit/test_validation.py` | Covered |
| FR-2.11 | Reject transfer that makes balance negative | `integration/test_transfers.py::test_insufficient_balance_fails_without_moving_money` | Covered |
| FR-2.12 | Only committed ops recorded as completed | `integration/test_transfers.py::test_failed_attempts_are_persisted_but_create_no_ledger_entries` | Covered |
| FR-2.14 | Concurrent same-key requests → at most one transfer | `tests/integration/test_concurrency.py::test_concurrent_retries_with_one_key_execute_once` | Covered |
| FR-2.15 | Read transaction by id | `tests/api/test_history_admin_api.py`, `tests/integration/test_history.py` | Covered (file-level) |

## FR-3: Concurrent balance mutability

| SRS ID | Requirement (short) | Test evidence | Status |
|---|---|---|---|
| FR-3.1 / 3.2 / 3.3 | Concurrent transfers: no lost updates, no overdraw | `tests/integration/test_concurrency.py` (threads on separate connections, then reconciliation must be clean) | Covered |
| FR-3.4 / 3.5 | One atomic transaction, `BEGIN IMMEDIATE` | `tests/integration/test_concurrency.py`, `test_database.py` | Covered (file-level) |
| FR-3.6 | Lock timeout → retryable error (503 `STORAGE_BUSY`) | `tests/integration/test_database.py` | Confirm a lock-timeout test exists |
| FR-3.7 | No partial reads | none identified | **Gap** |
| FR-3.8 | Injected failure rolls everything back | `tests/integration/test_database.py` | Confirm a failure-injection test exists |
| FR-3.9 | Result equals a valid serial order | `tests/integration/test_concurrency.py` | Covered (file-level) |

## FR-4: Immutable audit trail and reversals

| SRS ID | Requirement (short) | Test evidence | Status |
|---|---|---|---|
| FR-4.1 | Permanent ledger records with required fields | `tests/integration/test_transfers.py`, `test_history.py` | Covered (file-level) |
| FR-4.2 / 4.3 | Committed records not editable or deletable, no such endpoint | `tests/integration/test_database.py::test_ledger_and_transactions_are_immutable`, `tests/integration/test_database.py::test_wallets_and_users_cannot_be_deleted` | Covered |
| FR-4.4 – 4.7 | Reversal transactions, offset entries, no double reversal | none identified | **Gap or not implemented**: no `reversal` module in `app/modules/`. Check ADR-0012 (scope reductions) and say so in the report |
| FR-4.8 | Wallet transaction history | `tests/integration/test_history.py`, `tests/api/test_history_admin_api.py` | Covered |
| FR-4.9 | Stable ordering | `tests/integration/test_history.py::test_history_is_newest_first_with_direction` | Covered |

## FR-5: Ledger reconciliation

| SRS ID | Requirement (short) | Test evidence | Status |
|---|---|---|---|
| FR-5.1 – 5.5 | Admin reconciliation: totals, derived vs stored balance, discrepancies | `tests/integration/test_reconciliation.py` (deliberate corruption, FAILED run) | Covered |
| FR-5.7 | Read-only | `tests/integration/test_reconciliation.py` (read-only proof) | Covered |
| FR-5.8 | Response contents | `tests/integration/test_reconciliation.py` | Covered (file-level) |
| FR-5.6 | Single consistent snapshot | none identified | **Gap** |

## Business rules and NFRs with direct tests

| SRS ID | Rule | Test evidence |
|---|---|---|
| BR-1 / DC-3 | Integer money, no floats | `tests/unit/test_core_utils.py`, `tests/unit/test_validation.py` |
| BR-14 / NFR-SEC-3 | Ownership and admin-only checks | `tests/unit/test_security.py`, `tests/api/test_auth_api.py`, `tests/api/test_users_wallet_api.py` |
| NFR-SEC-1 / 2 | Input validation, negative amounts | `tests/unit/test_validation.py`, `tests/integration/test_transfers.py` |
| API-7 | No internal details in errors | `tests/api/test_transfers_api.py::test_failed_transfer_response_has_no_failure_reason` (related) |
| Rate limiting | Brute-force and abuse protection (added beyond the SRS) | `tests/api/test_rate_limit_api.py` |

## Gaps to state in the report

1. **FR-2.3 / FR-2.5 (fingerprint):** the implementation uses key-only replay. Different-payload reuse is not rejected. Open defect DEF-02.
2. **FR-4.4 – 4.7 (reversals):** no matching module or tests found. Confirm whether this was descoped.
3. **FR-3.7 and FR-5.6 (snapshot reads):** no dedicated test.
4. **FR-2.9 (currency mismatch):** not applicable if INR-only, so say so explicitly.
