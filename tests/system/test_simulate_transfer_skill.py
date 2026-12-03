"""SK-3: the simulate-transfer skill runs end to end against a real server (system test)."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_simulate_transfer_skill_passes():
    result = subprocess.run(  # noqa: S603 - fixed command, no user input
        [sys.executable, "-m", "scripts.simulate_transfer"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=180,
    )
    assert result.returncode == 0, result.stdout[-3000:] + result.stderr[-3000:]
    assert "RESULT: PASS" in result.stdout
    assert "Idempotent-Replayed: True" in result.stdout
