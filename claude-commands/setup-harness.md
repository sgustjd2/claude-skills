# /setup-harness

Set up a project-specific AI coding agent harness for the current repository.

## Rules

- Analyze the current project before generating anything.
- Do not read, print, or copy secrets.
- Do not modify application source code by default.
- Only create or update harness-related files.
- Use commands confirmed from real project files. Mark unverified commands as `TODO: confirm`.

## Steps

1. Inspect the repository: structure, manifests, configs, CI, docs.
2. Detect the stack and the real install / run / test / lint commands.
3. Detect existing agent instruction files (`CLAUDE.md`, `.claude/`, `.cursor/`, `AGENTS.md`).
4. Identify project-specific agent risks.
5. Select a harness level (minimal, standard, or full).
6. Produce a harness plan and present it first.
7. Generate files only when explicitly asked to proceed.
8. End with a summary of detected type, confirmed commands, created files, and human-review items.

## Output

Finish with:

```md
## Harness Setup Summary

### Detected Project Type
-

### Confirmed Commands
-

### Created or Updated Files
-

### Human Review Required
-

### Next Recommended Improvements
-
```
