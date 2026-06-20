#!/usr/bin/env python3
"""Validate skill directory structure under a root (default: skills)."""

import sys
from pathlib import Path

MAX_SKILL_LINES = 500


def parse_frontmatter(text):
    """Return the YAML frontmatter block as a dict of top-level keys, or None."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fields = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        if ":" in line and not line.startswith((" ", "\t")):
            key = line.split(":", 1)[0].strip()
            if key:
                fields[key] = line.split(":", 1)[1].strip()
    return None


def is_valid_name(name):
    return name == name.lower() and all(c.isalnum() or c == "-" for c in name) and name.strip("-") != ""


def validate_skill(skill_dir):
    errors = []
    warnings = []
    name = skill_dir.name

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        errors.append(f"{name}: missing SKILL.md")
        return errors, warnings

    text = skill_md.read_text(encoding="utf-8-sig")
    fields = parse_frontmatter(text)
    if fields is None:
        errors.append(f"{name}: SKILL.md must start with YAML frontmatter delimited by '---'")
        return errors, warnings

    if "name" not in fields:
        errors.append(f"{name}: frontmatter missing 'name'")
    if "description" not in fields:
        errors.append(f"{name}: frontmatter missing 'description'")

    fm_name = fields.get("name", "")
    if fm_name and fm_name != name:
        errors.append(f"{name}: directory name does not match frontmatter name '{fm_name}'")
    if fm_name and not is_valid_name(fm_name):
        errors.append(f"{name}: name must be lowercase and hyphen-separated")
    if "description" in fields and not fields["description"]:
        errors.append(f"{name}: description must not be empty")

    line_count = len(text.splitlines())
    if line_count > MAX_SKILL_LINES:
        warnings.append(f"{name}: SKILL.md is long ({line_count} lines); consider moving detail into references/")

    for zip_path in skill_dir.rglob("*.zip"):
        warnings.append(f"{name}: zip file present and should not be committed: {zip_path}")

    return errors, warnings


def main(argv):
    root = Path(argv[1]) if len(argv) > 1 else Path("skills")
    if not root.is_dir():
        print(f"error: root directory not found: {root}")
        return 2

    skill_dirs = sorted(d for d in root.iterdir() if d.is_dir())
    if not skill_dirs:
        print(f"warning: no skill directories found under {root}")
        return 0

    all_errors = []
    all_warnings = []
    for skill_dir in skill_dirs:
        errors, warnings = validate_skill(skill_dir)
        all_errors.extend(errors)
        all_warnings.extend(warnings)

    for w in all_warnings:
        print(f"WARN  {w}")
    for e in all_errors:
        print(f"ERROR {e}")

    print(f"\nChecked {len(skill_dirs)} skill(s): {len(all_errors)} error(s), {len(all_warnings)} warning(s).")
    return 1 if all_errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
