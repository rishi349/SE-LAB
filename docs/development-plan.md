# Development Plan, Task Breakdown and Traceability

Stage 2 deliverable (SRS §11.2, PC-14). Owners come from the Day 3 work division
(`brain/archive/lab-notes/day-3-open-decisions.md`) and the Git history. **Team: confirm or
correct the owner and status columns before submission.**

## 1. Plan by stage

| Stage | Goal | Key outputs | Status |
|---|---|---|---|
| 1 — Requirements | Agree the baseline | SRS v1.0 (`docs/srs/`), vault, CI skeleton | Done (AGENTS.md, brain-ingest still open) |
| 2 — Design | Architecture, UML/ER, ADRs, skills | `docs/DESIGN.md`, `docs/adr/`, `brain/`, `skills/`, this plan | In review |
| 3 — Testing and CI | CI plan and results, simulate-transfer, defect log | `skills/simulate-transfer`, `docs/test-results.md`, `docs/defects.md`, regression tests | In review |
| 4 — Review | Live demo FR-1…FR-5, release | Release tag, changelog, final evaluations | Later |

## 2. Task breakdown

| # | Task | Owner | Status | Evidence |
|---|---|---|---|---|
| T1 | Project foundation: config, DB schema, core utilities, CI | Rishi | Done | PR #1, `app/core`, `app/db`, `.github/workflows/ci.yml` |
| T2 | Accounts: registration with wallet, login (JWT), profile, deletion | Rohith | Done | PR #1, `app/modules/auth`, `users`, `wallets` |
| T3 | Ledger, transfers with limits and idempotency, admin funding, history | Pranav | Done | PRs #1, #2, `app/modules/ledger`, `transfers`, `admin`, `transactions` |
| T4 | Reconciliation, app entry point, API tests, demo frontend | Pramod | Done | PR #3, `app/modules/reconciliation`, `app/static/demo.html` |
| T5 | Documentation, skills, Obsidian notes | Rishi | Done | PR #3, `docs/` |
| T6 | In-app notifications | Rishi | Done | PRs #4, #5, `app/modules/notifications` |
| T7 | Stage 2: PARA brain, design doc, ADRs, skills, plan | Team | In review | this PR |
| T8 | Run and record Stage 2 skill evaluations | Each member | To do | `brain/projects/stage-2-skill-evaluations.md` |
| T9 | Root `AGENTS.md` (PC-5) | TBD | To do | — |
| T10 | `brain-ingest` skill (SK-4) | TBD | To do | — |
| T11 | GitHub issues for every task, release tags, changelog (PC-8, PC-9) | TBD | To do | — |
| T12 | `simulate-transfer` skill (SK-3) | TBD | Done — real-server evaluation pending | `skills/simulate-transfer`, `tests/system/test_simulate_transfer_skill.py` |
| T13 | FR-3.6 / 3.7 / 3.8 tests (closes DEF-04) | TBD | Done | `tests/integration/test_atomicity_and_lock_timeout.py`, `tests/api/test_lock_timeout_api.py` |
| T14 | Generate test results (`python -m scripts.test_report`) | Each member | To do before submission | `docs/test-results.md` |

## 3. Traceability (requirement → design → code → tests → brain)

GitHub issues do not exist yet (T11); add the issue column once they are created.

| Req | ADR | Code | Tests | Brain note | PR |
|---|---|---|---|---|---|
| FR-1 Wallet initialization | 0007, 0012 | `modules/auth/service.py`, `modules/admin/service.py` | `test_wallet_lifecycle.py`, `test_admin_funding.py` | `areas/admin-funding.md` | #1, #2 |
| FR-2 Idempotent transfers | 0005, 0006, 0009 | `modules/transfers/service.py`, `core/idempotency.py` | `test_idempotency.py`, `test_transfers.py` | `areas/idempotency.md` | #2 |
| FR-3 Concurrency | 0004 | `db/connection.py` | `test_concurrency.py` | `areas/concurrency.md` | #1, #3 |
| FR-4 Immutable audit trail | 0003 | `db/schema.sql` (triggers), `modules/ledger/service.py` | `test_database.py` | `areas/ledger-model.md` | #1 |
| FR-5 Reconciliation | 0011 | `modules/reconciliation/service.py` | `test_reconciliation.py` | `areas/reconciliation.md` | #3 |
| NFR-SEC Security | 0008, 0010 | `core/security.py`, `core/deps.py` | `test_security.py`, `test_auth_api.py` | `areas/security-model.md` | #1 |
| Notifications (added) | 0014 | `modules/notifications/` | `test_notifications.py`, `test_notifications_api.py` | `areas/notifications.md` | #4, #5 |
| PC-1/2/4, SK-1 Brain and skills | — | `scripts/check_repo.py` | `test_repo_structure.py` | `resources/note-schema.md` | this PR |
| SK-2 local-check | 0015 | `scripts/local_check.py` | skill evaluation | `areas/testing-strategy.md` | this PR |
