---
title: Concurrency
para: area
status: distilled
tags: [concurrency, sqlite]
requirements: [FR-3, SK-3]
adrs: [ADR-0004]
sources: [app/db/connection.py, tests/integration/test_concurrency.py]
updated: 2026-12-03
---
# Concurrency

**Summary:** SQLite allows one writer; every money operation takes the write lock first with
`BEGIN IMMEDIATE`, then reads balances and limits, then writes — so there is no check-then-act race.

## Key points
- WAL mode → readers (history, wallet view) don't block the writer ([[sqlite-for-ledgers]]).
- `busy_timeout` 10 s → waiting writers queue; if exceeded → `503 SERVICE_BUSY`.
- One connection per request (`check_same_thread=False` because FastAPI may switch threads).
- Tests: 12 parallel ₹5,000 transfers from ₹30,000 → exactly 6 succeed; 8 parallel retries with
  one key → 1 execution; crossing A↔B transfers keep totals; reconciliation clean afterwards.

- Failure tests (Stage 3, `tests/integration/test_atomicity_and_lock_timeout.py`): lock timeout →
  `OperationalError` / HTTP 503 `SERVICE_BUSY` with nothing written and the key still usable (FR-3.6);
  a second connection never sees a half-applied transfer (FR-3.7); an exception after the debit
  rolls back the transaction row, entries and balances (FR-3.8).
- The `simulate-transfer` skill shows the race live: two concurrent ₹500 transfers with ₹700 available → one succeeds.

## Related
[[idempotency]] · [[daily-limit-ist]] · [[ledger-model]] · ADR-0004
