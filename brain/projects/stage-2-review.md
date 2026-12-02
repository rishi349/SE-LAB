---
title: Stage 2 Review
para: project
status: distilled
tags: [stage-2, review]
requirements: [PC-3]
updated: 2026-12-02
---
# Stage 2 Review

**Summary:** review of the design stage (PC-3). Draft prepared on 2026-12-02; every member should
add or correct points before submission.

## What worked
- One consolidated design ([[design-evolution]]) instead of five drafts; decisions now live as ADRs ([[adr-index]]).
- Feature branches + PRs with CI: Ruff caught an import-sorting problem before merge ([[git-workflow-ci]]).
- 171 automated tests pass, including concurrency and idempotency ([[testing-strategy]]).
- Notifications were designed and discussed (polling vs piggyback vs push) before any code was written ([[notifications]]).

## What did not work
- The design was spread over five files that contradicted each other and the code; API paths drifted from the Phase 5 table.
- GitHub's PR base defaults to `main`: PRs #1, #3, #4 and #5 were merged into `main` instead of `dev`.
- PR #4 committed the notification files inside an extra folder, so the feature was inactive until PR #5. CI stayed green because `app/` was unchanged.
- A branch was pushed from an old local folder with unrelated history (`feature/notifications`).
- No GitHub issues, release tags or changelog yet (PC-8, PC-9).
- The vault was flat (no PARA) and skills/ADRs only existed informally until this stage.

## What should change
- Check the PR **base** dropdown every time; protect `main` so only `dev` can merge into it.
- Run the `local-check` skill and `git status` before every commit.
- Create one GitHub issue per task and reference it in the PR (PC-8); tag releases and keep a changelog (PC-9).
- Every member adds or refines notes through their own PRs (PC-6, PC-7), using `brain-refine`.
- Remaining Stage 1 gaps: root `AGENTS.md` (PC-5) and the `brain-ingest` skill (SK-4).

## Skill evaluations
See [[stage-2-skill-evaluations]].
