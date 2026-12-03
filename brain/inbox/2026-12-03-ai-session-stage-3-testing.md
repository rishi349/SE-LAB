---
title: AI session — Stage 3 testing
para: inbox
status: raw
tags: [ai-session, stage-3]
requirements: [PC-13, SK-3, FR-3]
updated: 2026-12-03
---
# AI session — Stage 3 testing

**Goal:** add the `simulate-transfer` skill, close the FR-3.6/3.7/3.8 test gaps, and record real test results.

**What worked**
- New tests were mutation-checked (rollback broken on purpose → tests failed).
- The skill was exercised against the real services through a stand-in HTTP layer, which caught DEF-11.

**What failed / limits**
- The AI's environment has no FastAPI, so the API-level tests and the real-server skill run were not executed by the AI.
- First draft of the skill had a header-case bug (DEF-11).

**Follow-up:** team runs `python -m scripts.test_report` and `python -m scripts.simulate_transfer`, records results in
[[stage-3-skill-evaluations]], then refines this note with `brain-refine`.
