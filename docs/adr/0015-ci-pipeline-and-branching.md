# ADR-0015: CI pipeline and branching strategy

## Status
Accepted — 2026-12-02 (records a decision already implemented)

## Context
Four people commit to one repository; broken or secret-leaking code must not reach `main` (PC-8 to PC-11).

## Decision
Branches: `feature/*` → PR → `dev` → `main`. GitHub Actions on every push/PR to `main`/`dev`: gitleaks over full history, no tracked `.env`, Ruff lint and format, Pytest on fresh temp databases, and `scripts/check_repo.py` (SKILL.md and brain link validation).

## Consequences
+ Problems caught before merge (Ruff caught an import-order issue).
- Requires branch protection to be enforced; PR base must be set to `dev` manually.

## Alternatives considered
Direct commits to `main` (no review, no CI gate).

## Brain notes
[Git workflow and CI](../../brain/areas/git-workflow-ci.md), [Testing strategy](../../brain/areas/testing-strategy.md)

## Related
PC-8, PC-10, PC-11 · `.github/workflows/ci.yml`
