---
title: Design Evolution
para: resource
status: distilled
tags: [design, history]
requirements: [FR-1, FR-2, FR-4]
adrs: [ADR-0005, ADR-0007, ADR-0012, ADR-0014]
sources: [docs/srs/SRS-v1.0.md, brain/archive/design-drafts/SE-DESIGN-v1.md, brain/archive/design-drafts/SE-DESIGN-v2-finalized-choices.md]
updated: 2026-12-02
---
# Design Evolution

**Summary:** how the design changed from the Stage 1 SRS (v1.0, 9 Nov 2026) through two design
drafts to what is implemented. `docs/DESIGN.md` is the single current design.

| Topic | SRS v1.0 / draft v1 | Finalized (v2) and implemented |
|---|---|---|
| Wallets | Multiple currency wallets, separate create endpoint | One INR wallet, created at registration with ₹0 |
| Initial funding | System Funding Wallet, fixed ₹5 lakh allocation, debit admin wallet | Admin credit-only funding, no system account, no cap ([[admin-funding]]) |
| Idempotency | Separate `idempotency_records` table | Key on the transaction row, `UNIQUE(sender, key)` ([[idempotency]]) |
| Reversals | FR-4 reversal transactions | Removed ("no reversal feature") |
| Wallet freeze | Freeze/unfreeze | Removed |
| Admin search | By User ID or email | User ID only |
| Failed transfers | Rejected, not stored | Persisted as FAILED, no ledger movement ([[failed-transfer-attempts]]) |
| Limits | Not fixed | ₹50,000 per transfer, ₹1,00,000 per IST day ([[daily-limit-ist]]) |
| Notifications | Out of scope "for now" | Added later as in-app, best-effort ([[notifications]]) |
| Reconciliation | FR-5 | Manual, admin-only, read-only reports ([[reconciliation]]) |
| `simulate-transfer` skill (SK-3) | Stage 3 deliverable | Not yet due |

API paths were finalised during implementation and differ from the draft Phase 5 table
(for example `/wallets/me` instead of `/wallet`); `docs/DESIGN.md` §6 lists the actual paths.
