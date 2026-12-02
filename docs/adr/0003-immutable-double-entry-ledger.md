# ADR-0003: Immutable double-entry ledger enforced by the database

## Status
Accepted — 2026-12-02 (records a decision already implemented)

## Context
FR-4 requires an immutable audit trail and FR-5 requires reconciling balances against the ledger. Convention alone can be broken by a bug.

## Decision
Each successful transfer writes one DEBIT and one CREDIT `ledger_entries` row with `balance_after_paise`; admin funding writes one CREDIT. SQLite triggers abort UPDATE/DELETE on `transactions`, `ledger_entries` and reconciliation reports. Only `ledger/service.py` changes balances.

## Consequences
+ History cannot be edited even by buggy code; balances are derivable from entries.
- Corrections must be new records; there is no reversal feature (ADR-0012).

## Alternatives considered
Balance-only table (no audit trail); event sourcing (more complex than needed).

## Brain notes
[Ledger model](../../brain/areas/ledger-model.md), [Reconciliation](../../brain/areas/reconciliation.md)

## Related
FR-4, FR-5, BR-3 · `app/modules/ledger/service.py`, `app/db/schema.sql`
