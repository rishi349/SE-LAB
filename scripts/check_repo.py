"""Repository structure checks for the Second Brain, Agent Skills, ADRs and design doc.

Covers SRS PC-1 (PARA vault), PC-2 (wikilinks), PC-3 (stage review), PC-4 (ADRs and skills
cite distilled notes), SK-1 (skill format), PC-10 (note and broken-link validation) and the
Stage 2 design deliverables.

Usage:
    python -m scripts.check_repo            # exit code 1 if anything is wrong
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRAIN = ROOT / "brain"
PARA_FOLDERS = {"inbox": "inbox", "projects": "project", "areas": "area", "resources": "resource"}
REQUIRED_SKILLS = [
    "skills/brain/brain-refine/SKILL.md",
    "skills/brain/brain-query/SKILL.md",
    "skills/local-check/SKILL.md",
]
STAGE_REVIEW = BRAIN / "projects" / "stage-2-review.md"
REVIEW_HEADINGS = ["What worked", "What did not work", "What should change"]
ADR_HEADINGS = ["Status", "Context", "Decision", "Consequences"]
DESIGN_DOC = ROOT / "docs" / "DESIGN.md"
DESIGN_DIAGRAMS = ["flowchart", "classDiagram", "sequenceDiagram", "erDiagram", "stateDiagram"]

FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.S)
WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
MDLINK_RE = re.compile(r"\]\(([^)\s]+\.md)(?:#[^)]*)?\)")
CODE_RE = re.compile(r"```.*?```|`[^`\n]*`", re.S)


def frontmatter(path: Path) -> dict[str, str]:
    match = FRONTMATTER_RE.match(path.read_text(encoding="utf-8"))
    if not match:
        return {}
    fields = {}
    for line in match.group(1).splitlines():
        if ":" in line and not line.startswith((" ", "-")):
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return fields


def without_code(text: str) -> str:
    return CODE_RE.sub("", text)


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def brain_notes() -> list[Path]:
    return sorted(p for p in BRAIN.rglob("*.md") if ".obsidian" not in p.parts)


def is_distilled(path: Path) -> bool:
    """A citable note: distilled, and not in inbox/ (unreviewed) or archive/ (superseded)."""
    if not path.is_file() or BRAIN not in path.parents:
        return False
    if {"inbox", "archive"} & set(path.relative_to(BRAIN).parts):
        return False
    return frontmatter(path).get("status") == "distilled"


def linked_files(path: Path) -> list[Path]:
    text = without_code(path.read_text(encoding="utf-8"))
    return [(path.parent / target).resolve() for target in MDLINK_RE.findall(text)]


def check_brain(errors: list[str]) -> None:
    for name in ("index.md", "log.md"):
        if not (BRAIN / name).is_file():
            errors.append(f"brain/{name} is missing")
    for folder in [*PARA_FOLDERS, "archive"]:
        if not any((BRAIN / folder).rglob("*.md")):
            errors.append(f"brain/{folder}/ is missing or has no notes")
    for folder, para in PARA_FOLDERS.items():
        for note in sorted((BRAIN / folder).rglob("*.md")):
            meta = frontmatter(note)
            if not meta:
                errors.append(f"{rel(note)}: missing frontmatter")
                continue
            for key in ("title", "para", "status", "updated"):
                if not meta.get(key):
                    errors.append(f"{rel(note)}: frontmatter field '{key}' is missing")
            if meta.get("para") and meta["para"] != para:
                errors.append(f"{rel(note)}: para should be '{para}', not '{meta['para']}'")
            if meta.get("status") not in (None, "raw", "distilled"):
                errors.append(f"{rel(note)}: status must be 'raw' or 'distilled'")
    if not STAGE_REVIEW.is_file():
        errors.append("brain/projects/stage-2-review.md (Stage 2 review note) is missing")
    else:
        text = STAGE_REVIEW.read_text(encoding="utf-8")
        for heading in REVIEW_HEADINGS:
            if f"## {heading}" not in text:
                errors.append(f"stage-2-review.md: section '## {heading}' is missing")


def check_links(errors: list[str]) -> None:
    stems = {p.stem.lower() for p in brain_notes()}
    for note in brain_notes():
        text = without_code(note.read_text(encoding="utf-8"))
        for target in WIKILINK_RE.findall(text):
            if Path(target.strip()).stem.lower() not in stems:
                errors.append(f"{rel(note)}: broken wikilink [[{target}]]")
    scanned = [*brain_notes(), DESIGN_DOC, *sorted((ROOT / "docs" / "adr").glob("*.md"))]
    scanned += sorted((ROOT / "skills").rglob("*.md"))
    for path in scanned:
        if not path.is_file():
            continue
        for target in linked_files(path):
            if not target.exists():
                errors.append(f"{rel(path)}: broken link to {target.name}")


def check_skills(errors: list[str]) -> None:
    for required in REQUIRED_SKILLS:
        if not (ROOT / required).is_file():
            errors.append(f"{required} is missing")
    skill_files = sorted((ROOT / "skills").rglob("SKILL.md"))
    skill_files += sorted((ROOT / ".claude" / "skills").rglob("SKILL.md"))
    for skill in skill_files:
        meta = frontmatter(skill)
        if meta.get("name") != skill.parent.name:
            errors.append(f"{rel(skill)}: frontmatter name must equal folder '{skill.parent.name}'")
        if not meta.get("description"):
            errors.append(f"{rel(skill)}: frontmatter description is missing")
        if not any(is_distilled(target) for target in linked_files(skill)):
            errors.append(f"{rel(skill)}: must cite at least one distilled brain/ note (PC-4)")


def check_adrs(errors: list[str]) -> None:
    adrs = sorted((ROOT / "docs" / "adr").glob("[0-9][0-9][0-9][0-9]-*.md"))
    if not adrs:
        errors.append("docs/adr/ has no ADRs (expected NNNN-title.md files)")
    for adr in adrs:
        text = adr.read_text(encoding="utf-8")
        for heading in ADR_HEADINGS:
            if f"## {heading}" not in text:
                errors.append(f"{rel(adr)}: section '## {heading}' is missing")
        if not any(is_distilled(target) for target in linked_files(adr)):
            errors.append(f"{rel(adr)}: must cite at least one distilled brain/ note (PC-4)")


def check_design_doc(errors: list[str]) -> None:
    if not DESIGN_DOC.is_file():
        errors.append("docs/DESIGN.md is missing")
        return
    blocks = re.findall(r"```mermaid\n(\S+)", DESIGN_DOC.read_text(encoding="utf-8"))
    for kind in DESIGN_DIAGRAMS:
        if not any(block.startswith(kind) for block in blocks):
            errors.append(f"docs/DESIGN.md: no Mermaid '{kind}' diagram")


def run_checks() -> list[str]:
    errors: list[str] = []
    check_brain(errors)
    check_links(errors)
    check_skills(errors)
    check_adrs(errors)
    check_design_doc(errors)
    return errors


def main() -> int:
    errors = run_checks()
    for error in errors:
        print(f"FAIL  {error}")
    print("Repository structure: OK" if not errors else f"{len(errors)} problem(s) found")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
