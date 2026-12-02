---
title: Admin Funding
para: area
status: distilled
tags: [admin, money]
requirements: [FR-1]
adrs: [ADR-0007]
sources: [app/modules/admin/service.py, scripts/create_admin.py]
updated: 2026-12-02
---
# Admin Funding

**Summary:** the admin (a testing user created only by script) credits a user's wallet; the admin's
own wallet is never debited and there is no system account, allocation or cap.

## Key points
- Admin created only with `python -m scripts.create_admin`; never through the API.
- `POST /api/v1/admin/fundings` + `Idempotency-Key`.
- `type = ADMIN_FUNDING`, one CREDIT entry, **no debit**; works with the admin at ₹0.
- Not subject to transfer limits ([[daily-limit-ist]]).
- Invalid request (amount ≤ 0, unknown recipient) → error, nothing stored, key not consumed.
- Only source of money → Σ all balances = Σ successful funding (checked by [[reconciliation]]).
- Admin search: `GET /api/v1/admin/users/{user_id}`, exact match → `{user_id, name}`. No email search.
- Replaced the draft "System Funding Wallet" and fixed ₹5 lakh allocation ([[design-evolution]]).

## Related
[[ledger-model]] · [[security-model]] · ADR-0007
