# Defect Log

**Project:** Financial Ledger & Digital Wallet API · **Team:** Paradise

**What this log contains.** These defects were found in the requirements, design and phase prompts before and during implementation, mainly by reviewing the SRS, architecture reference and AI prompts. They are design defects. None of them was observed as a crash. Each entry shows the requirement it violated, the fix, and the regression test that now guards it.

**Evidence rule.** A test is listed as a regression test only if the test file exists in `tests/`. Whether a defect counts as Verified is decided by a passing run (`pytest -q` → 172 passed on the merged `main`), not by the plan. Entries marked Open or Partially verified have no passing test for the full requirement.

| ID | Requirement | Status |
|---|---|---|
| DEF-01 | FR / NFR-SEC-3, BR-14 | Verified |
| DEF-02 | FR-2.3, FR-2.5, BR-10 | **Open** |
| DEF-03 | Database integrity | Partially verified |
| DEF-04 | FR-3.4, NFR-REL-1 | Partially verified |
| DEF-05 | FR-3.1 – 3.3 | Verified |
| DEF-06 | FR-4.2, FR-4.4 – 4.7 | Partially verified |
| DEF-07 | FR-5.7 | Verified |
| DEF-08 | FR-1.5, FR-1.6 | Verified |
| DEF-09 | Account deletion vs. audit trail | Verified |
| DEF-10 | Process | Fixed (no test) |

---

### DEF-01: Authentication not defined consistently
- **Reproduction:** SRS 2.2 says the project statement prescribes no auth model. Early endpoint descriptions treated authentication as optional, so a client could submit any wallet ID as the transfer source.
- **Expected:** every protected route verifies identity, and only the wallet owner can transfer from a wallet (BR-14).
- **Root cause:** the auth mechanism and its enforcement points were never specified.
- **Fix:** JWT (HS256, one-hour expiry), bcrypt hashes, `user` and `admin` roles, authorization checks separate from authentication, ownership check in the transfer service.
- **Regression tests:** `tests/unit/test_security.py`, `tests/api/test_auth_api.py`, `tests/api/test_users_wallet_api.py`. They cover expiry, wrong secret, `alg: none`, forged role claims, admin vs. user, and ownership.
- **Status:** Verified.

### DEF-02: Idempotency under-specified; fingerprint requirement dropped later
- **Reproduction:** send a transfer with key K and amount A, then reuse K with amount B.
- **Expected (SRS BR-10, FR-2.5):** the second request is rejected with `IDEMPOTENCY_KEY_REUSED` and creates no transaction.
- **Actual:** the Phase 2 database and Phase 4 transaction prompts excluded fingerprinting, so the implementation replays by key only. A different payload under the same key returns the original result. It is not rejected.
- **Root cause:** later phase prompts weakened the SRS contract (a phase-consistency defect).
- **Fix so far:** key scope `(scope, idempotency_key)` and replay of the original result. Design note recorded. The fingerprint is not implemented.
- **Regression tests:** `tests/integration/test_idempotency.py` and `tests/api/test_transfers_api.py::test_idempotent_replay_returns_original` cover the replay. **No test covers different-payload rejection.**
- **Status:** **Open.** Either implement and persist a fingerprint, or amend the SRS to approve key-only behaviour. Do not claim BR-10 is met.

### DEF-03: Physical schema left to a later phase
- **Reproduction:** "ledger entries are immutable" was stated, but nothing in the database stopped an `UPDATE` or `DELETE`. Duplicate idempotency keys were not blocked under concurrency.
- **Fix:** a concrete schema contract: foreign keys, positive-amount and direction checks, unique constraints, immutability triggers, and a numbered migration runner.
- **Regression tests:** `tests/integration/test_database.py::test_ledger_and_transactions_are_immutable`, `tests/integration/test_database.py::test_wallets_and_users_cannot_be_deleted`, `tests/integration/test_database.py::test_permanent_user_fields_cannot_change`, `tests/integration/test_database.py::test_foreign_keys_are_enforced`, `tests/integration/test_database.py::test_idempotency_key_unique_per_sender` (and `tests/integration/test_wallet_lifecycle.py::test_duplicate_email_rejected_without_creating_anything` for atomic registration).
- **Status:** Partially verified. Trigger and constraint cases are covered in `test_database.py`; no dedicated rollback test in `test_database.py`.

### DEF-04: Atomicity stated as a rule but no execution contract
- **Reproduction:** if the sender debit commits and the receiver credit or ledger write fails, the database holds half a transfer.
- **Fix:** a shared write helper using `BEGIN IMMEDIATE`, commit only after all writes succeed, rollback on any exception, lock timeout mapped to HTTP 503.
- **Regression tests:** `tests/integration/test_database.py`, `tests/integration/test_transfers.py::test_failed_attempts_are_persisted_but_create_no_ledger_entries`.
- **Status:** Partially verified. No injected-failure rollback test (FR-3.8) or lock-timeout test (FR-3.6) exists in `tests/`.

### DEF-05: Concurrency behaviour imprecise
- **Reproduction:** two transfers read the same balance, both pass the funds check, and together overspend.
- **Fix:** `BEGIN IMMEDIATE`, 5000 ms busy timeout, WAL for file-backed databases, foreign keys on every connection.
- **Regression tests:** `tests/integration/test_concurrency.py` (threads on separate connections, followed by a reconciliation that must be clean).
- **Status:** Verified.

### DEF-06: Immutability and reversal semantics
- **Reproduction:** an old transaction could be "fixed" by editing or deleting its entries, which destroys the audit trail.
- **Fix:** append-only ledger enforced by triggers. A reversal is a new offsetting transaction, and a transaction can be reversed only once.
- **Regression tests:** `tests/integration/test_database.py` (triggers). **No reversal tests found.** There is no `reversal` module in `app/modules/`.
- **Status:** Partially verified. Immutability is tested. Reversals (FR-4.4 – 4.7) appear to be descoped, so say so in the report.

### DEF-07: Reconciliation could mutate data
- **Reproduction:** a reconciliation that repairs balances while checking them hides the underlying fault.
- **Fix:** reconciliation is read-only and reports discrepancies.
- **Regression tests:** `tests/integration/test_reconciliation.py` (deliberate corruption, read-only proof, FAILED run).
- **Status:** Verified.

### DEF-08: Initial funds had no accounting source
- **Reproduction:** giving a new wallet a non-zero balance creates money with no ledger entry.
- **Fix:** funding is recorded as a balanced ledger transaction, with an admin-only credit operation.
- **Regression tests:** `tests/integration/test_admin_funding.py`, `tests/api/test_history_admin_api.py::test_admin_funding_api`.
- **Status:** Verified.

### DEF-09: Account deletion vs. permanent financial history
- **Reproduction:** a cascading delete from user to wallets and entries would destroy history.
- **Fix:** deactivate, wait 7 days, then purge personal data only. No `ON DELETE CASCADE`. Deletion requires a ₹0 balance.
- **Regression tests:** `tests/integration/test_profile_and_deletion.py`, plus `scripts/purge_deactivated_accounts.py` exercised through it.
- **Status:** Verified.

### DEF-10: Document and process defects
- **Reproduction:** table of contents and appendix mismatch, a missing section reference, a TBD list, `[FILL IN - not decided yet]` placeholders left in phase prompts after the stack was chosen, and "stop and ask" rules that blocked work without naming a decision owner.
- **Fix:** a phased architecture reference, stack and decisions carried into each prompt, and a split of fixed requirements, reused decisions and open questions.
- **Regression test:** none (a document defect). `scripts/check_repo.py` checks repository structure.
- **Status:** Fixed.

---

## Defect-fix process

1. Reproduce with the smallest possible test.
2. Identify the violated requirement or invariant.
3. Fix the root cause, not the visible response.
4. Add a regression test.
5. Run unit, integration and API tests.
6. Update the design record if the requirement changed.
