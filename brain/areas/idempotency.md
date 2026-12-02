---
title: Idempotency
para: area
status: distilled
tags: [idempotency, correctness]
requirements: [FR-2]
adrs: [ADR-0005]
sources: [app/core/idempotency.py, app/modules/ledger/service.py]
updated: 2026-12-02
---
# Idempotency

**Summary:** a client-chosen `Idempotency-Key`, unique per initiating user, guarantees a transfer
or funding executes at most once; a replay returns the stored result.

## Key points
- Header `Idempotency-Key` (8–128 chars) on transfers and admin funding.
- Stored on the transaction row: `UNIQUE (sender_user_id, idempotency_key)`. No separate table.
- Replay → stored result + `Idempotent-Replayed: true`. Never executes twice.
- No payload fingerprinting: same key + different body → still the original result.
- Business-rule failure (transfer) → stored as FAILED → key consumed.
- Rejected before execution (422 schema, 401, 429) → nothing stored → key still free.
- Concurrent same-key requests serialise on the write lock; exactly one runs ([[concurrency]]).
- Replays create no notifications ([[notifications]]).
- Differs from the draft Phase 2 design, which had a separate `idempotency_records` table (see [[design-evolution]]).

## Related
[[transfer-flow]] · ADR-0005
