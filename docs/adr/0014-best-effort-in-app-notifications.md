# ADR-0014: Best-effort in-app notifications without polling

## Status
Accepted — 2026-12-02 (records a decision already implemented)

## Context
The team added notifications after release 1.0. The design says transaction success must not depend on notifications.

## Decision
In-app only. Notifications are written after COMMIT in their own transaction; errors are logged and ignored. Events: sent, received, failed (sender only, no reason), funded. Messages are built on read. The badge updates on page load, after actions (count piggybacked on `GET /wallets/me`) and when the bell opens — no polling.

## Consequences
+ Can never break a transfer; zero background requests.
- A notification can be lost on error; not real-time.

## Alternatives considered
Same-transaction writes (couples money to notifications); polling every 30 s (load grows with users); WebSockets/SSE (complexity); transactional outbox + queue (real-world, too heavy here).

## Brain notes
[Notifications](../../brain/areas/notifications.md)

## Related
`app/modules/notifications/`, `docs/notifications-design.md` · PRs #4, #5
