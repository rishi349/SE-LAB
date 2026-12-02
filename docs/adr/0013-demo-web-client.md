# ADR-0013: Serve a demo web client from the backend

## Status
Accepted — 2026-12-02 (records a decision already implemented)

## Context
Testing and demonstrating through Swagger alone was slow and confusing (copying tokens, typing paise).

## Decision
A single static HTML/JS page at `/demo` (and `/` redirects there) calls only the public `/api/v1` endpoints. It has no privileges, is excluded from the OpenAPI spec and needs no CORS change.

## Consequences
+ Easy demos and manual testing; all rules still enforced by the API.
- One more file to maintain; not a production frontend.

## Alternatives considered
Separate React app (needs Node.js and CORS); Swagger only.

## Brain notes
[Architecture overview](../../brain/areas/architecture-overview.md)

## Related
`app/static/demo.html`, `app/main.py`
