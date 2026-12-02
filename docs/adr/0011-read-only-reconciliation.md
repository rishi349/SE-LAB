# ADR-0011: Manual, read-only reconciliation with stored reports

## Status
Accepted — 2026-12-02 (records a decision already implemented)

## Context
FR-5 requires reconciling ledger-derived balances with stored balances. Automatic repair could hide bugs or destroy evidence.

## Decision
An admin triggers `POST /admin/reconciliation-runs`. Seven checks run on one snapshot. Results are stored as immutable reports with status `COMPLETED_CLEAN`, `COMPLETED_WITH_DISCREPANCIES` or `FAILED`. Nothing is ever repaired automatically; no scheduled runs.

## Consequences
+ Evidence is preserved; problems are visible.
- Fixes require human action.

## Alternatives considered
Auto-repair (dangerous); scheduled runs (not required initially).

## Brain notes
[Reconciliation](../../brain/areas/reconciliation.md)

## Related
FR-5 · `app/modules/reconciliation/service.py`
