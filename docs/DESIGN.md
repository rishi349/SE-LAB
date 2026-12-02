# Financial Ledger & Digital Wallet API — Design Document

| | |
|---|---|
| Version | 2.0 (Stage 2 — Design) |
| Date | 2026-12-02 |
| Status | Final for Stage 2; reflects the implemented system on `main` |
| Team | Rishi, Rohith, Pranav, Pramod |
| Baseline | SRS v1.0 ([srs/SRS-v1.0.md](srs/SRS-v1.0.md)) and the finalized design choices |
| Supersedes | `SE-DESIGN.md`, `updated SE desiign.md`, `SE day1–3.md` (now in `brain/archive/`) |

This is the single design document for the project. Detailed references stay in separate files
and are linked where relevant: [API](api.md), [Database](database.md),
[Financial flows](financial-flows.md), [Security](security.md), [Testing](testing.md),
[CI](ci.md), [Notifications](notifications-design.md). Decisions are recorded as ADRs in
[adr/](adr/README.md); background knowledge is in the Second Brain (`brain/`).

**Contents**
1. Overview · 2. Requirements summary · 3. System architecture · 4. UML diagrams ·
5. Data design and ER diagram · 6. API design · 7. Key mechanisms · 8. Testing and CI ·
9. Decisions · 10. Changes from earlier drafts · 11. Known limitations

---

## 1. Overview

A REST backend for digital wallets. Users register (a ₹0 wallet is created automatically), an
admin funds wallets for testing, users send money to each other, and every movement is recorded
in an immutable double-entry ledger that an admin can reconcile at any time. A small demo web
page and in-app notifications sit on top of the same API.

**Central correctness goal:** money is never created, lost or moved twice because of concurrent
requests, failures or retries.

**Scope:** one INR wallet per user, transfers with limits, idempotency, failed-attempt history,
admin funding, reconciliation, account deletion, in-app notifications.
**Out of scope:** multi-currency, reversals, wallet freeze, email/SMS/push, refresh tokens,
scheduled jobs, external payment gateways (see §10 and [ADR-0012](adr/0012-scope-reductions.md)).

## 2. Requirements summary

| ID | Requirement | How the design meets it | ADR |
|---|---|---|---|
| FR-1 | Wallet initialization | Wallet created in the same DB transaction as the user, balance ₹0; funding by admin | [0007](adr/0007-admin-funding-credit-only.md), [0012](adr/0012-scope-reductions.md) |
| FR-2 | Idempotent transfers | `Idempotency-Key` stored with `UNIQUE(sender, key)`; replay returns stored result | [0005](adr/0005-idempotency-key-on-transaction.md) |
| FR-3 | Safe concurrent balance changes | `BEGIN IMMEDIATE` before any read; three layers prevent negative balances | [0004](adr/0004-begin-immediate-concurrency.md) |
| FR-4 | Immutable audit trail | Append-only transactions and ledger entries enforced by triggers (reversals descoped) | [0003](adr/0003-immutable-double-entry-ledger.md) |
| FR-5 | Ledger reconciliation | Admin-run, read-only checks with stored reports | [0011](adr/0011-read-only-reconciliation.md) |
| BR-1 | No floating point | Integer paise everywhere | [0002](adr/0002-integer-paise.md) |
| Limits | ₹50,000/transfer, ₹1,00,000/IST day | Checked under the write lock; successful outgoing only | [0009](adr/0009-ist-daily-limit.md) |
| NFR-SEC | Authentication and privacy | bcrypt, 1-hour JWT, roles from DB, ownership checks, hidden failure reasons | [0008](adr/0008-jwt-bcrypt-db-roles.md), [0006](adr/0006-persist-failed-attempts-hide-reasons.md) |
| NFR-MNT-1 | Separated layers | router / service / persistence per module | [0001](adr/0001-modular-monolith-fastapi-sqlite.md) |
| PC-10/11 | CI and isolated tests | GitHub Actions; fresh temp DB per test | [0015](adr/0015-ci-pipeline-and-branching.md) |

## 3. System architecture

### 3.1 Context

```mermaid
flowchart LR
    user([Wallet user]) -->|browser| demo[Demo page /demo]
    admin([Admin / tester]) -->|browser or HTTP client| demo
    user -->|HTTP client, Swagger /docs| api
    admin --> api
    demo -->|JSON over HTTP, JWT| api[Financial Ledger API<br/>FastAPI on Uvicorn]
    api -->|sqlite3, SQL| db[(SQLite file<br/>WAL mode)]
    ci[GitHub Actions CI] -.->|ruff, pytest, gitleaks,<br/>check_repo| repo[(GitHub repository)]
    script[Admin scripts<br/>create_admin, purge] --> db
```

### 3.2 Components (modular monolith)

Each module has `router.py` (HTTP only), `service.py` (business rules + SQL, no FastAPI imports)
and `schemas.py` (Pydantic). Only the ledger service changes balances.

```mermaid
flowchart TB
    clients[Clients: demo page /demo, Swagger /docs, HTTP tools]
    subgraph routers["HTTP layer: routers (parse request, call service, shape response)"]
        direction LR
        r1[auth] ~~~ r2[users] ~~~ r3[wallets] ~~~ r4[transfers] ~~~ r5[transactions] ~~~ r6[notifications] ~~~ r7[admin] ~~~ r8[reconciliation]
    end
    core["app/core: deps (JWT, role from DB, rate limit, DB connection), security (bcrypt, JWT), errors, money, clock, ids, idempotency"]
    subgraph services["Service layer: business rules + SQL, no FastAPI imports"]
        direction LR
        s1[auth] ~~~ s2[users] ~~~ s3[wallets] ~~~ s4[transfers] ~~~ s5[transactions] ~~~ s6[admin] ~~~ s7[reconciliation]
    end
    ledger["ledger.service: the only code that changes balances"]
    notif["notifications.service: written after commit, best-effort"]
    conn["db.connection: write_transaction = BEGIN IMMEDIATE"]
    db[("SQLite file: tables, CHECKs, triggers (schema.sql)")]
    clients --> routers
    routers --> core
    routers --> services
    services -->|transfers, admin funding| ledger
    services -.->|after commit| notif
    services --> conn
    ledger --> conn
    notif --> conn
    conn --> db
```

### 3.3 Deployment

```mermaid
flowchart LR
    subgraph Laptop["Developer machine or demo laptop"]
        browser[Browser] -->|http://127.0.0.1:8000| uv[Uvicorn process<br/>app.main:create_app]
        uv --> file[(data/ledger.db)]
        env[.env<br/>JWT_SECRET, DATABASE_PATH] -.-> uv
    end
    subgraph GitHub
        actions[Actions runner<br/>Ubuntu, Python 3.12] --> tmpdb[(temp test DBs)]
    end
```

Configuration comes from environment variables (`.env`, never committed). One process, one
database file; HTTPS would be added by a reverse proxy outside local development.

## 4. UML diagrams

### 4.1 Use cases

```mermaid
flowchart LR
    U([User])
    A([Admin])
    U --- UC1((Register and login))
    U --- UC2((View wallet and balance))
    U --- UC3((Send money))
    U --- UC4((View transaction history))
    U --- UC5((View and read notifications))
    U --- UC6((Edit name / delete account))
    U --- UC7((Look up recipient by User ID))
    A --- UC1
    A --- UC8((Find user by User ID))
    A --- UC9((Fund a user's wallet))
    A --- UC10((Run and view reconciliation))
    UC3 -. includes .-> UC11((Idempotency check))
    UC3 -. includes .-> UC12((Limit and balance checks))
```

### 4.2 Class diagram (services and domain records)

```mermaid
classDiagram
    direction LR
    class User {
        +user_id: str
        +email: str
        +name: str
        +role: user | admin
        +status: ACTIVE | DEACTIVATED | DELETED
    }
    class Wallet {
        +wallet_id: str
        +user_id: str
        +balance_paise: int
    }
    class Transaction {
        +transaction_id: str
        +type: TRANSFER | ADMIN_FUNDING
        +status: SUCCESS | FAILED
        +amount_paise: int
        +idempotency_key: str
        -failure_code: str
    }
    class LedgerEntry {
        +entry_type: DEBIT | CREDIT
        +amount_paise: int
        +balance_after_paise: int
    }
    class Notification {
        +type: str
        +is_read: bool
    }
    class ReconciliationRun {
        +run_id: str
        +status: str
        +discrepancy_count: int
    }
    class AuthService {
        +register_user()
        +create_admin()
        +login() token
    }
    class TransferService {
        +execute_transfer() TransferOutcome
        -_failure_reason()
        +successful_outgoing_today()
    }
    class LedgerService {
        +find_by_idempotency_key()
        +insert_transaction()
        +debit()
        +credit()
    }
    class AdminService {
        +search_user_by_id()
        +fund_wallet()
    }
    class NotificationService {
        +notify_transaction()
        +list_notifications()
        +mark_read()
        +mark_all_read()
    }
    class ReconciliationService {
        +run_reconciliation()
        +run_checks() CheckResult
        +get_report()
    }
    User "1" -- "1" Wallet : owns
    User "1" -- "*" Transaction : sends
    Transaction "1" -- "0..2" LedgerEntry : records
    Wallet "1" -- "*" LedgerEntry : changed by
    User "1" -- "*" Notification : receives
    ReconciliationRun "1" -- "*" Discrepancy : finds
    AuthService ..> User : creates with Wallet
    TransferService ..> LedgerService : uses
    AdminService ..> LedgerService : uses
    TransferService ..> NotificationService : after commit
    AdminService ..> NotificationService : after commit
    ReconciliationService ..> LedgerEntry : reads only
    class Discrepancy {
        +check_name: str
        +entity_id: str
        +expected: str
        +actual: str
    }
```

### 4.3 Sequence — successful transfer (with idempotency and notifications)

```mermaid
sequenceDiagram
    autonumber
    actor C as Client
    participant R as transfers.router
    participant D as deps
    participant S as transfers.service
    participant L as ledger.service
    participant DB as SQLite
    participant N as notifications.service
    C->>R: POST /api/v1/transfers + JWT + Idempotency-Key
    R->>D: verify JWT, load user from DB, role = user, rate limit
    R->>S: execute_transfer(sender, recipient, amount_paise, key)
    S->>DB: BEGIN IMMEDIATE (take write lock)
    S->>L: find_by_idempotency_key(sender, key)
    alt key already used
        L-->>S: existing transaction
        S->>DB: COMMIT
        S-->>R: stored result (replayed)
        R-->>C: same status + Idempotent-Replayed: true
    else new request
        S->>DB: check recipient, self, amount, ₹50k, IST day total, balance
        S->>L: insert_transaction(SUCCESS)
        S->>L: debit(sender wallet)
        S->>L: credit(recipient wallet)
        S->>DB: COMMIT
        S->>N: notify_transaction() (own transaction, errors ignored)
        S-->>R: SUCCESS
        R-->>C: 201 Created + transaction
    end
```

### 4.4 Sequence — failed transfer attempt

```mermaid
sequenceDiagram
    actor C as Client
    participant S as transfers.service
    participant DB as SQLite
    participant N as notifications.service
    C->>S: POST /transfers (amount > balance)
    S->>DB: BEGIN IMMEDIATE
    S->>DB: rule check fails (INSUFFICIENT_BALANCE, internal only)
    S->>DB: INSERT transaction status=FAILED, no ledger entries
    S->>DB: COMMIT
    S->>N: TRANSFER_FAILED for sender only
    S-->>C: 422 TRANSFER_FAILED "The transfer could not be completed."
```

### 4.5 Sequence — admin funding

```mermaid
sequenceDiagram
    actor A as Admin
    participant API as admin.router
    participant S as admin.service
    participant L as ledger.service
    participant DB as SQLite
    A->>API: POST /api/v1/admin/fundings + Idempotency-Key
    API->>API: require_admin (role read from DB)
    API->>S: fund_wallet(admin, recipient, amount_paise, key)
    S->>DB: BEGIN IMMEDIATE
    S->>DB: replay check, amount > 0, recipient active ordinary user
    S->>L: insert_transaction(ADMIN_FUNDING, SUCCESS)
    S->>L: credit(recipient wallet) — no debit anywhere
    S->>DB: COMMIT
    S-->>API: transaction
    API-->>A: 201 Created
```

### 4.6 Sequence — registration and login

```mermaid
sequenceDiagram
    actor U as User
    participant API as auth.router
    participant S as auth.service
    participant DB as SQLite
    U->>API: POST /auth/register {name, email, password}
    API->>S: register_user()
    S->>S: bcrypt hash (outside the lock)
    S->>DB: BEGIN IMMEDIATE
    S->>DB: email unique? INSERT user (role=user) + INSERT wallet (₹0)
    S->>DB: COMMIT
    API-->>U: 201 {user, wallet}
    U->>API: POST /auth/login {email, password}
    API->>S: login()
    S->>DB: load user by email
    S->>S: bcrypt check (dummy check if unknown email)
    API-->>U: 200 {access_token (1 h), token_type}
```

### 4.7 Sequence — reconciliation

```mermaid
sequenceDiagram
    actor A as Admin
    participant S as reconciliation.service
    participant DB as SQLite
    A->>S: POST /admin/reconciliation-runs
    S->>DB: BEGIN (read snapshot)
    S->>DB: wallets vs Σ ledger, transfer and funding integrity, status vs entries, Σ balances vs Σ funding
    S->>DB: ROLLBACK (read-only)
    S->>DB: BEGIN IMMEDIATE, INSERT run + discrepancies, COMMIT
    S-->>A: 201 report (COMPLETED_CLEAN / WITH_DISCREPANCIES / FAILED)
```

### 4.8 State diagram — account lifecycle

```mermaid
stateDiagram-v2
    [*] --> ACTIVE: register (wallet ₹0 created)
    ACTIVE --> ACTIVE: name change (max once per 60 days)
    ACTIVE --> DEACTIVATED: deletion request (password + balance ₹0)
    DEACTIVATED --> DELETED: purge script after 7 days
    DELETED --> [*]
    note right of DELETED
        name, email, password hash = NULL
        User ID, wallet, transactions, ledger kept
    end note
```

### 4.9 State diagram — transfer request outcome

```mermaid
stateDiagram-v2
    [*] --> Received
    Received --> Rejected: invalid body / header / auth (nothing stored, key free)
    Received --> Replayed: key already used (stored result returned)
    Received --> Validating: new key, write lock held
    Validating --> FAILED: rule broken (stored, no ledger, key consumed)
    Validating --> SUCCESS: debit + credit committed
    SUCCESS --> [*]
    FAILED --> [*]
    Replayed --> [*]
    Rejected --> [*]
```

### 4.10 Activity — transfer validation order

```mermaid
flowchart TD
    start([Request with key]) --> k{Key used by this sender?}
    k -- yes --> replay[Return stored result]
    k -- no --> r{Recipient active ordinary user?}
    r -- no --> f[Store FAILED]
    r -- yes --> s{Recipient is sender?}
    s -- yes --> f
    s -- no --> a{amount > 0?}
    a -- no --> f
    a -- yes --> m{amount ≤ ₹50,000?}
    m -- no --> f
    m -- yes --> d{today's successful outgoing + amount ≤ ₹1,00,000?}
    d -- no --> f
    d -- yes --> b{balance ≥ amount?}
    b -- no --> f
    b -- yes --> ok[Store SUCCESS, debit + credit]
    f --> n1[Notify sender: failed]
    ok --> n2[Notify sender + recipient]
```

## 5. Data design and ER diagram

```mermaid
erDiagram
    USERS ||--|| WALLETS : "owns exactly one"
    USERS ||--o{ TRANSACTIONS : "sends / initiates"
    USERS |o--o{ TRANSACTIONS : "receives"
    TRANSACTIONS ||--o{ LEDGER_ENTRIES : "records 0..2"
    WALLETS ||--o{ LEDGER_ENTRIES : "changed by"
    USERS ||--o{ NOTIFICATIONS : "receives"
    TRANSACTIONS ||--o{ NOTIFICATIONS : "about"
    USERS ||--o{ RECONCILIATION_RUNS : "triggers (admin)"
    RECONCILIATION_RUNS ||--o{ RECONCILIATION_DISCREPANCIES : "finds"

    USERS {
        TEXT user_id PK "USR + 10 chars, permanent"
        TEXT email UK "lower-cased, NULL after purge"
        TEXT name
        TEXT password_hash "bcrypt"
        TEXT role "user | admin, immutable"
        TEXT status "ACTIVE | DEACTIVATED | DELETED"
        TEXT name_changed_at
        TEXT created_at
        TEXT deactivated_at
        TEXT deletion_due_at
        TEXT personal_data_deleted_at
    }
    WALLETS {
        TEXT wallet_id PK
        TEXT user_id FK "UNIQUE"
        INTEGER balance_paise "integer, >= 0"
        TEXT created_at
        TEXT updated_at
    }
    TRANSACTIONS {
        TEXT transaction_id PK
        TEXT type "TRANSFER | ADMIN_FUNDING"
        TEXT status "SUCCESS | FAILED"
        TEXT sender_user_id FK
        TEXT recipient_user_id FK "NULL if recipient invalid"
        TEXT recipient_ref "ID as entered"
        INTEGER amount_paise "> 0 when SUCCESS"
        TEXT failure_code "internal only"
        TEXT idempotency_key "UNIQUE with sender"
        TEXT created_at
    }
    LEDGER_ENTRIES {
        INTEGER entry_id PK
        TEXT transaction_id FK
        TEXT wallet_id FK
        TEXT entry_type "DEBIT | CREDIT"
        INTEGER amount_paise "> 0"
        INTEGER balance_after_paise
        TEXT created_at
    }
    NOTIFICATIONS {
        INTEGER notification_id PK
        TEXT user_id FK
        TEXT type "SENT | RECEIVED | FAILED | FUNDED"
        TEXT transaction_id FK
        TEXT counterparty_user_id FK
        INTEGER amount_paise
        INTEGER is_read "0 | 1"
        TEXT created_at
        TEXT read_at
    }
    RECONCILIATION_RUNS {
        TEXT run_id PK
        TEXT status "CLEAN | WITH_DISCREPANCIES | FAILED"
        TEXT triggered_by FK
        TEXT started_at
        TEXT completed_at
        INTEGER wallets_checked
        INTEGER transactions_checked
        INTEGER discrepancy_count
        TEXT failure_detail
    }
    RECONCILIATION_DISCREPANCIES {
        INTEGER discrepancy_id PK
        TEXT run_id FK
        TEXT check_name
        TEXT entity_type
        TEXT entity_id
        TEXT expected
        TEXT actual
        TEXT detail
    }
```

**Integrity rules enforced by the database** (full DDL: `app/db/schema.sql`, details: [database.md](database.md))

| Rule | Mechanism |
|---|---|
| Money is integer and never negative | `CHECK (typeof(balance_paise) = 'integer' AND balance_paise >= 0)` |
| One wallet per user | `wallets.user_id UNIQUE` |
| One execution per key per user | `UNIQUE (sender_user_id, idempotency_key)` |
| SUCCESS rows are valid movements | `CHECK` on amount > 0, recipient set, no failure code, no self-transfer |
| One DEBIT and one CREDIT per transaction at most | `UNIQUE (transaction_id, entry_type)` |
| Append-only history | Triggers abort UPDATE/DELETE on transactions, ledger entries, reconciliation tables |
| Permanent identity | Triggers block changes to `user_id`, `role`, `email`; users and wallets cannot be deleted |
| Notification de-duplication | `UNIQUE (user_id, transaction_id, type)` |
| Referential integrity | `PRAGMA foreign_keys = ON` on every connection |

Indexes support history (`sender/recipient + created_at`), the daily-limit sum
(`sender, type, status, created_at`), reconciliation (`ledger_entries` by wallet and transaction)
and notifications (`user_id + created_at`, `user_id + is_read`). Timestamps are fixed-width UTC
strings so text order equals time order.

## 6. API design

Base path `/api/v1`, JSON, Swagger at `/docs`. Errors always use
`{"error": {"code", "message", "details"}}`. Money fields are integer paise. Full contract:
[api.md](api.md).

| Area | Endpoint | Role |
|---|---|---|
| Auth | `POST /auth/register`, `POST /auth/login` | public (rate limited) |
| Profile | `GET /users/me`, `PATCH /users/me`, `POST /users/me/deletion-request` | user |
| Lookup | `GET /users/{user_id}` → `{user_id, name}` | any logged-in user |
| Wallet | `GET /wallets/me` (includes `unread_notifications`) | any logged-in user |
| Transfers | `POST /transfers` (requires `Idempotency-Key`) | ordinary user |
| History | `GET /transactions` (page, status, direction, IST date filters), `GET /transactions/{id}` | any logged-in user, own only |
| Notifications | `GET /notifications`, `GET /notifications/unread-count`, `PATCH /notifications/{id}/read`, `POST /notifications/read-all` | any logged-in user, own only |
| Admin | `GET /admin/users/{user_id}`, `POST /admin/fundings` (requires `Idempotency-Key`) | admin |
| Reconciliation | `POST /admin/reconciliation-runs`, `GET /admin/reconciliation-runs`, `GET /admin/reconciliation-runs/{run_id}` | admin |
| Health | `GET /health` | public |

Status codes: 200, 201, 202, 401, 403, 404, 409, 422 (`VALIDATION_ERROR`, `TRANSFER_FAILED`),
429 with `Retry-After`, 503 `SERVICE_BUSY`.

## 7. Key mechanisms

| Mechanism | Design | Detail |
|---|---|---|
| Money | Integer paise end to end; display strings only for output | [ADR-0002](adr/0002-integer-paise.md) |
| Atomicity and concurrency | `BEGIN IMMEDIATE` around every check and write; WAL for readers; 10 s busy timeout | [ADR-0004](adr/0004-begin-immediate-concurrency.md) |
| Idempotency | Key on the transaction row; replays return stored result; failures consume the key | [ADR-0005](adr/0005-idempotency-key-on-transaction.md) |
| Failed attempts | Stored as FAILED, generic 422, reasons never exposed, not counted in limits | [ADR-0006](adr/0006-persist-failed-attempts-hide-reasons.md) |
| Limits | ₹50,000 per transfer, ₹1,00,000 successful outgoing per IST day | [ADR-0009](adr/0009-ist-daily-limit.md) |
| Admin funding | Credit-only, no system account, no cap | [ADR-0007](adr/0007-admin-funding-credit-only.md) |
| Reconciliation | Manual, read-only, stored immutable reports | [ADR-0011](adr/0011-read-only-reconciliation.md) |
| Security | bcrypt, 1-hour HS256 JWT, roles from DB, ownership checks, rate limits, safe logs | [ADR-0008](adr/0008-jwt-bcrypt-db-roles.md), [security.md](security.md) |
| Account deletion | Deactivate, purge personal data after 7 days, keep financial records | [ADR-0010](adr/0010-account-deletion-deactivate-purge.md) |
| Notifications | After-commit, best-effort, no polling | [ADR-0014](adr/0014-best-effort-in-app-notifications.md) |
| Demo client | Static page at `/demo` using the public API only | [ADR-0013](adr/0013-demo-web-client.md) |

## 8. Testing and CI

- **Tests** (171): unit (`tests/unit`), integration against a fresh temp SQLite file per test
  (`tests/integration`), and HTTP API tests (`tests/api`). Includes threaded concurrency tests,
  idempotency, failed attempts, IST-midnight limits, reconciliation corruption tests and the
  repository structure check. Map: [testing.md](testing.md).
- **CI** ([ci.md](ci.md), [ADR-0015](adr/0015-ci-pipeline-and-branching.md)): gitleaks, no tracked
  `.env`, Ruff lint + format, Pytest, `python -m scripts.check_repo` (SKILL.md format, brain notes,
  broken links, ADR citations, design diagrams).
- **Skills:** `skills/local-check` (SK-2) runs build → tests → server on a temp DB → `GET /health` →
  report. `skills/brain/brain-refine` (SK-5) and `skills/brain/brain-query` (SK-6) maintain and
  query the Second Brain.

## 9. Decisions

Fifteen ADRs in [adr/](adr/README.md), each citing at least one distilled note in `brain/`.
The short register of all implementation decisions (D1–D29) is in [decisions.md](decisions.md).

## 10. Changes from earlier drafts

| Earlier draft or SRS | Final design | Why |
|---|---|---|
| Multiple currency wallets, `POST /users/{id}/wallets` | One INR wallet created at registration | Scope ([ADR-0012](adr/0012-scope-reductions.md)) |
| System Funding Wallet, fixed ₹5 lakh, debit on funding | Credit-only admin funding | Simpler, auditable ([ADR-0007](adr/0007-admin-funding-credit-only.md)) |
| `idempotency_records` table | Key on the transaction row | One constraint, no extra table ([ADR-0005](adr/0005-idempotency-key-on-transaction.md)) |
| Reversal transactions (FR-4) | Not implemented | Scope ([ADR-0012](adr/0012-scope-reductions.md)) |
| Wallet freeze/unfreeze | Removed | Finalized design |
| Admin search by email | User ID only | Privacy, finalized design |
| Failed transfers rejected | Persisted as FAILED | Audit trail ([ADR-0006](adr/0006-persist-failed-attempts-hide-reasons.md)) |
| Notifications out of scope | In-app notifications added | Team decision ([ADR-0014](adr/0014-best-effort-in-app-notifications.md)) |
| Phase 5 paths `/wallet`, `/transfers` (GET), `/admin/funding`, `/admin/reconciliation/run`, `/auth/me` | `/wallets/me`, `/transactions`, `/admin/fundings`, `/admin/reconciliation-runs`, `GET /users/me` | Finalised during implementation (§6 is authoritative) |
| `USR-10001` sequential IDs | Random `USR` + 10 Crockford base32 chars | Unguessable IDs |

## 11. Known limitations

- One writer at a time and one machine (SQLite).
- Rate limits are in memory, per process, reset on restart.
- Notifications are best-effort and not real-time.
- Purge of deactivated accounts is a script, not a scheduled job.
- No reversals and no multi-currency (descoped from the SRS).
- Not yet done (process): GitHub issues per task (PC-8), release tags and changelog (PC-9),
  root `AGENTS.md` (PC-5), `brain-ingest` skill (SK-4), `simulate-transfer` skill (SK-3, Stage 3).
