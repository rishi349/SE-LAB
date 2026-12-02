---
title: Failed Transfer Attempts
para: area
status: distilled
tags: [transfers, privacy]
requirements: [FR-2, FR-4]
adrs: [ADR-0006]
sources: [app/modules/transfers/service.py, app/modules/transactions/service.py]
updated: 2026-12-02
---
# Failed Transfer Attempts

**Summary:** a transfer that breaks a business rule is stored as `status = FAILED` with an internal
reason that is never shown; it moves no money and does not count toward limits.

## Key points
- No ledger entries, no balance change, **not counted** in the daily limit.
- `failure_code` is never selected for any response → users see amount + FAILED only.
- Visibility: valid recipient → sender **and** recipient see it in history;
  unknown/inactive/admin recipient → `recipient_user_id = NULL` → sender only.
- The attempt consumes its idempotency key → a retry needs a new key ([[idempotency]]).
- Only the sender gets a notification for it ([[notifications]]).

## Related
[[transfer-flow]] · [[security-model]] · ADR-0006
