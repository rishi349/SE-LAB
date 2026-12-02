"""Fails CI if the brain, skills, ADRs or design doc break SRS rules (PC-1, PC-4, PC-10)."""

from scripts.check_repo import run_checks


def test_repository_structure_is_valid():
    errors = run_checks()
    assert errors == [], "\n".join(errors)
