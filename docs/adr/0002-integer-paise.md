# ADR-0002: Store and exchange money as integer paise

## Status
Accepted — 2026-12-02 (records a decision already implemented)

## Context
Floating-point arithmetic cannot represent many decimal amounts exactly; a ledger must never gain or lose a paisa (Day 3: "should not give floating point errors").

## Decision
Every amount is an `int` number of paise end to end: Pydantic `strict=True` ints in requests, `int` in Python, `INTEGER` with `CHECK (typeof(x) = 'integer')` in SQLite. Rupee strings are only for display.

## Consequences
+ Exact arithmetic; floats and numeric strings are rejected with 422.
- Clients must convert rupees to paise (the demo page does this with integer maths).

## Alternatives considered
`Decimal` (still needs care at the DB boundary); storing rupees as REAL (rounding errors).

## Brain notes
[Ledger model](../../brain/areas/ledger-model.md)

## Related
BR-1 · `app/core/money.py`, `app/db/schema.sql`
