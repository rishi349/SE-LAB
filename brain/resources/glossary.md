---
title: Glossary
para: resource
status: distilled
tags: [glossary]
updated: 2026-12-02
---
# Glossary

- **Paise** — 1/100 rupee; the only money unit in code and DB ([[ledger-model]]).
- **User ID** — permanent public ID like `USR7K2M9Q4XAB`; used for lookup and funding.
- **Transaction** — one transfer attempt (SUCCESS/FAILED) or one admin funding.
- **Ledger entry** — immutable DEBIT or CREDIT on one wallet for one transaction.
- **Admin funding** — admin credits a user wallet; no debit anywhere ([[admin-funding]]).
- **Idempotency key** — client-chosen header that makes retries safe ([[idempotency]]).
- **IST day** — calendar day in `Asia/Kolkata`; basis of the daily limit ([[daily-limit-ist]]).
- **Reconciliation run** — read-only integrity check with a stored report ([[reconciliation]]).
- **Deactivated** — account closed, waiting 7 days for personal-data deletion ([[account-deletion]]).
- **Distilled note** — a brain note that has been summarised, linked and checked against the code
  (`status: distilled`); only these may be cited by ADRs and skills ([[note-schema]]).
- **PARA** — Projects, Areas, Resources, Archive: how this vault is organised ([[index]]).
