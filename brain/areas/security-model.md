---
title: Security Model
para: area
status: distilled
tags: [security, auth]
requirements: [NFR-SEC]
adrs: [ADR-0008]
sources: [app/core/security.py, app/core/deps.py, docs/security.md]
updated: 2026-12-02
---
# Security Model

**Summary:** bcrypt passwords, 1-hour HS256 JWTs, and roles/status re-read from the database on
every request; ownership checks everywhere and generic errors that leak nothing.

## Key points
- bcrypt passwords (8–72 bytes). JWT HS256, 1 h, no refresh tokens. Secret ≥ 32 chars from env.
- Role + status re-read from DB every request → a forged `role` claim does nothing; a
  deactivated user's token stops working immediately.
- No API path creates admins or changes roles; a DB trigger blocks `UPDATE users.role`.
- Ownership: other users' transactions and notifications → 404.
- Generic login error; dummy bcrypt check for unknown emails (timing).
- Failure reasons hidden ([[failed-transfer-attempts]]); validation errors don't echo input.
- Rate limits on register/login (per IP) and money/admin actions (per user).
- Logs: method, path, status, ms. Nothing else.
- CI: gitleaks + "no tracked .env" ([[git-workflow-ci]]).

## Related
[[account-deletion]] · [[admin-funding]] · ADR-0008
