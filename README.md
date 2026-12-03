# Claude Skills

GO9ME's personal repository for reusable Claude Skills, Claude Code commands, prompts, and agent harness templates.

## Repository Map

| Path | Purpose |
| --- | --- |
| `skills/` | Reusable skill packages |
| `claude-commands/` | Claude Code command prompts |
| `prompts/` | Long reusable prompts |
| `templates/` | Templates for new skills, commands, and harness files |
| `scripts/` | Validation and packaging utilities |
| `docs/` | Maintenance guides |
| `examples/` | Example requests and outputs |

## Quick Start

### Use a Claude Code command

```bash
mkdir -p /path/to/project/.claude/commands
cp claude-commands/setup-harness.md /path/to/project/.claude/commands/setup-harness.md
```

Then run in Claude Code:

```text
/setup-harness
```

### Validate skills

```bash
python scripts/validate_skill_structure.py skills
```

### Package a skill

```bash
python scripts/package_skill.py skills/harness-architect
```

## Maintenance Rules

- Do not commit secrets.
- Do not commit generated zip files.
- Keep each skill small and focused.
- Put long reusable knowledge in `references/`.
- Put reusable output structures in `templates/`.
- Update docs when adding new categories.

<!-- claude-skills:skills-catalog:start -->

## Skills Catalog

| Skill | Description | Version | Default Agent | Supported Agents |
| --- | --- | --- | --- | --- |
| `harness-architect` | Design project-specific AI coding agent harnesses. | `0.1.0` | `claude-code` | `claude-code`, `codex`, `gemini`, `cursor` |
| `pdf-report` | Write a body-only HTML fragment and get a styled A4 PDF report with page previews. | `0.1.0` | `claude-code` | `claude-code` |

### Install Examples

```bash
claude-skills install harness-architect . --agent claude-code
claude-skills install harness-architect . --agent codex
claude-skills install harness-architect . --agent gemini
claude-skills install harness-architect . --agent cursor
claude-skills install pdf-report . --agent claude-code
```

<!-- claude-skills:skills-catalog:end -->
