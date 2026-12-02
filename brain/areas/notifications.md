---
title: Notifications
para: area
status: distilled
tags: [notifications, feature]
requirements: [FR-2]
adrs: [ADR-0014]
sources: [app/modules/notifications/service.py, docs/notifications-design.md]
updated: 2026-12-02
---
# Notifications

**Summary:** in-app notifications (sent, received, failed, funded) written after the money
transaction commits, best-effort, so they can never break a transfer.

## Key points
- In-app only: bell + unread badge on `/demo`. No email/SMS/push.
- Events: sent (sender), received (recipient), failed (sender only, no reason), funded (user).
- Admin gets none. Users can only view and mark read.
- Written **after COMMIT** in `notify_transaction`, wrapped in try/except ([[transfer-flow]], [[admin-funding]]).
- Replays never reach the notifier → no duplicates ([[idempotency]]); `UNIQUE(user_id, transaction_id, type)` is the backup.
- Messages built on read with current names → purged users show as "a deleted user" ([[account-deletion]]).
- Badge: no polling. Updates on page load, after actions (`unread_notifications` piggybacked on
  `GET /wallets/me`) and when the bell is opened.
- Real systems use a transactional outbox + queue and push services (FCM/APNs, WebSockets/SSE);
  this is the simplified best-effort version.
- Not part of the ledger; [[reconciliation]] ignores it.

## Related
ADR-0014 · PRs #4, #5
