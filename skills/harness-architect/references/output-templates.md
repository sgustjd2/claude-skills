# Output Templates

Compact templates for harness files. Fill placeholders with values confirmed from the repository. Mark anything unverified as `TODO: confirm`.

## CLAUDE.md

```md
# {{project_name}} — Agent Instructions

## Stack
- {{stack}}

## Commands
- Install: {{install_command}}
- Run: {{run_command}}
- Test: {{test_command}}
- Lint: {{lint_command}}

## Rules
- {{key_rule}}

## Safety
- Do not touch secrets.
- Risky actions require human review.
```

## Rule File

```md
# Rule: {{rule_name}}

## When
{{trigger}}

## Do
- {{required_action}}

## Avoid
- {{forbidden_action}}
```

## Project Skill File

```md
---
name: {{skill_name}}
description: {{description}}
---

# {{skill_title}}

## Steps
1. {{step_one}}
2. {{step_two}}

## Verify
- {{verification}}
```

## Final Harness Summary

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
