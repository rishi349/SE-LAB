# ADR-0009: Transfer limits counted per IST calendar day

## Status
Accepted — 2026-12-02 (records a decision already implemented)

## Context
The finalized design sets ₹50,000 per transfer and ₹1,00,000 successful outgoing per day. Users are in India, so "a day" must mean an IST day.

## Decision
Store all timestamps in UTC; compute the day window from `Asia/Kolkata` midnight; sum only the sender's SUCCESS transfers inside it, under the write lock. Failed attempts and admin funding never count.

## Consequences
+ Matches user expectations; deterministic tests at IST midnight.
- Needs `tzdata` on Windows.

## Alternatives considered
UTC day (resets at 05:30 IST); rolling 24 hours (harder to explain).

## Brain notes
[Daily limit and IST](../../brain/areas/daily-limit-ist.md)

## Related
FR-2 · `app/core/clock.py`, `app/modules/transfers/service.py`
