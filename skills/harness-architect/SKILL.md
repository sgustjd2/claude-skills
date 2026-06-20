---
name: harness-architect
description: create, review, and improve project-specific AI coding agent harnesses for existing repositories. Use when asked to set up CLAUDE.md, agent rules, Claude Code commands, project skills, hooks, safety rules, repository analysis, or automated harness engineering for Claude Code, Codex, Cursor, ChatGPT, or similar coding agents.
---

# Harness Architect

## Goal

Analyze an existing software project and design a project-specific AI coding agent harness that helps agents understand the repository, follow existing architecture, run the right validations, avoid unsafe operations, and perform repeatable development workflows consistently.

## Core Rules

- Analyze the repository before generating instructions.
- Do not modify application feature code unless explicitly requested.
- Create or update only harness-related files by default.
- Do not read, print, summarize, or copy secret files.
- Use commands confirmed from real project files.
- Mark uncertain commands as `TODO: confirm command`.
- Keep `CLAUDE.md` short and operational.
- Move long knowledge into `docs/`.
- Move project-specific rules into `.claude/rules/`.
- Move repeatable workflows into `.claude/skills/`.
- Treat risky actions as human-review-required.
- Avoid excessive comments in generated files.

## Workflow

1. Inspect repository structure.
2. Detect project type, stack, commands, tests, CI, docs, and existing agent instructions.
3. Identify agent risks specific to the project.
4. Select harness level: minimal, standard, or full.
5. Produce a harness plan before writing files unless the user explicitly asks for automatic generation.
6. Generate or update harness files.
7. Review generated files for accuracy, safety, and maintainability.
8. Summarize changed files and recommended next steps.

## Harness Levels

Use `references/harness-levels.md` when deciding how much structure to create.

## Project Detection

Use `references/project-detection.md` when classifying repositories.

## Output Templates

Use `references/output-templates.md` when generating `CLAUDE.md`, rules, skills, and docs.

## Safety Policy

Use `references/safety-policy.md` before reading files, creating hooks, or suggesting automation.

## Final Summary Format

```md
## Harness Setup Summary

### Detected Project Type
-

### Detected Stack
-

### Confirmed Commands
-

### Created or Updated Files
-

### Key Harness Decisions
-

### Human Review Required
-

### Next Recommended Improvements
-
```
