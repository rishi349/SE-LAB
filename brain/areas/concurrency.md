---
title: Concurrency
para: area
status: distilled
tags: [concurrency, sqlite]
requirements: [FR-3]
adrs: [ADR-0004]
sources: [app/db/connection.py, tests/integration/test_concurrency.py]
updated: 2026-12-02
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

## Related
[[idempotency]] · [[daily-limit-ist]] · [[ledger-model]] · ADR-0004
