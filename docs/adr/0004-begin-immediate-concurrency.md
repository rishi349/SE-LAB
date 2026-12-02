# ADR-0004: Serialise money operations with BEGIN IMMEDIATE

## Status
Accepted — 2026-12-02 (records a decision already implemented)

## Context
Concurrent transfers must not double-spend or drive a balance negative (FR-3). A plain `BEGIN` reads balances before taking the write lock, allowing check-then-act races.

## Decision
Every money-moving operation runs in `write_transaction()`, which issues `BEGIN IMMEDIATE`, so the write lock is held before any balance or daily-limit read. WAL mode keeps readers unblocked; `busy_timeout` is 10 s, after which the API returns 503.

## Consequences
+ No races, no row locks needed; proven by threaded tests.
- Writes are serialised — fine at project scale.

## Alternatives considered
Optimistic version columns (retries and more code); application-level locks (break with multiple processes).

## Brain notes
[Concurrency](../../brain/areas/concurrency.md), [SQLite for ledgers](../../brain/resources/sqlite-for-ledgers.md)

## Related
FR-3 · `app/db/connection.py`, `tests/integration/test_concurrency.py`
