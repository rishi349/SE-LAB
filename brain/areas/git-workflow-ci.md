---
title: Git Workflow and CI
para: area
status: distilled
tags: [ci, git]
requirements: [PC-8, PC-9, PC-10]
adrs: [ADR-0015]
sources: [.github/workflows/ci.yml, docs/ci.md]
updated: 2026-12-02
---
# Git Workflow and CI

**Summary:** `feature/*` → PR → `dev` → (stable) → `main`; every push and PR runs secret
scanning, Ruff, Pytest and the repository structure check.

## Key points
- CI jobs: (1) gitleaks over full history + fail if `.env` is tracked; (2) Python 3.12, install,
  `ruff check`, `ruff format --check`, `pytest`, `python -m scripts.check_repo` (SKILL.md and
  brain link validation, PC-10).
- Protect `main` and `dev`; require both jobs green.
- **Lesson learned:** GitHub's PR base defaults to `main` — PRs #1, #3, #4, #5 went to `main`
  instead of `dev`. Always check the base dropdown ([[stage-2-review]]).
- Lesson learned: copying a folder *into* the repo instead of its contents (PR #4) passed CI
  because nothing in `app/` changed — always check `git status` before committing.

## Related
[[testing-strategy]] · [[security-model]] · ADR-0015
