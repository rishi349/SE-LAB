# ADR-0001: Modular monolith on FastAPI and SQLite

## Status
Accepted — 2026-12-02 (records a decision already implemented)

## Context
A 1-credit team project needs a REST API with strong transactional guarantees, simple setup on Windows laptops and CI, and code each member can own and explain (NFR-MNT-1).

## Decision
Build one FastAPI process with SQLite (built-in `sqlite3`, direct SQL, no ORM). Split code into feature modules (`router.py` / `service.py` / `schemas.py`); services never import FastAPI.

## Consequences
+ Zero infrastructure; ACID transactions; services testable without HTTP and reused by scripts.
- One writer at a time and a single machine; scaling out would need a server database.

## Alternatives considered
Microservices (too much operational work); PostgreSQL (extra setup for every member and CI); an ORM (hides the SQL the course wants us to understand).

## Brain notes
[Architecture overview](../../brain/areas/architecture-overview.md), [SQLite for ledgers](../../brain/resources/sqlite-for-ledgers.md)

## Related
FR-3, NFR-MNT-1 · `app/main.py`, `app/db/connection.py`
