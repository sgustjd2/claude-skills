#!/usr/bin/env python3
"""Regenerate the managed Skills Catalog section in README.md from skill manifests."""

import argparse
import json
import sys
from pathlib import Path

START_MARKER = "<!-- claude-skills:skills-catalog:start -->"
END_MARKER = "<!-- claude-skills:skills-catalog:end -->"
COMPACT_THRESHOLD = 5


def escape_cell(text):
    return text.replace("|", "\\|").replace("\n", " ").strip()


def load_root_default_agent(repo_root):
    manifest = repo_root / "manifest.json"
    if manifest.is_file():
        try:
            data = json.loads(manifest.read_text(encoding="utf-8-sig"))
            return data.get("default_agent")
        except (json.JSONDecodeError, OSError):
            return None
    return None


def load_skills(skills_dir, root_default_agent, warnings, errors):
    skills = []
    for manifest_path in sorted(skills_dir.glob("*/skill.json")):
        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"{manifest_path}: cannot parse skill.json ({exc})")
            continue

        name = data.get("name") or manifest_path.parent.name
        description = data.get("description")
        if not description:
            warnings.append(f"{name}: missing description")
            description = ""
        version = data.get("version") or "unknown"
        default_agent = data.get("default_agent") or root_default_agent or "unknown"

        agents = data.get("agents")
        if not isinstance(agents, dict) or not agents:
            warnings.append(f"{name}: missing agents")
            agent_names = []
        else:
            agent_names = list(agents.keys())

        skills.append(
            {
                "name": name,
                "description": description,
                "version": version,
                "default_agent": default_agent,
                "agents": agent_names,
            }
        )

    skills.sort(key=lambda s: s["name"])
    return skills


def render_catalog(skills):
    lines = ["## Skills Catalog", ""]

    if not skills:
        lines.append("No skills registered yet.")
        return "\n".join(lines)

    lines.append("| Skill | Description | Version | Default Agent | Supported Agents |")
    lines.append("| --- | --- | --- | --- | --- |")
    for s in skills:
        agents = ", ".join(f"`{a}`" for a in s["agents"]) if s["agents"] else "—"
        lines.append(
            f"| `{s['name']}` | {escape_cell(s['description'])} | `{s['version']}` "
            f"| `{s['default_agent']}` | {agents} |"
        )

    lines.append("")
    lines.append("### Install Examples")
    lines.append("")

    if len(skills) > COMPACT_THRESHOLD:
        lines.append("```bash")
        lines.append("claude-skills install <skill-name> . --agent <agent>")
        lines.append("claude-skills doctor . --skill <skill-name> --agent <agent>")
        lines.append("```")
        lines.append("")
        lines.append("For skill-specific agents, see the table above.")
    else:
        lines.append("```bash")
        for s in skills:
            agents = s["agents"] or [s["default_agent"]]
            for agent in agents:
                lines.append(f"claude-skills install {s['name']} . --agent {agent}")
        lines.append("```")

    return "\n".join(lines)


def build_block(skills):
    return f"{START_MARKER}\n\n{render_catalog(skills)}\n\n{END_MARKER}"


def apply_block(readme_text, block):
    if readme_text is None:
        return f"# Claude Skills\n\n{block}\n"

    start = readme_text.find(START_MARKER)
    end = readme_text.find(END_MARKER)
    if start != -1 and end != -1 and end > start:
        end += len(END_MARKER)
        return readme_text[:start] + block + readme_text[end:]

    separator = "" if readme_text.endswith("\n\n") else ("\n" if readme_text.endswith("\n") else "\n\n")
    return readme_text + separator + block + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Update the README Skills Catalog section.")
    parser.add_argument("--check", action="store_true", help="report drift without writing")
    parser.add_argument("--strict", action="store_true", help="fail on malformed manifests")
    parser.add_argument("--readme", default="README.md")
    parser.add_argument("--skills-dir", default="skills")
    args = parser.parse_args(argv)

    skills_dir = Path(args.skills_dir)
    readme_path = Path(args.readme)
    repo_root = readme_path.resolve().parent

    if not skills_dir.is_dir():
        print(f"error: skills directory not found: {skills_dir}")
        return 1

    warnings = []
    errors = []
    root_default_agent = load_root_default_agent(repo_root)
    skills = load_skills(skills_dir, root_default_agent, warnings, errors)

    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")

    if args.strict and (errors or warnings):
        print("\nStrict mode: aborting due to manifest issues.")
        return 1
    if errors:
        print("\nManifest errors encountered; aborting.")
        return 1

    current = readme_path.read_text(encoding="utf-8") if readme_path.is_file() else None
    block = build_block(skills)
    updated = apply_block(current, block)

    if updated == current:
        print(f"README is up to date ({len(skills)} skill(s)).")
        return 0

    if args.check:
        print("README is out of date; run scripts/update_readme.py to regenerate.")
        return 1

    readme_path.write_text(updated, encoding="utf-8")
    action = "Created" if current is None else "Updated"
    print(f"{action} {readme_path} Skills Catalog ({len(skills)} skill(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
