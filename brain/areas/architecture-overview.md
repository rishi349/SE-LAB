---
title: Architecture Overview
para: area
status: distilled
tags: [architecture]
requirements: [NFR-MNT-1]
adrs: [ADR-0001, ADR-0013]
sources: [app/main.py, docs/DESIGN.md]
updated: 2026-12-02
---
# Architecture Overview

**Summary:** a modular monolith — one FastAPI process, one SQLite file — split into feature
modules that each have `router.py` (HTTP), `service.py` (rules + SQL) and `schemas.py` (Pydantic).

## Key points
- Modules: auth · users · wallets · ledger · transfers · transactions · admin · reconciliation · notifications.
- Services never import FastAPI → testable directly and reused by scripts (NFR-MNT-1).
- Only `ledger/service.py` changes balances ([[ledger-model]]).
- All money operations run under `BEGIN IMMEDIATE` ([[concurrency]]).
- A static demo page at `/demo` calls the same public API; it has no privileges of its own.
- Run: `uvicorn app.main:create_app --factory --reload`.

## Related
[[security-model]] · [[sqlite-for-ledgers]] · ADR-0001, ADR-0013
