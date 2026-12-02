---
title: Transfer Flow
para: area
status: distilled
tags: [transfers, money]
requirements: [FR-2, FR-3, BR-3]
adrs: [ADR-0004, ADR-0005, ADR-0006, ADR-0009]
sources: [app/modules/transfers/service.py, docs/financial-flows.md]
updated: 2026-12-02
---
# Transfer Flow

**Summary:** `POST /api/v1/transfers` with an `Idempotency-Key` runs every check and write inside
one `BEGIN IMMEDIATE` transaction; the outcome is stored as SUCCESS or FAILED.

## Steps (one write transaction)
1. Key already used by this sender? → return the stored result ([[idempotency]]).
2. Sender must be an active ordinary user.
3. Rules in order: recipient exists and is active → not self → amount > 0 → ≤ ₹50,000 →
   today's successful outgoing + amount ≤ ₹1,00,000 ([[daily-limit-ist]]) → balance ≥ amount.
4. Insert the transaction row (SUCCESS or FAILED with an internal reason).
5. If SUCCESS: debit + credit with ledger entries ([[ledger-model]]).
6. After COMMIT: create notifications, best-effort ([[notifications]]).

## Responses
- `201` success · `422 TRANSFER_FAILED` with one generic message (attempt recorded, see [[failed-transfer-attempts]]).
- Admins cannot make ordinary transfers. Insufficient balance never auto-retries.

## Related
[[concurrency]] · ADR-0004, ADR-0005, ADR-0006
