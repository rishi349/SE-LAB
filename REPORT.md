# Financial Ledger & Digital Wallet API — Project Report

## 1. Cover & Summary

- **Team Name:** `pardiSE`
- **Repository:** <https://github.com/rishi349/SE-LAB.git>
- **Stack:** Python 3.12 · FastAPI · SQLite (`sqlite3`, direct SQL, no ORM) · JWT (HS256) · bcrypt · Pytest · Ruff · GitHub Actions

| Member | Roll No. | GitHub | Assigned Phases |
|---|---|---|---|
| Sai Rishi Kowsik | `BT2024131` | `rishi349` | Phase 1 (Foundation), Phase 3 (Security & Auth), Phase 5 (API & Interface) |
| Tharun Sai Pranav | `BT2024168` | `Pranavgit2007` | Phase 2 (Database), Phase 4 (Transactions), Phase 6 (Reconciliation) |
| Pramod | `BT2024145` | `Pramod7583` | Phase 2 (Database), Phase 4 (Transactions), Phase 6 (Reconciliation) |
| Rohith | `IMT2024055` | `rohith-vutu` | Phase 7 (Testing & Testability), Phase 8 (CI & Operations) |

**Problem Statement:** Build a reliable, auditable digital wallet and financial ledger REST API where users register with an automatic ₹0 wallet, an admin funds wallets for testing, users transfer money atomically in integer paise within per-transaction (₹50,000) and daily IST (₹1,00,000) limits, and every balance change is backed by an immutable double-entry ledger verifiable via read-only reconciliation.

---

## 2. Scope & Functional Requirement (FR) Status

| Phase / Area | Status | Notes (Coherence with Repo) |
|---|---|---|
| **P1: Backend & Foundation** | **Done** | FastAPI modular monolith (`app/modules/*`), `router → service → SQL` layering, `.env` config (`app/config.py`). |
| **P2: Database Management** | **Partial** | SQLite WAL, FKs, `busy_timeout=10s`, `CHECK` constraints, immutability triggers (`app/db/schema.sql`). *Deviations:* No separate `IdempotencyRecord` table (key lives on `transactions`); no system funding account. |
| **P3: Security & Auth** | **Partial** | JWT HS256 (1h expiry), roles (`user`/`admin`), ownership checks, `.env`/`.gitignore`, safe request logging, gitleaks CI. *Deviation:* Uses **bcrypt** (`app/core/security.py`) instead of Argon2. |
| **P4: Financial Transactions** | **Partial** | Integer paise, `BEGIN IMMEDIATE` atomicity, synchronous transfers, ₹50k/₹1L IST limits, failed attempts recorded without reason, admin funding, concurrency/overflow checks. *Deviations:* No payload fingerprinting on idempotency; no reversal workflow. |
| **P5: API & Interface** | **Done** | `/api/v1` REST endpoints, Pydantic schemas, `USR`/`TXN`/`WAL`/`RUN` IDs, uniform error envelope, OpenAPI (`/docs`), paginated history, `Idempotency-Key` header. |
| **P6: Reconciliation & Audit** | **Done** | Read-only snapshot (`BEGIN` … `ROLLBACK`), 7 integrity checks (`app/modules/reconciliation/service.py`), immutable `reconciliation_runs` & `reconciliation_discrepancies`. |
| **P7: Testing & Testability** | **Done** | Unit, integration, and API tests (`tests/unit`, `tests/integration`, `tests/api`), isolated temp SQLite DBs, DI via FastAPI `Depends`, concurrency, idempotency, security, and corruption tests. |
| **P8: CI & Operations** | **Partial** | GitHub Actions (`.github/workflows/ci.yml`) runs `gitleaks`, `.env` check, `ruff check`, `ruff format --check`, and `pytest -q`; `/api/v1/health` and request logging exist. CI also runs `python -m scripts.check_repo` (SKILL.md, brain notes, broken links, ADR citations). *Not done:* DB backup/restore docs, release tags/changelog. |
| **P9: Architecture & Docs** | **Done** | `docs/DESIGN.md` (architecture, UML, ER diagrams), 15 ADRs in `docs/adr/`, `docs/traceability.md`, `docs/defects.md`, PARA Second Brain in `brain/`, skills in `skills/` (`brain-refine`, `brain-query`, `local-check`, `simulate-transfer`). *Not done:* root `AGENTS.md`, `brain-ingest` skill. |
| **P10: In-App Notifications** *(Added)* | **Done** | `app/modules/notifications/`, 4 endpoints, best-effort post-commit writes, bell UI in `app/static/demo.html`. Email/SMS/push and WebSockets/SSE remain out of scope. |

---

## 3. Architecture & Key Design Decisions

The application is a **modular monolith** (`app/main.py`) with 9 feature modules (`auth`, `users`, `wallets`, `transfers`, `transactions`, `ledger`, `admin`, `reconciliation`, `notifications`). Routers handle HTTP only; services contain business rules and parameterized `sqlite3` SQL with zero FastAPI imports, allowing scripts (`create_admin.py`, `purge_deactivated_accounts.py`) to reuse the exact same logic.

**Key Architectural Decisions (see `docs/decisions.md`):**
- **Integer Paise Everywhere (D-core):** All money is stored and validated as `int` (`bool` and `float` rejected), eliminating floating-point rounding bugs.
- **`BEGIN IMMEDIATE` Write Serialization (D3):** Every money-moving operation acquires SQLite's single write lock before reading balances, preventing double-spend and daily-limit race conditions.
- **Database-Enforced Immutability (D22):** SQLite triggers block `UPDATE`/`DELETE` on `transactions`, `ledger_entries`, and reconciliation tables, plus `CHECK (balance_paise >= 0)` as defense-in-depth.
- **Unique Idempotency on `transactions` (D1–D2):** `UNIQUE(sender_user_id, idempotency_key)` prevents duplicate execution at the DB level without a separate table.
- **No System Funding Account (D5):** Admin funding writes a single `CREDIT` ledger entry (`ADMIN_FUNDING`); reconciliation verifies `SUM(wallet balances) == SUM(successful admin funding)`.
- **Best-Effort Post-Commit Notifications (D27–D29):** Notifications write in a separate short transaction *after* `COMMIT` with errors swallowed, and messages are built on read so purged users display as `"a deleted user"`.

---

## 4. Testing & Quality of AI-Generated Code

- **Test Suite:** results are generated, not typed: `python -m scripts.test_report` writes [`docs/test-results.md`](docs/test-results.md) (per-folder pass/fail, Ruff, structure check). Three layers:
  - *Unit (`tests/unit/`):* Money formatting (`format_inr`), IST day boundaries, ID generation, rate limiter, password hashing, input validation.
  - *Integration (`tests/integration/`):* Atomic transfers, daily IST limits, concurrency races, idempotency replays, account deactivation & 7-day purge, reconciliation discrepancy detection, notification isolation.
  - *API (`tests/api/`):* Auth, ownership/404 privacy, rate limits, error envelopes, `/demo` page, 503 `SERVICE_BUSY` on lock timeout.
  - *System (`tests/system/`):* one end-to-end HTTP scenario per FR-1…FR-5, and the `simulate-transfer` skill run against a live server.
- **Stage 3 additions:** FR-3.6 (lock timeout), FR-3.7 (no partial reads) and FR-3.8 (injected failure rolls back) now have tests in `tests/integration/test_atomicity_and_lock_timeout.py`. Each was checked by deliberately breaking the code (rollback replaced by commit; debit committed early) and confirming the test fails. Defects and their regression tests: [`docs/defects.md`](docs/defects.md) (DEF-01 to DEF-14).
- **Quality Assessment of AI-Generated Code:** AI-generated modules were clean, well-typed, and adhered to layer separation (`service.py` free of FastAPI imports). However, AI occasionally introduced subtle mismatches against our checklist (e.g., choosing `bcrypt` when the early plan listed Argon2, or omitting payload fingerprinting in idempotency) and required human verification on SQLite transaction boundaries (`isolation_level=None` with explicit `BEGIN IMMEDIATE`) and Ruff import-sorting rules.

---

## 5. Agent Skills & Second Brain Usage

- **Agent Skills required by the SRS (`skills/`):** `brain/brain-refine` (SK-5), `brain/brain-query` (SK-6), `local-check` (SK-2, runs `scripts/local_check.py`), `simulate-transfer` (SK-3, runs `scripts/simulate_transfer.py`). Evaluations: `brain/projects/stage-2-skill-evaluations.md`, `brain/projects/stage-3-skill-evaluations.md`.
- **Developer skills (`.claude/skills/`):**
  1. `add-endpoint` — standardizes new router/schema/service additions under `/api/v1` with auth and error-envelope conventions.
  2. `financial-change-checklist` — enforces integer paise, `BEGIN IMMEDIATE` locking, ledger invariants, and reconciliation impact before modifying money flows.
  3. `investigate-reconciliation` — structured workflow for diagnosing `COMPLETED_WITH_DISCREPANCIES` reports.
  4. `run-checks` — runs `ruff check .`, `ruff format --check .`, and `pytest -q` before commits.
- **Second Brain (`brain/`, PARA):** `index.md`, `log.md`, and notes in `projects/` (stage checklists, reviews, evaluations), `areas/` (ledger model, transfer flow, idempotency, concurrency, reconciliation, security, notifications…), `resources/` (glossary, design evolution, ADR index, note schema) and `archive/` (old design drafts). Every ADR and skill cites at least one distilled note (PC-4), enforced in CI.

---

## 6. AI-Assisted Development

- **Where It Helped:** Rapidly scaffolding boilerplate (Pydantic schemas, FastAPI routers, comprehensive pytest fixtures, and `demo.html`), generating thorough edge-case tests (concurrency, IST midnight boundary, DB trigger checks), and keeping `docs/` synchronized with code changes.
- **Where It Went Wrong:**
  1. Early design docs (`SE-day3.md`) and checklist items diverged from implementation choices (e.g., Argon2 vs. bcrypt, `IdempotencyRecord` table vs. column on `transactions`).
  2. Ruff formatting/import-sorting failed in CI until first-party packages were explicitly pinned (`b90c8ae`).
  3. Notification files were initially placed in a nested folder and had to be moved and activated in a follow-up fix PR (`#5`).
- **Stage 3 testing lessons** (details in `brain/projects/stage-3-review.md`):
  1. *An AI-written test was wrong:* `test_history_is_newest_first_with_direction` assumed a user's history held only their two transfers, but the earlier admin funding also appears; the test failed on first run and was fixed by filtering to outgoing transfers. The code was right; the test was not.
  2. *AI-predicted numbers were wrong:* the AI expected 166 tests after notifications; the run showed 171. Test counts in documents now come only from `scripts/test_report.py`.
  3. *A test run caught an AI bug:* the first `simulate-transfer` script failed its replay check on every run because it read a response header with the wrong capitalisation (DEF-11).
  4. *Green CI hid a broken merge:* PR #4 placed the notification files in an extra folder; CI passed because nothing in `app/` changed. The test count staying at 145 was the clue (DEF-13).
  5. *Limits of the AI's environment:* the AI could not run the API tests (no FastAPI in its sandbox); they were first run on a team laptop.
- **Instance of Human Need:** Deciding **not** to expose internal `failure_code` values in `TRANSFER_FAILED` responses or notifications, and enforcing that notification failures must never roll back a committed financial transfer—requiring human product/security judgment rather than default CRUD error reporting.

---

## 7. Team Process & Contributions

- **Communication:** GitHub PRs/branches (`dev` → `main` via PRs #1–#5), shared `SE day1.md`–`SE-day3.md` planning notes, and direct team syncs for phase handoffs.
- **Contribution Table:**

| Member | Role | Commits (`origin/main`) | Key Contributions |
|---|---|---|---|
| **Sai Rishi Kowsik** (`BT2024131` / `rishi349`) | Backend, Security & API Lead (Phases 1, 3, 5) | 13 (`rishi349` 12 + `Sai Rishi Kowsik` 1) | Project setup, JWT/bcrypt auth, user/wallet/API endpoints, PR merges (#1–#5), notification activation |
| **Tharun Sai Pranav** (`BT2024168` / `Pranavgit2007`) | Database, Transactions & Reconciliation (Phases 2, 4, 6) | 6 | SQLite schema/triggers, ledger & transfer engine, reconciliation logic, design notes |
| **Pramod** (`BT2024145` / `Pramod7583`) | Database, Transactions & Reconciliation (Phases 2, 4, 6) | 3 | Schema constraints, transfer validation, reconciliation & design docs |
| **Rohith** (`IMT2024055` / `rohith-vutu`) | Testing & CI/CD Lead (Phases 7, 8) | 4 | Unit/integration/API test suites, GitHub Actions CI (`ruff`, `pytest`, `gitleaks`) |

- **Disagreements:** Resolved REST vs. GraphQL for auth/API (chose REST for simplicity and OpenAPI support, documented in `SE-day3.md`) and whether to implement a full reversal/system-account model vs. immutable forward-only transfers (chose immutable forward-only transfers + admin funding).

---

## 8. Challenges

- **Technical:** Preventing double-spend and daily-limit races in SQLite (solved via `BEGIN IMMEDIATE` + `CHECK (balance_paise >= 0)`); handling IST (`Asia/Kolkata`) calendar-day boundaries cleanly in UTC storage.
- **Team & Coordination:** Syncing `dev`, `main`, and feature branches across multiple contributors led to merge commits and a follow-up fix PR (`#5`) to activate notifications properly.
- **AI-Related:** Keeping early planning checklists aligned with evolving code decisions, and catching subtle CI/lint mismatches (`pyproject.toml` Ruff config) that AI didn't anticipate locally.

---

## 9. Learnings & Individual Reflections

- **Architectural Takeaways:** Financial systems require database-level invariants (`CHECK` constraints, immutability triggers, `UNIQUE` idempotency keys) rather than relying solely on application-layer checks.
- **Sai Rishi Kowsik:** Learned how modular monolith boundaries and strict auth/ownership checks (404 vs. 403) protect financial APIs without over-engineering microservices.
- **Tharun Sai Pranav & Pramod:** Learned how `BEGIN IMMEDIATE` locking and double-entry ledger invariants (`credits - debits == balance`) make reconciliation straightforward and verifiable.
- **Rohith:** Learned how isolated temporary databases and automated CI (`gitleaks` + `ruff` + `pytest`) catch regressions and secret leaks early.

---

## 10. Limitations & Future Work

- **Limitations:** Single-writer SQLite throughput limit; in-memory rate limiter resets on process restart; best-effort notifications are not guaranteed-delivery (no transactional outbox) and not real-time (no WebSockets/SSE); no transfer reversal endpoint; no Argon2 migration.
- **Future Work:** Migrate to PostgreSQL + Redis rate limiting for multi-worker scaling, add transactional outbox + SSE/WebSockets for real-time notifications, add an FR-5.6 reconciliation-snapshot test, decide the idempotency fingerprint question (DEF-02), add `AGENTS.md` and the `brain-ingest` skill, and document DB backup/restore procedures.
