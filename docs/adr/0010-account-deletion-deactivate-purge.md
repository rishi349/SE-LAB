# ADR-0010: Deactivate accounts, then purge personal data after 7 days

## Status
Accepted — 2026-12-02 (records a decision already implemented)

## Context
Users may delete their accounts, but financial records must be preserved.

## Decision
Deletion requires the password and a ₹0 balance. The account becomes `DEACTIVATED` immediately (no login, no transfers). After 7 days `scripts/purge_deactivated_accounts.py` sets name, email and password hash to NULL, marks the user `DELETED` and deletes their notifications. User ID, wallet, transactions and ledger entries stay.

## Consequences
+ Privacy and financial integrity both kept.
- Purge is a manual/scheduled script, not a background job; no cancellation endpoint.

## Alternatives considered
Hard delete (breaks the ledger); background scheduler (extra infrastructure).

## Brain notes
[Account deletion](../../brain/areas/account-deletion.md)

## Related
`app/modules/users/service.py`, `scripts/purge_deactivated_accounts.py`
