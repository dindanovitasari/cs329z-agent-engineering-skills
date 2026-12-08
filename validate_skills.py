#!/usr/bin/env python3
"""Validate the Stanford CS329Z Agent Engineering skill pack."""

from __future__ import annotations

import re
import sys
from pathlib import Path

BASE_PATH = Path(__file__).resolve().parent

EXPECTED_SKILLS = [
    "agent-architecture-context",
    "agent-rag-tools-mcp",
    "agent-memory-multiagent",
    "agent-data-optimization",
    "agent-evals-benchmarks",
    "agent-safety-specialized",
]

REQUIRED_SECTIONS = [
    "## When to use",
    "## Core Decision Framework",
    "## Process",
    "## Common Failure Modes",
    "## References",
]


def parse_frontmatter(content: str) -> tuple[bool, dict, str]:
    if not content.startswith("---"):
        return False, {}, "Missing opening YAML frontmatter '---'"
    m = re.match(r"^---\r?\n(.*?)\r?\n---", content, re.DOTALL)
    if not m:
        return False, {}, "Unclosed YAML frontmatter"
    raw = m.group(1)
    name_m = re.search(r"^name:[ \t]*(.*)$", raw, re.MULTILINE)
    desc_m = re.search(r"^description:[ \t]*(.*)$", raw, re.MULTILINE)
    if not name_m:
        return False, {}, "Missing 'name' in frontmatter"
    if not desc_m:
        return False, {}, "Missing 'description' in frontmatter"
    name = name_m.group(1).strip().strip('"').strip("'")
    if not name:
        return False, {}, "Empty 'name' in frontmatter"
    desc_val = desc_m.group(1).strip()
    if desc_val in (">-", "|", ">", "|-"):
        # Multi-line YAML block: verify indented lines follow
        after = raw[desc_m.end():]
        lines = [l.strip() for l in after.splitlines() if l.strip()]
        if not lines:
            return False, {}, "Empty multi-line 'description' in frontmatter"
    elif not desc_val:
        return False, {}, "Empty 'description' in frontmatter"
    return True, {"name": name}, "OK"


def validate_skill(skill_dir: Path) -> tuple[bool, list[str], int]:
    errors = []
    warnings = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return False, ["SKILL.md not found"], 0

    try:
        content = skill_md.read_text(encoding="utf-8")
    except Exception as exc:
        return False, [f"Cannot read SKILL.md as UTF-8: {exc}"], 0

    lines = content.splitlines()
    if len(lines) < 40:
        errors.append(f"SKILL.md too short ({len(lines)} lines < 40)")
    elif len(lines) > 200:
        warnings.append(f"SKILL.md exceeds 200 lines ({len(lines)} lines)")

    ok_fm, fm, msg = parse_frontmatter(content)
    if not ok_fm:
        errors.append(f"Frontmatter error: {msg}")
    elif fm.get("name") != skill_dir.name:
        errors.append(
            f"Frontmatter name '{fm.get('name')}' != directory '{skill_dir.name}'"
        )

    for sec in REQUIRED_SECTIONS:
        if sec not in content:
            errors.append(f"Missing required section: {sec}")

    refs_dir = skill_dir / "references"
    if not refs_dir.is_dir():
        errors.append("Missing references/ directory")
        return False, errors + warnings, 0

    linked_refs = set(re.findall(r"\((references/[^)]+\.md)\)", content))
    if not linked_refs:
        errors.append("No references/*.md links found in SKILL.md")

    for rel in sorted(linked_refs):
        ref_path = skill_dir / rel
        if refs_dir.resolve() not in ref_path.resolve().parents:
            errors.append(f"Reference link escapes references/: {rel}")
            continue
        if not ref_path.exists():
            errors.append(f"Broken reference link: {rel}")
            continue
        ref_lines = ref_path.read_text(encoding="utf-8").splitlines()
        if len(ref_lines) <= 50:
            errors.append(
                f"Reference file too thin ({len(ref_lines)} lines <= 50): {rel}"
            )

    actual_refs = {f"references/{p.name}" for p in refs_dir.glob("*.md")}
    orphans = sorted(actual_refs - linked_refs)
    for orph in orphans:
        errors.append(f"Orphan reference file not linked in SKILL.md: {orph}")

    for warn in warnings:
        print(f"  WARN  {skill_dir.name}: {warn}")

    return len(errors) == 0, errors, len(actual_refs)


def main() -> int:
    print("Validating CS329Z Agent Engineering Skill Pack...\n")
    failures = []
    total_refs = 0

    # Check for unexpected PDFs inside pack
    pdfs = list(BASE_PATH.rglob("*.pdf"))
    if pdfs:
        failures.append(f"Found unexpected PDF files inside pack: {pdfs}")

    # Check skill directories
    found_dirs = sorted(
        d.name for d in BASE_PATH.iterdir()
        if d.is_dir() and not d.name.startswith(".") and d.name != "__pycache__"
    )
    if found_dirs != sorted(EXPECTED_SKILLS):
        failures.append(
            f"Skill directory mismatch. Expected {sorted(EXPECTED_SKILLS)}, found {found_dirs}"
        )

    valid_count = 0
    for name in EXPECTED_SKILLS:
        sdir = BASE_PATH / name
        if not sdir.is_dir():
            print(f"  FAIL  {name}: directory missing")
            failures.append(f"{name}: directory missing")
            continue
        ok, errs, ref_count = validate_skill(sdir)
        total_refs += ref_count
        if ok:
            valid_count += 1
            print(f"  PASS  {name} ({ref_count} references)")
        else:
            print(f"  FAIL  {name}")
            for e in errs:
                print(f"        - {e}")
                failures.append(f"{name}: {e}")

    print("\n" + "-" * 50)
    print(f"Skills valid: {valid_count}/{len(EXPECTED_SKILLS)}")
    print(f"Reference files verified: {total_refs}")

    if failures:
        print(f"Validation FAILED with {len(failures)} error(s).")
        return 1

    print("Validation PASSED cleanly.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
