---
title: SQLite for Ledgers
para: resource
status: distilled
tags: [sqlite, database, research]
requirements: [FR-3, FR-4]
adrs: [ADR-0001, ADR-0004]
sources: [brain/archive/lab-notes/day-1-sqlite.md, https://www.sqlite.org/wal.html, https://www.sqlite.org/lang_transaction.html]
updated: 2026-12-02
---
# SQLite for Ledgers

**Summary:** SQLite is enough for a single-server ledger: ACID transactions out of the box, WAL
mode for concurrent readers, and `BEGIN IMMEDIATE` to serialise writers without a lock server.

## Key points (distilled from the Day 1 lab notes)
- Zero configuration: one file on disk (or in memory for unit tests).
- ACID by default: `BEGIN` / `COMMIT` / `ROLLBACK` — needed for double-entry bookkeeping.
- `PRAGMA journal_mode=WAL` lets readers proceed while one writer commits.
- `BEGIN IMMEDIATE` takes the write lock at the start, so balance checks and updates cannot interleave ([[concurrency]]).
- `PRAGMA foreign_keys=ON` must be set on every connection.
- Triggers can make tables append-only ([[ledger-model]]).
- Limits: one writer at a time and one machine — acceptable for this project ([[architecture-overview]]).
