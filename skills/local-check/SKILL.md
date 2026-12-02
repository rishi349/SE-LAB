---
name: local-check
description: Check the project works on this machine before a commit or PR — build, run the test suite, start the server on a disposable database, call the read-only health endpoint, and report pass/fail for each step.
---

# local-check (SRS SK-2)

Implements SK-2 with [scripts/local_check.py](../../scripts/local_check.py). Background on the
test setup: [Testing strategy](../../brain/areas/testing-strategy.md) and
[Git workflow and CI](../../brain/areas/git-workflow-ci.md).

## Run
From the repository root (virtualenv active, `pip install -r requirements-dev.txt` done):
```bash
python -m scripts.local_check
```
Add `--skip-tests` for a quick server-only check.

## What it does
| Step | Action | PASS when |
|---|---|---|
| 1. build | compiles `app/` and `scripts/`, imports `app.main` | no syntax or import errors |
| 2. tests | `python -m pytest -q` | exit code 0 |
| 3. start server | `uvicorn app.main:create_app --factory` on a free port, **temporary database**, throwaway JWT secret | `/api/v1/health` answers within 30 s |
| 4. read-only endpoint | `GET /api/v1/health` | body is `{"status": "ok"}` |
| 5. report and clean up | stops the server, deletes the temporary folder, prints a summary | always runs |

Exit code 0 = all PASS, 1 = something failed. Your real `.env` and `data/ledger.db` are never used
or modified.

## Before a PR also run
```bash
ruff check .
ruff format --check .
python -m scripts.check_repo
```

## Report
Paste the summary block into the PR description, and record evaluation runs in
`brain/projects/stage-2-skill-evaluations.md`.
