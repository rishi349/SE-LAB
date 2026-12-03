---
title: Stage 3 Skill Evaluations
para: project
status: distilled
tags: [stage-3, skills, evaluation]
requirements: [SK-7, SK-3, SK-2]
updated: 2026-12-03
---
# Stage 3 Skill Evaluations

**Summary:** SK-7 evaluation record for Stage 3. Only mark a case PASS after running it for real.
The latest generated results for simulate-transfer and local-check are in `docs/testing.md` §4
(written by `python -m scripts.test_report`).

| Skill | Case | Expected | Result | Run by / date |
|---|---|---|---|---|
| simulate-transfer | `python -m scripts.simulate_transfer` on a real server | All 7 steps PASS; `RESULT: PASS`; temp DB deleted | PASS (7/7 steps) | Rishi / 2026-12-03 |
| simulate-transfer | Same logic against a stand-in HTTP layer over the real services | 7/7 PASS, no leftover server or temp DB | PASS, 5 runs in a row (after fixing DEF-11) | AI session, 2026-12-03 |
| simulate-transfer | Negative check: make both concurrent transfers affordable | Step 5 FAIL, exit code 1 | FAIL reported as expected | AI session, 2026-12-03 |
| simulate-transfer | `pytest tests/system/test_simulate_transfer_skill.py` | 1 passed | PASS (part of 185 passed) | Rishi / 2026-12-03 |
| local-check | `python -m scripts.local_check` on a clean clone | 5 steps PASS | PASS with --skip-tests (tests ran separately: 185 passed) | Rishi / 2026-12-03 |
| brain-query | "Which tests prove a failed transfer rolls back?" | Cites [[concurrency]] and `docs/defects.md` DEF-04 | PASS (cited `brain/areas/concurrency.md`, `brain/areas/testing-strategy.md`, `brain/projects/stage-3-review.md`, `docs/defects.md` DEF-04) | Rishi via Antigravity / 2026-12-03 |
| brain-refine | Refine the Stage 3 ai-session note | Note filed, index and log updated, `check_repo` passes | PASS (moved `2026-12-03-ai-session-stage-3-testing.md` to `projects/`, distilled, updated index & log, `check_repo` OK) | Rishi via Antigravity / 2026-12-03 |
| brain-ingest (SK-4) | — | Stage 1 skill | Missing | |
