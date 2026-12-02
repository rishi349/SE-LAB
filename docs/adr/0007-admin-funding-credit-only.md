# ADR-0007: Credit-only admin funding without a system account

## Status
Accepted — 2026-12-02 (records a decision already implemented)

## Context
Wallets start at ₹0, so testing needs a way to add money. Drafts proposed a System Funding Wallet with a fixed ₹5 lakh allocation debited on each funding.

## Decision
A script-created admin funds a user by User ID via `POST /admin/fundings`. It writes an `ADMIN_FUNDING` transaction with one CREDIT on the user's wallet and no debit anywhere; the admin's own balance is irrelevant. No limits, cap or allocation.

## Consequences
+ Simple, auditable, independent of wallet creation.
- Money is created by funding, so reconciliation checks Σ balances = Σ funding instead of Σ = 0.

## Alternatives considered
System funding account (extra special-case wallet and allocation rules).

## Brain notes
[Admin funding](../../brain/areas/admin-funding.md), [Ledger model](../../brain/areas/ledger-model.md)

## Related
FR-1 · `app/modules/admin/service.py`, `scripts/create_admin.py`
