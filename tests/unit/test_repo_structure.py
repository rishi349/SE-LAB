"""Fails CI if the brain, skills, ADRs or design doc break SRS rules (PC-1, PC-4, PC-10)."""

from scripts.check_repo import run_checks


def test_repository_structure_is_valid():
    errors = run_checks()
    assert errors == [], "\n".join(errors)


def test_archived_and_inbox_notes_cannot_be_cited():
    # DEF-12: an ADR citing an archived note used to pass the PC-4 check.
    from scripts.check_repo import BRAIN, is_distilled

    assert is_distilled(BRAIN / "areas" / "idempotency.md")
    assert not is_distilled(BRAIN / "archive" / "README.md")
    assert not is_distilled(BRAIN / "inbox" / "2026-12-02-ai-session-stage-2-restructure.md")
