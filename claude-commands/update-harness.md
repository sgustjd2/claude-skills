# /update-harness

Update the existing AI coding agent harness based on what changed since it was created.

## Rules

- Do not read or print secrets.
- Update the smallest appropriate file.
- Do not bloat `CLAUDE.md`. Move detail into rules, skills, or docs.
- Preserve existing user content.

## Update Triggers

- Repeated agent mistakes that a rule could prevent
- Changed project structure or moved directories
- New tools, frameworks, or dependencies
- New validation or test commands
- New risks or security constraints

## Steps

1. Identify what changed and why the update is needed.
2. Choose the smallest file that should hold the change.
3. Apply the update and keep it concise.
4. Confirm commands against the real project.
5. Summarize what changed and why.

## Output

```md
## Harness Update

### Reason
-

### Files Changed
-

### What Changed
-

### Verification
-
```
