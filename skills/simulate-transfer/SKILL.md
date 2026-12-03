---
name: simulate-transfer
description: Demonstrate the ledger's core guarantees end to end over HTTP on a disposable database — two test wallets, a transfer with an idempotency key, a replay, two concurrent transfers racing for the same balance, and reconciliation — then summarise balances and consistency.
---

# simulate-transfer (SRS SK-3, expected outcome §7.1)

Implemented by [scripts/simulate_transfer.py](../../scripts/simulate_transfer.py). Background:
[Transfer flow](../../brain/areas/transfer-flow.md), [Idempotency](../../brain/areas/idempotency.md),
[Concurrency](../../brain/areas/concurrency.md), [Reconciliation](../../brain/areas/reconciliation.md).

## Run
From the repository root (virtualenv active, `pip install -r requirements-dev.txt` done):
```bash
python -m scripts.simulate_transfer
```
Takes about 5–10 seconds. Exit code 0 = PASS, 1 = FAIL.

## What it does
| Step | Action (all over HTTP to a server it starts) | PASS when |
|---|---|---|
| 1 | Seeds an admin in the temp DB, registers a sender and a recipient (two wallets) | both registered |
| 2 | Admin funds the sender ₹1,000; records initial balances | sender ₹1,000.00, recipient ₹0.00 |
| 3 | Transfer ₹300 with an `Idempotency-Key` | HTTP 201, `SUCCESS` |
| 4 | Replays the identical request with the same key | same transaction ID, `Idempotent-Replayed: true`, balance unchanged |
| 5 | Two **concurrent** ₹500 transfers (different keys) when only ₹700 is left | exactly 1 succeeds, 1 is `TRANSFER_FAILED` |
| 6 | Admin runs reconciliation | `COMPLETED_CLEAN` |
| 7 | Compares final balances with the expected arithmetic | sender ₹200.00, recipient ₹800.00, total = ₹1,000.00 funded |

## Safety (SK-8, §7.1)
- Uses a **temporary database** that is deleted at the end; never reads or changes `.env` or `data/ledger.db`.
- Generates its own throwaway JWT secret and passwords; prints no credentials.
- Never deletes committed records; the whole temp database is discarded.

## Tests
- `tests/system/test_simulate_transfer_skill.py` runs this skill against a live server on every CI run.
- `python -m scripts.test_report` runs it and writes the latest output below and in
  `docs/testing.md` §4.

## Test results
<!-- results:start -->
_Last run: 2026-12-03 04:57 UTC · commit `228a12b` · Python 3.14.6 on Windows_

```text
  PASS  1. create two test wallets: sender USR3VWEC6WFK0, recipient USR3TNB1ZWJHR
  PASS  2. initial balances: sender ₹1,000.00, recipient ₹0.00
  PASS  3. transfer with idempotency key: HTTP 201, SUCCESS, ₹300.00
  PASS  4. replay does not create another transfer: HTTP 201, same transaction: True, Idempotent-Replayed: True, sender balance ₹700.00
  PASS  5. two concurrent transfers (race prevention): 1 succeeded, 1 rejected as TRANSFER_FAILED (each ₹500.00, only ₹700.00 available)
  PASS  6. reconciliation: COMPLETED_CLEAN, 0 discrepancies
  PASS  7. final balances match expected arithmetic: sender ₹200.00 (expected ₹200.00), recipient ₹800.00 (expected ₹800.00), total ₹1,000.00 = funded ₹1,000.00
RESULT: PASS
```
<!-- results:end -->

## Report
Add a row to `brain/log.md` for each manual run.
