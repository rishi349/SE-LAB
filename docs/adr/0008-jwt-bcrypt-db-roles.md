# ADR-0008: JWT access tokens, bcrypt passwords, roles read from the database

## Status
Accepted — 2026-12-02 (records a decision already implemented)

## Context
The API needs stateless authentication, two roles (`user`, `admin`) and no way to self-escalate. Day 3 evaluated JWT vs OAuth 2.0 and REST vs GraphQL for auth.

## Decision
Email + password login over REST; bcrypt hashing; HS256 JWT with 1-hour expiry and no refresh tokens; secret from the environment (≥ 32 chars). Role and status are re-read from the database on every request; there is no API to create admins or change roles, and a trigger blocks role updates.

## Consequences
+ Forged role claims and tokens of deactivated users are useless.
- One DB lookup per request; users re-login every hour.

## Alternatives considered
OAuth 2.0 provider (external dependency); trusting the token's role claim (escalation risk); GraphQL (rejected for auth).

## Brain notes
[Security model](../../brain/areas/security-model.md)

## Related
NFR-SEC · `app/core/security.py`, `app/core/deps.py`
