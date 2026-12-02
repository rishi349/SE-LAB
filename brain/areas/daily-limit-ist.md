---
title: Daily Limit and IST
para: area
status: distilled
tags: [limits, time]
requirements: [FR-2]
adrs: [ADR-0009]
sources: [app/core/clock.py, app/modules/transfers/service.py]
updated: 2026-12-02
---
# Daily Limit and IST

**Summary:** ₹50,000 per transfer and ₹1,00,000 of *successful outgoing* transfers per IST
calendar day, reset at midnight `Asia/Kolkata`.

## Key points
- Day = `Asia/Kolkata` calendar day; IST midnight = 18:30 UTC of the previous day.
- `clock.ist_day_window(now)` → [start, end) in UTC, then `SUM(amount)` of the sender's SUCCESS TRANSFER rows.
- Read under the write lock, so concurrent transfers cannot jointly exceed it ([[concurrency]]).
- Failed attempts and [[admin-funding]] never count.
- Gotcha (tested): 00:30 IST and 06:00 IST are different UTC dates but the same IST day.
- `tzdata` is a dependency so Windows machines know `Asia/Kolkata`.

## Related
[[transfer-flow]] · ADR-0009
