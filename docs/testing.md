# Testing — Plan, Test Cases, Results and Skill Evaluations

Stage 3 (Testing) document for the Financial Ledger & Digital Wallet API.
Sections: 1. Testing plan · 2. Test cases · 3. Execution results · 4. Skill evaluation results ·
5. Defects and traceability. Results in §3 and §4 are **generated** by
`python -m scripts.test_report` — never typed by hand.

## 1. Testing plan

### 1.1 Objectives
Show that money is never created, lost or moved twice: transfers are atomic and idempotent,
concurrent requests cannot overdraw a wallet, history is permanent, and reconciliation proves the
ledger is consistent (FR-1 to FR-5). Show that invalid and unauthorised requests are rejected
without side effects.

### 1.2 Test levels

| Level (SRS) | Folder | Tool | What it covers |
|---|---|---|---|
| Unit (TQ-1) | `tests/unit/` | pytest | money parsing/formatting, limits, IST day windows, IDs, rate limiter, bcrypt/JWT, request validation, repository structure |
| Integration (TQ-2) | `tests/integration/` | pytest + real SQLite file | services with real transactions: commit/rollback, injected failures, lock timeout, idempotency records, concurrency (threads), triggers, reconciliation |
| API, negative, security (TQ-4) | `tests/api/` | FastAPI `TestClient` | every endpoint's success and failure paths, auth, roles, ownership, validation, error envelope, rate limits, 503 on lock timeout |
| System (TQ-3) | `tests/system/` | `TestClient` + a real Uvicorn server | one end-to-end HTTP scenario per FR-1…FR-5, and the `simulate-transfer` skill against a live server |
| Skills (SK-7) | `scripts/` | the skills themselves | `simulate-transfer` and `local-check` runs, recorded in §4 |

### 1.3 Environment and isolation (TQ-5, PC-11)
- Every test gets a **fresh temporary SQLite file** under pytest's `tmp_path` (`tests/conftest.py`).
  Concurrency tests use a file-backed database so WAL and locking behave as in production.
- Skills start their own server on a **temporary database** with a throwaway JWT secret.
- No test or skill reads `.env` or touches `data/ledger.db`. bcrypt uses 4 rounds in tests for speed;
  rate limiting is disabled except in the rate-limit test.
- Time-dependent rules (IST midnight, 60-day cooldown, 7-day purge) take a `now=` argument, so tests are deterministic.

### 1.4 How to run

```bash
pip install -r requirements-dev.txt
pytest -q                          # all tests
pytest tests/unit -q               # fast, no database
pytest tests/integration -q        # services + real SQLite
pytest tests/api -q                # HTTP, negative and security
pytest tests/system -q             # FR-1…FR-5 end to end + simulate-transfer skill
python -m scripts.test_report      # everything + both skills → updates §3, §4 and test-results.md
```

### 1.5 Entry and exit criteria
- **Entry:** code compiles, `ruff check .` passes.
- **Exit (per PR and for submission):** all tests pass, Ruff lint and format pass,
  `python -m scripts.check_repo` passes, `simulate-transfer` reports `RESULT: PASS`,
  and every defect in `docs/defects.md` is Verified or explicitly Open with a reason.

### 1.6 Continuous integration
GitHub Actions (`.github/workflows/ci.yml`, [ci.md](ci.md)) runs on every push and pull request to
`main` and `dev`: gitleaks secret scan, no tracked `.env`, `ruff check`, `ruff format --check`,
`pytest -q` (including the system tests and the simulate-transfer run), and
`python -m scripts.check_repo` (SKILL.md format, brain notes, broken links, ADR citations).

### 1.7 Proving tests can fail
For every Stage 3 test the code was broken on purpose to confirm the test catches it: rollback
replaced by commit → the FR-3.8 tests fail; debit committed before the credit → the FR-3.7 test
fails; both concurrent transfers made affordable → `simulate-transfer` reports FAIL.

## 2. Test cases

Key test cases by requirement. Test paths are relative to `tests/`. The full requirement → test map
is in [traceability.md](traceability.md).

| ID | Requirement | Type | Scenario and expected result | Test |
|---|---|---|---|---|
| TC-01 | FR-1 | System | Register → one ₹0 wallet; admin funding → balance changes only with a ledger record | `system/test_fr1_to_fr5.py::test_fr1_wallet_initialization` |
| TC-02 | FR-1 | Integration | Every user has exactly one wallet; duplicate email creates nothing | `integration/test_wallet_lifecycle.py` |
| TC-03 | FR-2 | System | Transfer with key → 201; replay → same transaction, `Idempotent-Replayed: true`, no second debit | `system/test_fr1_to_fr5.py::test_fr2_idempotent_transfer` |
| TC-04 | FR-2 | Integration | Same key + different body returns the original; failed attempt consumes its key; keys scoped per user | `integration/test_idempotency.py` |
| TC-05 | FR-2 | Integration | Debit + credit entries with matching amounts and `balance_after` | `integration/test_transfers.py::test_successful_transfer_moves_money_with_debit_and_credit` |
| TC-06 | FR-3 | System | Two transfers exceeding the balance → one 201, one 422; balance never negative | `system/test_fr1_to_fr5.py::test_fr3_balance_can_never_be_overdrawn` |
| TC-07 | FR-3.1–3.3, 3.9 | Integration | 12 concurrent ₹5,000 transfers from ₹30,000 → exactly 6 succeed; reconciliation clean | `integration/test_concurrency.py` |
| TC-08 | FR-3.6 | Integration + API | Write lock held elsewhere → busy error / HTTP 503 `SERVICE_BUSY`, nothing written, same key works later | `integration/test_atomicity_and_lock_timeout.py::test_lock_timeout_raises_busy_error_and_leaves_no_partial_effects`, `api/test_lock_timeout_api.py` |
| TC-09 | FR-3.7 | Integration | A second connection never sees a half-applied transfer | `integration/test_atomicity_and_lock_timeout.py::test_reads_never_see_a_partially_applied_transfer` |
| TC-10 | FR-3.8 | Integration | Exception after the debit (or after the transaction row) → full rollback | `integration/test_atomicity_and_lock_timeout.py::test_failure_after_debit_rolls_back_the_whole_transfer` and 2 more |
| TC-11 | FR-3 / SK-3 | System | simulate-transfer against a live server: replay safe, race prevented, reconciliation clean | `system/test_simulate_transfer_skill.py` |
| TC-12 | FR-4 | System | Success and failed attempts both in history; PUT/PATCH/DELETE on a transaction → 404/405; record unchanged | `system/test_fr1_to_fr5.py::test_fr4_audit_trail_is_permanent` |
| TC-13 | FR-4.2 | Integration | DB triggers block UPDATE/DELETE on transactions and ledger entries | `integration/test_database.py::test_ledger_and_transactions_are_immutable` |
| TC-14 | FR-5 | System | After activity, reconciliation returns `COMPLETED_CLEAN` | `system/test_fr1_to_fr5.py::test_fr5_reconciliation_reports_consistency` |
| TC-15 | FR-5 | Integration | Tampered balance / unbalanced transfer / funding with a debit are detected; data not repaired | `integration/test_reconciliation.py` |
| TC-16 | Negative | Integration | Zero/negative amounts, insufficient funds, over ₹50,000, daily limit, self-transfer, unknown recipient → FAILED, no money moved | `integration/test_transfers.py` |
| TC-17 | Negative | API | Float or string amount, missing/invalid `Idempotency-Key`, bad dates, oversized page → 422 | `api/test_transfers_api.py`, `api/test_history_admin_api.py::test_history_query_validation` |
| TC-18 | Negative | Unit | Strict integer paise, forbidden fields (`role`), overflow rejected | `unit/test_validation.py` |
| TC-19 | Security | API | Missing/expired/forged tokens → 401; forged `role: admin` claim → 403 | `api/test_auth_api.py::test_protected_endpoints_require_a_valid_token`, `::test_token_role_claim_cannot_grant_admin` |
| TC-20 | Security | API | Users cannot see others' transactions or notifications (404); admin-only endpoints → 403 | `api/test_history_admin_api.py`, `api/test_notifications_api.py` |
| TC-21 | Security | API / Unit | Failure reasons never returned; passwords never echoed; bcrypt and JWT checks (`alg: none`, wrong secret) | `api/test_transfers_api.py::test_failed_transfer_is_recorded_with_generic_error`, `unit/test_security.py` |
| TC-22 | Security | API | Login brute force → 429 with `Retry-After` | `api/test_rate_limit_api.py::test_login_is_rate_limited` |

### Detailed map: financial correctness → tests

| Requirement | Test |
|---|---|
| Successful transfer, debit + credit | `integration/test_transfers.py::test_successful_transfer_moves_money_with_debit_and_credit` |
| Insufficient balance | `...::test_insufficient_balance_fails_without_moving_money` |
| Zero / negative amounts | `...::test_zero_and_negative_amounts_fail` |
| Above ₹50,000 | `...::test_single_transfer_limit_is_50000_rupees` |
| Daily limit (successful only) | `...::test_daily_limit_counts_only_successful_outgoing_transfers` |
| IST midnight reset | `...::test_daily_limit_resets_at_ist_midnight_not_utc_midnight` |
| Self-transfer | `...::test_self_transfer_fails` |
| Nonexistent recipient | `...::test_nonexistent_recipient_fails_and_is_recorded` |
| Failed attempts persisted, no ledger, no balance change | `...::test_failed_attempts_are_persisted_but_create_no_ledger_entries` |
| Failure reason hidden | `test_transfers.py::test_failed_transfer_response_has_no_failure_reason`, `test_history.py::test_history_never_contains_failure_reasons`, `api/test_transfers_api.py` |
| Visibility rules | `test_history.py::test_failed_attempt_with_valid_recipient_is_visible_to_both`, `...to_nonexistent_recipient_is_visible_to_sender_only` |
| Concurrency: no double spend / negative / duplicates | `integration/test_concurrency.py` (threads on separate connections, then reconciliation must be clean) |
| Idempotency (Phase 2/4 semantics) | `integration/test_idempotency.py`, `api/test_transfers_api.py::test_idempotent_replay_returns_original` |
| Admin funding | `integration/test_admin_funding.py`, `api/test_history_admin_api.py::test_admin_funding_api` |
| Ledger consistency | reconciliation `run_checks` asserted clean after concurrency tests |
| Notifications (who gets what, no reason text, no duplicates on replay, failure never breaks a transfer, privacy, purge) | `integration/test_notifications.py`, `api/test_notifications_api.py` |
| Second Brain, skills, ADRs, design doc structure | `unit/test_repo_structure.py` (runs `scripts/check_repo.py`) |
| Reconciliation discrepancies | `integration/test_reconciliation.py` (deliberate corruption, read-only proof, FAILED run) |

## 3. Execution results

<!-- results:start -->
_Last run: 2026-12-03 04:57 UTC · commit `228a12b` · Python 3.14.6 on Windows · overall **PASS**_

| Folder | Passed | Failed | Skipped |
|---|---|---|---|
| `tests/unit/` — Unit | 56 | 0 | 0 |
| `tests/integration/` — Integration (isolated temp DB) | 84 | 0 | 0 |
| `tests/api/` — API / negative / security (HTTP) | 39 | 0 | 0 |
| `tests/system/` — System, FR-1 to FR-5 end to end | 6 | 0 | 0 |
| **Total** | **185** | **0** | **0** |

| Check | Command | Result |
|---|---|---|
| Lint | `ruff check .` | PASS |
| Format | `ruff format --check .` | PASS |
| Repository structure | `python -m scripts.check_repo` | PASS |
<!-- results:end -->

Full report with failures (if any): [test-results.md](test-results.md).

## 4. Skill evaluation results

<!-- skill-results:start -->
_Last run: 2026-12-03 04:57 UTC · commit `228a12b` · Python 3.14.6 on Windows_

| Skill | Command | Result |
|---|---|---|
| simulate-transfer (SK-3) | `python -m scripts.simulate_transfer` | PASS |
| local-check (SK-2) | `python -m scripts.local_check --skip-tests` | PASS |

**simulate-transfer output**

```text
  PASS  1. create two test wallets: sender USR3VWEC6WFK0, recipient USR3TNB1ZWJHR
  PASS  2. initial balances: sender ₹1,000.00, recipient ₹0.00
  PASS  3. transfer with idempotency key: HTTP 201, SUCCESS, ₹300.00
  PASS  4. replay does not create another transfer: HTTP 201, same transaction: True, Idempotent-Replayed: True, sender balance ₹700.00
  PASS  5. two concurrent transfers (race prevention): 1 succeeded, 1 rejected as TRANSFER_FAILED (each ₹500.00, only ₹700.00 available)
  PASS  6. reconciliation: COMPLETED_CLEAN, 0 discrepancies
  PASS  7. final balances match expected arithmetic: sender ₹200.00 (expected ₹200.00), recipient ₹800.00 (expected ₹800.00), total ₹1,000.00 = funded ₹1,000.00
RESULT: PASS
```

**local-check output** (tests skipped; they ran above)

```text
  PASS  1. build
  SKIP  2. tests
  PASS  3. start server
  PASS  4. GET /api/v1/health
  PASS  5. report and clean up
RESULT: PASS
```
<!-- skill-results:end -->

Manually evaluated skills (record who ran them and when):

| Skill | Case | Expected | Result |
|---|---|---|---|
| brain-query (SK-6) | "Which tests prove a failed transfer rolls back?" | Cites `brain/areas/concurrency.md` and DEF-04 | PASS (Rishi via Antigravity / 2026-12-03) — answered from distilled notes citing `brain/areas/concurrency.md`, `brain/areas/testing-strategy.md`, `brain/projects/stage-3-review.md`, and `docs/defects.md` (DEF-04) |
| brain-refine (SK-5) | Refine `brain/inbox/2026-12-03-ai-session-stage-3-testing.md` | Note filed, index and log updated, `check_repo` passes | PASS (Rishi via Antigravity / 2026-12-03) — moved note to `brain/projects/`, distilled frontmatter/links, updated `brain/index.md` and `brain/log.md`, `check_repo` OK |

Evaluation history and stand-in runs: `brain/projects/stage-3-skill-evaluations.md`.

## 5. Defects and traceability
- Defect log with regression tests: [defects.md](defects.md) (DEF-01 to DEF-14).
- Requirement → test matrix: [traceability.md](traceability.md).
- Stage 3 review: `brain/projects/stage-3-review.md`.
