"""Run every check and both product skills, then write the results (Stage 3 evidence).

Usage:
    python -m scripts.test_report                 # full run
    python -m scripts.test_report -- -k transfer  # extra arguments are passed to pytest

Writes:
  * docs/test-results.md                     full report
  * docs/testing.md                          "Execution results" and "Skill evaluation results"
  * skills/simulate-transfer/SKILL.md        "Test results"
Nothing is typed by hand: counts come from pytest's JUnit XML, skill results from their output.
"""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET  # noqa: S405 - parses our own pytest output
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "docs" / "test-results.md"
FOLDERS = ("unit", "integration", "api", "system")
LABELS = {
    "unit": "Unit",
    "integration": "Integration (isolated temp DB)",
    "api": "API / negative / security (HTTP)",
    "system": "System, FR-1 to FR-5 end to end",
}
TESTING_DOC = ROOT / "docs" / "testing.md"
SKILL_DOC = ROOT / "skills" / "simulate-transfer" / "SKILL.md"


def run(command: list[str]) -> tuple[int, str]:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}
    result = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    return result.returncode, (result.stdout + result.stderr).strip()


def ruff(*args: str) -> list[str]:
    exe = shutil.which("ruff")
    return [exe, *args] if exe else [sys.executable, "-m", "ruff", *args]


def folder_of(classname: str) -> str:
    parts = classname.split(".")
    return parts[1] if len(parts) > 1 and parts[0] == "tests" and parts[1] in FOLDERS else "other"


def run_pytest(extra: list[str]) -> tuple[int, dict[str, Counter], list[str], float]:
    with tempfile.TemporaryDirectory() as tmp:
        xml_path = Path(tmp) / "junit.xml"
        code, _ = run([sys.executable, "-m", "pytest", "-q", f"--junitxml={xml_path}", *extra])
        root = ET.parse(xml_path).getroot()  # noqa: S314 - file written by pytest just now
    counts: dict[str, Counter] = defaultdict(Counter)
    failures: list[str] = []
    seconds = 0.0
    for case in root.iter("testcase"):
        folder = folder_of(case.get("classname", ""))
        seconds += float(case.get("time", 0) or 0)
        if case.find("failure") is not None or case.find("error") is not None:
            counts[folder]["failed"] += 1
            failures.append(f"{case.get('classname')}::{case.get('name')}")
        elif case.find("skipped") is not None:
            counts[folder]["skipped"] += 1
        else:
            counts[folder]["passed"] += 1
    return code, counts, failures, seconds


def summary_block(output: str) -> list[str]:
    """The skill's own summary lines (after its 'summary' heading), or its last lines."""
    lines = output.splitlines()
    for i, line in enumerate(lines):
        if line.strip().endswith("summary"):
            block = []
            for ln in lines[i + 1 :]:
                if ln.strip():
                    block.append(ln)
                if ln.startswith("RESULT:"):
                    break
            return block
    return lines[-12:]  # the skill crashed before its summary: show the error


def replace_between(path: Path, name: str, body: str) -> None:
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    text = path.read_text(encoding="utf-8")
    if start not in text or end not in text:
        raise SystemExit(f"{path.relative_to(ROOT)} is missing the {start} / {end} markers")
    head, rest = text.split(start, 1)
    _, tail = rest.split(end, 1)
    path.write_text(f"{head}{start}\n{body}\n{end}{tail}", encoding="utf-8")


def mark(rc: int) -> str:
    return "PASS" if rc == 0 else "FAIL"


def git_commit() -> str:
    code, out = run(["git", "rev-parse", "--short", "HEAD"])
    return out if code == 0 else "unknown"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run all checks and write docs/test-results.md")
    parser.add_argument("pytest_args", nargs="*", help="extra pytest arguments (after --)")
    args = parser.parse_args(argv)

    code, counts, failures, seconds = run_pytest(args.pytest_args)
    ruff_code, _ = run(ruff("check", "."))
    fmt_code, fmt_out = run(ruff("format", "--check", "."))
    repo_code, repo_out = run([sys.executable, "-m", "scripts.check_repo"])
    sim_code, sim_out = run([sys.executable, "-m", "scripts.simulate_transfer"])
    lc_code, lc_out = run([sys.executable, "-m", "scripts.local_check", "--skip-tests"])

    total = Counter()
    rows = []
    for folder in (*FOLDERS, "other"):
        c = counts.get(folder)
        if not c:
            continue
        total.update(c)
        name = f"`tests/{folder}/` — {LABELS[folder]}" if folder in LABELS else "other"
        rows.append(f"| {name} | {c['passed']} | {c['failed']} | {c['skipped']} |")
    ok = code == 0 and ruff_code == 0 and fmt_code == 0 and repo_code == 0
    ok = ok and sim_code == 0 and lc_code == 0

    stamp = datetime.now(UTC).strftime("%Y-%m-%d %H:%M")
    python = f"Python {platform.python_version()} on {platform.system()}"
    meta = f"{stamp} UTC · commit `{git_commit()}` · {python}"
    table = [
        "| Folder | Passed | Failed | Skipped |",
        "|---|---|---|---|",
        *rows,
        f"| **Total** | **{total['passed']}** | **{total['failed']}** | **{total['skipped']}** |",
    ]
    checks = [
        "| Check | Command | Result |",
        "|---|---|---|",
        f"| Lint | `ruff check .` | {mark(ruff_code)} |",
        f"| Format | `ruff format --check .` | {mark(fmt_code)} |",
        f"| Repository structure | `python -m scripts.check_repo` | {mark(repo_code)} |",
    ]
    skills = [
        "| Skill | Command | Result |",
        "|---|---|---|",
        f"| simulate-transfer (SK-3) | `python -m scripts.simulate_transfer` | {mark(sim_code)} |",
        f"| local-check (SK-2) | `python -m scripts.local_check --skip-tests` | {mark(lc_code)} |",
    ]
    sim_summary = ["```text", *summary_block(sim_out), "```"]
    lc_summary = ["```text", *summary_block(lc_out), "```"]
    replace_between(
        TESTING_DOC,
        "results",
        "\n".join(
            [
                f"_Last run: {meta} · overall **{'PASS' if ok else 'FAIL'}**_",
                "",
                *table,
                "",
                *checks,
                *(["", "Failures:", *[f"- `{f}`" for f in failures]] if failures else []),
            ]
        ),
    )
    replace_between(
        TESTING_DOC,
        "skill-results",
        "\n".join(
            [
                f"_Last run: {meta}_",
                "",
                *skills,
                "",
                "**simulate-transfer output**",
                "",
                *sim_summary,
                "",
                "**local-check output** (tests skipped; they ran above)",
                "",
                *lc_summary,
            ]
        ),
    )
    replace_between(SKILL_DOC, "results", "\n".join([f"_Last run: {meta}_", "", *sim_summary]))

    lines = [
        "# Test Results",
        "",
        "Generated by `python -m scripts.test_report` — do not edit by hand; re-run it instead.",
        "",
        "| | |",
        "|---|---|",
        f"| Date (UTC) | {datetime.now(UTC).strftime('%Y-%m-%d %H:%M')} |",
        f"| Commit | `{git_commit()}` |",
        f"| Python | {platform.python_version()} on {platform.system()} |",
        f"| Overall | **{'PASS' if ok else 'FAIL'}** |",
        "",
        "## Pytest by folder",
        "",
        "| Folder | Passed | Failed | Skipped |",
        "|---|---|---|---|",
        *rows,
        f"| **Total** | **{total['passed']}** | **{total['failed']}** | **{total['skipped']}** |",
        "",
        f"Test time: {seconds:.1f} s"
        + (
            f" · extra pytest arguments: `{' '.join(args.pytest_args)}`" if args.pytest_args else ""
        ),
        "",
        "## Other checks",
        "",
        "| Check | Command | Result |",
        "|---|---|---|",
        f"| Lint | `ruff check .` | {mark(ruff_code)} |",
        f"| Format | `ruff format --check .` | {mark(fmt_code)} ({fmt_out.splitlines()[-1]}) |",
        f"| Repository structure | `python -m scripts.check_repo` | {mark(repo_code)} |",
        f"| simulate-transfer skill | `python -m scripts.simulate_transfer` | {mark(sim_code)} |",
        f"| local-check skill | `python -m scripts.local_check --skip-tests` | {mark(lc_code)} |",
        "",
        "## simulate-transfer output",
        "",
        *sim_summary,
        "",
    ]
    if failures:
        lines += ["## Failures", "", *[f"- `{name}`" for name in failures], ""]
    if repo_code:
        lines += ["## Repository structure problems", "", "```", repo_out, "```", ""]
    OUTPUT.write_text("\n".join(lines), encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print("\n".join(lines))
    print(f"Written to {OUTPUT.relative_to(ROOT)}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
