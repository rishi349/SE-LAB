---
title: Ledger Model
para: area
status: distilled
tags: [ledger, money, integrity]
requirements: [FR-4, FR-5, BR-3]
adrs: [ADR-0002, ADR-0003]
sources: [app/db/schema.sql, app/modules/ledger/service.py]
updated: 2026-12-02
---
# Ledger Model

**Summary:** money is stored as integer paise; every successful movement writes immutable
DEBIT/CREDIT ledger entries, and a wallet's balance must always equal its credits minus debits.

## Key points
- Money = integer **paise** (₹1 = 100). No floats anywhere: API (strict int), code, DB `CHECK typeof = 'integer'`.
- `transactions` = what was attempted/done; `ledger_entries` = how balances moved.
- Successful transfer → 1 **DEBIT** (sender) + 1 **CREDIT** (recipient), same amount.
- [[admin-funding]] → 1 **CREDIT**, no debit (money enters the system only here).
- [[failed-transfer-attempts]] → transaction row only, zero entries.
- Each entry stores `balance_after_paise`.
- Invariant: `wallet.balance = Σ credits − Σ debits` → checked by [[reconciliation]].
- Immutable: DB triggers abort any UPDATE/DELETE on `transactions` and `ledger_entries` (FR-4).
- Balance ≥ 0 in three layers: service check → `UPDATE … WHERE balance >= amount` → `CHECK (balance_paise >= 0)`.
- Only `ledger/service.py` changes balances.
- One INR wallet per user; no reversals (dropped in the finalized design, see [[design-evolution]]).

## Related
[[transfer-flow]] · [[concurrency]] · [[idempotency]] · ADR-0002, ADR-0003
