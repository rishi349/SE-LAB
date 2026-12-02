# ADR-0005: Idempotency key stored on the transaction row

## Status
Accepted — 2026-12-02 (records a decision already implemented)

## Context
Network retries must not execute a transfer twice (FR-2). The draft Phase 2 design used a separate `idempotency_records` table.

## Decision
Clients send an `Idempotency-Key` header (8–128 chars). It is stored on the transaction row with `UNIQUE (sender_user_id, idempotency_key)`. A replay returns the stored result with `Idempotent-Replayed: true`. No payload fingerprinting. A business-rule failure is stored, so its key is consumed; requests rejected before execution store nothing.

## Consequences
+ Duplicates impossible at the DB level with one constraint and no extra table.
- A reused key with a different body silently returns the original result; keys never expire.

## Alternatives considered
Separate idempotency table (more writes, ordering rules); payload hashing (more complexity, not in the finalized design).

## Brain notes
[Idempotency](../../brain/areas/idempotency.md), [Design evolution](../../brain/resources/design-evolution.md)

## Related
FR-2 · `app/core/idempotency.py`, `tests/integration/test_idempotency.py`
