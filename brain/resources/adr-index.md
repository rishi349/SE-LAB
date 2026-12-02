---
title: ADR Index
para: resource
status: distilled
tags: [decisions, adr]
updated: 2026-12-02
---
# ADR Index

Architecture Decision Records live in `docs/adr/`. Each cites at least one distilled note here (PC-4).

| ADR | Decision | Main note |
|---|---|---|
| 0001 | Modular monolith on FastAPI + SQLite | [[architecture-overview]] |
| 0002 | Money as integer paise | [[ledger-model]] |
| 0003 | Immutable double-entry ledger | [[ledger-model]] |
| 0004 | `BEGIN IMMEDIATE` for atomicity and concurrency | [[concurrency]] |
| 0005 | Idempotency key stored on the transaction | [[idempotency]] |
| 0006 | Persist failed attempts, hide reasons | [[failed-transfer-attempts]] |
| 0007 | Credit-only admin funding | [[admin-funding]] |
| 0008 | JWT + bcrypt, roles read from DB | [[security-model]] |
| 0009 | Daily limit by IST calendar day | [[daily-limit-ist]] |
| 0010 | Deactivate, then purge after 7 days | [[account-deletion]] |
| 0011 | Read-only reconciliation with stored reports | [[reconciliation]] |
| 0012 | Scope reductions: one INR wallet, no freeze, no reversals | [[design-evolution]] |
| 0013 | Demo web client served by the backend | [[architecture-overview]] |
| 0014 | Best-effort in-app notifications | [[notifications]] |
| 0015 | CI pipeline and branching strategy | [[git-workflow-ci]] |
