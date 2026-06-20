# /review-harness

Review the existing AI coding agent harness in the current repository for accuracy, safety, and maintainability.

## Rules

- Do not read or print secrets.
- Do not change files during review unless asked.
- Report findings; recommend the smallest fix.

## Review Targets

- `CLAUDE.md` — accuracy, length, operational value
- `.claude/rules/` — relevance, duplication, clarity
- `.claude/skills/` — correctness, scope, naming
- `.claude/settings.json` — sane configuration
- `.claude/hooks/` — safety, reversibility, secret access
- `docs/` — staleness, alignment with code

## Checks

- Stale or wrong commands
- Duplicated guidance across files
- Instructions that no longer match the project structure
- Missing safety rules
- `CLAUDE.md` bloat that should move to `docs/` or rules

## Output

```md
## Harness Review

### Accurate
-

### Stale Or Wrong
-

### Duplication
-

### Safety Gaps
-

### Recommended Fixes
-
```
