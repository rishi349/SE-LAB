---
title: Stage 2 Skill Evaluations
para: project
status: distilled
tags: [stage-2, skills, evaluation]
requirements: [SK-7, SK-2, SK-5, SK-6]
updated: 2026-12-02
---
# Stage 2 Skill Evaluations

**Summary:** evaluation cases for the skills due at Stage 2 (SK-7). Run each case, then fill in
the result, who ran it and the date. Do not mark a case passed until it has actually been run.

| Skill | Case | Expected | Result | Run by / date |
|---|---|---|---|---|
| local-check | Run `python -m scripts.local_check` on a clean clone | 5 steps reported; all PASS; server stopped; temp DB deleted | Not yet run | |
| local-check | Run while port is busy or tests fail | Failing step reported as FAIL; exit code 1; server still stopped | Not yet run | |
| brain-refine | Add a raw note to `inbox/`, run the skill | Note moved to the right PARA folder, frontmatter fixed, links repaired, `index.md` and `log.md` updated, `check_repo` passes | Not yet run | |
| brain-refine | Introduce a broken `[[wikilink]]` | Skill finds and repairs it | Not yet run | |
| brain-query | Ask "Why is the idempotency key stored on the transaction row?" | Answer cites [[idempotency]] and ADR-0005 | Not yet run | |
| brain-query | Ask about something not in the vault | Says the vault has no answer and logs an open question | Not yet run | |
| simulate-transfer (SK-3) | — | Stage 3 | Not yet due | |
| brain-ingest (SK-4) | — | Stage 1 skill, not yet created | Missing | |
