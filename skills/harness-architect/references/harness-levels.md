# Harness Levels

## Minimal

Use for small repositories, experiments, and early prototypes.

Create:

- `CLAUDE.md`
- `.claude/settings.json`
- `docs/harness-guide.md`

## Standard

Use for active application repositories.

Create minimal files plus:

- `.claude/rules/`
- `.claude/skills/`
- `docs/project-overview.md`
- `docs/architecture.md`
- `docs/testing-guide.md`

## Full

Use for large, multi-team, monorepo, legacy, AI/RAG, backend, data, or high-risk repositories.

Create standard files plus:

- project-type-specific rules
- project-type-specific skills
- hook documentation
- ADR folder
- risk documentation
