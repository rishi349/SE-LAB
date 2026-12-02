# Architecture Decision Records

One file per significant decision (`NNNN-title.md`), written with the [template](0000-template.md).
Every ADR cites at least one distilled note in `brain/` (SRS PC-4); `python -m scripts.check_repo`
enforces this in CI. Index with linked notes: `brain/resources/adr-index.md`.

| ADR | Decision |
|---|---|
| [0001](0001-modular-monolith-fastapi-sqlite.md) | Modular monolith on FastAPI and SQLite |
| [0002](0002-integer-paise.md) | Money as integer paise |
| [0003](0003-immutable-double-entry-ledger.md) | Immutable double-entry ledger |
| [0004](0004-begin-immediate-concurrency.md) | BEGIN IMMEDIATE for concurrency |
| [0005](0005-idempotency-key-on-transaction.md) | Idempotency key on the transaction row |
| [0006](0006-persist-failed-attempts-hide-reasons.md) | Persist failed attempts, hide reasons |
| [0007](0007-admin-funding-credit-only.md) | Credit-only admin funding |
| [0008](0008-jwt-bcrypt-db-roles.md) | JWT + bcrypt, roles from the database |
| [0009](0009-ist-daily-limit.md) | Daily limit by IST day |
| [0010](0010-account-deletion-deactivate-purge.md) | Deactivate, then purge after 7 days |
| [0011](0011-read-only-reconciliation.md) | Read-only reconciliation |
| [0012](0012-scope-reductions.md) | Scope reductions |
| [0013](0013-demo-web-client.md) | Demo web client |
| [0014](0014-best-effort-in-app-notifications.md) | Best-effort in-app notifications |
| [0015](0015-ci-pipeline-and-branching.md) | CI pipeline and branching |

The short decision register (D1–D29) remains in [../decisions.md](../decisions.md).
