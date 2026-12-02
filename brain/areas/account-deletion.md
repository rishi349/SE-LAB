---
title: Account Deletion
para: area
status: distilled
tags: [accounts, privacy]
requirements: [NFR-SEC]
adrs: [ADR-0010]
sources: [app/modules/users/service.py, scripts/purge_deactivated_accounts.py]
updated: 2026-12-02
---
# Account Deletion

**Summary:** a user with a ₹0 balance can deactivate; after 7 days a purge script erases personal
data while the User ID, wallet, transactions and ledger entries are kept.

## Steps
1. `POST /users/me/deletion-request` with password; balance must be exactly ₹0.
2. Status → `DEACTIVATED`: cannot log in, old tokens rejected, cannot send or receive.
3. After 7 days: `python -m scripts.purge_deactivated_accounts` → name, email, password hash = NULL,
   status `DELETED`, and the user's own notifications are deleted ([[notifications]]).
4. Kept: User ID, wallet row, transactions, ledger entries ([[ledger-model]]).

## Profile rules (same module)
Name change once per 60 days; first change allowed right after registration; a same-name request
doesn't start the cooldown. Email and User ID are never editable.

## Related
[[security-model]] · ADR-0010
