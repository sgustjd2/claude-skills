#!/usr/bin/env python3
"""Validate and package a single skill directory into a zip archive."""

import sys
import zipfile
from pathlib import Path

import validate_skill_structure as validator

EXCLUDE_DIRS = {"__pycache__", ".git"}
EXCLUDE_SUFFIXES = {".pyc", ".zip", ".log"}
EXCLUDE_NAMES = {".DS_Store"}


def should_include(path):
    if path.name in EXCLUDE_NAMES:
        return False
    if path.suffix in EXCLUDE_SUFFIXES:
        return False
    if any(part in EXCLUDE_DIRS for part in path.parts):
        return False
    return True


def main(argv):
    if len(argv) < 2:
        print("usage: python scripts/package_skill.py <skill_dir> [output_dir]")
        return 2

    skill_dir = Path(argv[1])
    output_dir = Path(argv[2]) if len(argv) > 2 else Path("dist")

    if not skill_dir.is_dir():
        print(f"error: skill directory not found: {skill_dir}")
        return 2

    errors, warnings = validator.validate_skill(skill_dir)
    for w in warnings:
        print(f"WARN  {w}")
    if errors:
        for e in errors:
            print(f"ERROR {e}")
        print("\nValidation failed; not packaging.")
        return 1

    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / f"{skill_dir.name}.zip"

    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(skill_dir.rglob("*")):
            if not file_path.is_file() or not should_include(file_path):
                continue
            arcname = file_path.relative_to(skill_dir.parent)
            zf.write(file_path, arcname)

    print(f"Packaged: {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
