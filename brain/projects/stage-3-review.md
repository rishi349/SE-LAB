---
title: Stage 3 Review
para: project
status: distilled
tags: [stage-3, review, testing]
requirements: [PC-3, PC-12, PC-13]
updated: 2026-12-03
---
# Stage 3 Review

**Summary:** what testing taught us (PC-3). Every item below happened in this repository; each
member should add their own points before submission.

## What worked
- **Checking that tests can fail.** Before trusting the new FR-3.8 rollback tests we broke
  `write_transaction` on purpose (commit instead of rollback); all three failed. Breaking the
  debit to commit early made the FR-3.7 test fail. A test that cannot fail proves nothing ([[testing-strategy]]).
- **Running the CI checks locally first** caught the Ruff import-sorting difference (DEF-14) before it reached GitHub.
- **Building the skill against the real services** caught a bug in the AI-written `simulate-transfer`
  script on its first run: it read the `Idempotent-Replayed` header with the wrong capitalisation (DEF-11).
- Deliberately breaking an ADR showed the citation checker accepted archived notes (DEF-12).

## What did not work
- **An AI-written test was wrong.** `test_history_is_newest_first_with_direction` assumed Alice's
  history held only her two transfers; the admin funding also appears there and is newer, so the
  test failed on its first run. It was fixed by filtering `direction="OUTGOING"` — the code was right, the test was not.
- **AI-predicted test counts were wrong.** The AI estimated 166 tests after the notifications
  feature; the real run showed 171. Numbers in documents must come from a run, which is why
  `scripts/test_report.py` now writes `docs/test-results.md`.
- **Green CI hid a broken merge (DEF-13).** PR #4 put the notification files in an extra folder;
  CI passed because nothing in `app/` changed. The clue was the test count staying at 145.
- **The AI's sandbox could not run the API tests** (no FastAPI there). They ran for the first time
  on a team laptop. The Stage 3 API tests (`test_lock_timeout_api.py`, `test_simulate_transfer_skill.py`)
  likewise need a team run.

## What should change
- Run `python -m scripts.test_report` before every PR and commit the regenerated `docs/test-results.md`.
- Compare the test count with the expected count in every PR description.
- For every new test, try one deliberate break to confirm it fails.
- Open a GitHub issue for each defect (PC-8); decide DEF-02 (fingerprint) and add an FR-5.6 snapshot test.

## Skill evaluations
See [[stage-3-skill-evaluations]].

## Member notes
- **Sai Rishi Kowsik (`BT2024131`, Phases 1, 3, 5 — Foundation, Security, API):** Executed the full Stage 3 suite on Windows (`185 passed`), verified `simulate-transfer` (7/7 PASS) against a live Uvicorn server, and evaluated `brain-query` and `brain-refine`. Key takeaway: green CI alone is not enough when a merge puts files in the wrong path (DEF-13); checking real test counts and running `local-check` locally caught it.
- **Tharun Sai Pranav (`BT2024168`, Phases 2, 4, 6 — Database, Transactions, Reconciliation):** Verified that `BEGIN IMMEDIATE` locking, `CHECK` constraints, and immutability triggers (`test_database.py`, `test_atomicity_and_lock_timeout.py`) enforce atomicity and block double-spending. Noted that DEF-02 (idempotency payload fingerprinting) remains an explicit open decision vs. the SRS.
- **Pramod (`BT2024145`, Phases 2, 4, 6 — Database, Transactions, Reconciliation):** Confirmed that read-only reconciliation (`test_reconciliation.py`) detects balance tampering and unbalanced ledger entries without mutating data, and noted that a dedicated `FR-5.6` snapshot-isolation test is still a gap in `docs/traceability.md`.
- **Rohith (`IMT2024055`, Phases 7, 8 — Testing & CI/CD):** Built and maintained the layered `pytest` suites (`unit`, `integration`, `api`) and GitHub Actions CI (`gitleaks`, `ruff`, `pytest`). Key takeaway: `scripts/test_report.py` and `scripts/check_repo.py` prevent stale test counts and broken vault/skill links from reaching `main`.
