# Repository Instructions

## Purpose

This repository stores reusable Claude Skills, Claude Code commands, prompts, templates, and agent harness utilities.

## General Rules

- Do not read or print secrets.
- Do not commit `.env`, credentials, tokens, private keys, or generated skill zip files.
- Keep skills self-contained under `skills/<name>/`.
- Keep Claude Code commands under `claude-commands/`.
- Keep long prompts under `prompts/`.
- Keep templates under `templates/`.
- Keep scripts small and dependency-light.
- Use Python standard library for utility scripts.
- Avoid excessive comments.
- Use comments only for non-obvious logic.
- Preserve existing user content when updating files.

## Skill Authoring Rules

- Every skill must contain `SKILL.md`.
- Skill names must be lowercase and hyphen-separated.
- Frontmatter must include only `name` and `description`.
- Keep `SKILL.md` focused and operational.
- Move large reference material into `references/`.
- Put reusable templates in `assets/templates/` when they belong to a specific skill.
- Do not bundle large files.

## README Skills Catalog

- `README.md` has a managed Skills Catalog generated from `skills/*/skill.json`.
- Do not manually edit the section between the `claude-skills:skills-catalog` markers.
- When adding, updating, or deleting a skill, regenerate it:

```bash
python scripts/update_readme.py
```

- In review/check mode, verify it is current:

```bash
python scripts/update_readme.py --check
```

## Validation

Run this after editing skills:

```bash
python scripts/validate_skill_structure.py skills
```

## Packaging

Package a skill with:

```bash
python scripts/package_skill.py skills/harness-architect
```

Generated zip files must stay out of git.

## Git Rules

- Check `git status` before and after changes.
- Do not force-push.
- Do not rewrite history.
- Summarize changed files at the end.
