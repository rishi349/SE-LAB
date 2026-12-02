---
title: Reconciliation
para: area
status: distilled
tags: [reconciliation, audit]
requirements: [FR-5]
adrs: [ADR-0011]
sources: [app/modules/reconciliation/service.py]
updated: 2026-12-02
---
# Reconciliation

**Summary:** an admin-triggered, read-only check that wallets, ledger entries and transactions
agree; results are stored as immutable reports and nothing is ever repaired automatically.

## Checks
wallet vs ledger · negative balance · transfer integrity · debit = credit · status vs records ·
admin funding integrity · Σ balances = Σ funding.

## Key points
- `POST /api/v1/admin/reconciliation-runs`; runs on one consistent snapshot.
- Status: `COMPLETED_CLEAN` | `COMPLETED_WITH_DISCREPANCIES` (finished, found issues) |
  `FAILED` (the run crashed; `failure_detail` stored).
- Reports and discrepancies are stored, immutable, listable newest first.
- **Never repairs data.** Investigation steps: `.claude/skills/investigate-reconciliation`.
- Notifications are not financial records and are ignored ([[notifications]]).

## Related
[[ledger-model]] · [[admin-funding]] · ADR-0011
