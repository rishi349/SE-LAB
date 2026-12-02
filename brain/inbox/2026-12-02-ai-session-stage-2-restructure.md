---
title: AI session — Stage 2 repository restructure
para: inbox
status: raw
tags: [ai-session, stage-2]
requirements: [PC-13]
updated: 2026-12-02
---
# AI session — Stage 2 repository restructure

**Goal:** make the repo match the Stage 2 deliverables: PARA vault in `brain/`, skills in
`skills/`, one design doc with UML/ER diagrams, ADRs citing distilled notes.

**What worked**
- Auditing first: none of the four requirements existed yet.
- Writing `scripts/check_repo.py` first, so "done" was defined and is now enforced in CI.
- Moving old drafts with `git mv` kept their history in `brain/archive/`.

**What did not / watch out**
- The AI had no access to the original Phase 2/4 decisions beyond the design drafts in the repo;
  the team must review the ADRs against what was actually agreed.
- Skill evaluations were written but not run; they must be run by the team.

**Follow-up:** run `brain-refine` on this note (move to archive once reviewed). See [[stage-2-review]].
