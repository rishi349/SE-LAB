# ADR-0012: Scope reductions: one INR wallet, no freeze, no reversals

## Status
Accepted — 2026-12-02 (records a decision already implemented)

## Context
The Stage 1 SRS described multi-currency wallets, a separate wallet-creation endpoint, wallet freezing, reversals and email search. The team cut scope to fit the timeline.

## Decision
One INR wallet per user, created automatically at registration with ₹0; no wallet endpoint or deletion; no freeze/unfreeze; no reversal feature; admin search by User ID only.

## Consequences
+ Smaller, testable system that can be finished and explained.
- SRS items FR-1.2 (multiple wallets) and the reversal part of FR-4 are not delivered; this must be stated at review.

## Alternatives considered
Implementing the full SRS scope (not feasible in the time available).

## Brain notes
[Design evolution](../../brain/resources/design-evolution.md), [Ledger model](../../brain/areas/ledger-model.md)

## Related
FR-1, FR-4 · `app/modules/auth/service.py`
