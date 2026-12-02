---
title: Testing Strategy
para: area
status: distilled
tags: [testing]
requirements: [NFR-MNT-4, PC-11]
adrs: [ADR-0015]
sources: [tests/, docs/testing.md]
updated: 2026-12-02
---
# Testing Strategy

**Summary:** unit, integration and API tests, each against a fresh temporary SQLite file;
time-dependent rules take a `now=` argument so tests are deterministic.

## Key points
- `tests/unit` — pure functions, schemas, JWT/bcrypt, rate limiter, repo structure check.
- `tests/integration` — services against a real temp SQLite file per test (PC-11).
- `tests/api` — FastAPI `TestClient`, auth/roles/ownership/error envelope.
- Fixtures: `settings` (tmp DB, bcrypt rounds 4, rate limit off), `conn`, `admin`, `make_user`, `fund`.
- Deterministic time: IST midnight, 60-day cooldown, 7-day purge.
- Corruption tests drop a trigger on purpose to prove [[reconciliation]] detects it.
- Concurrency tests use threads with separate connections ([[concurrency]]).
- Requirement → test map: `docs/testing.md`.

## Related
[[git-workflow-ci]] · ADR-0015
