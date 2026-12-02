# ADR-0006: Persist failed transfer attempts and hide failure reasons

## Status
Accepted — 2026-12-02 (records a decision already implemented)

## Context
The finalized design requires failed transfers to be stored and visible in history, without revealing internal reasons (which could leak balances or account existence).

## Decision
A failed attempt is stored as `status = FAILED` with an internal `failure_code` that no endpoint ever selects. It creates no ledger entries, changes no balance and is excluded from the daily limit. The API returns `422 TRANSFER_FAILED` with one generic message for every reason. Visible to both parties when the recipient is valid, sender only otherwise.

## Consequences
+ Full audit of attempts; no information leak.
- Users cannot tell why a transfer failed from the API alone.

## Alternatives considered
Reject without storing (loses the audit trail); return specific error codes (leaks information).

## Brain notes
[Failed transfer attempts](../../brain/areas/failed-transfer-attempts.md)

## Related
FR-2, FR-4 · `app/modules/transfers/service.py`, `app/modules/transfers/router.py`
