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
| `sources/` | Lists of posts already reviewed for a skill |
| `.claude-plugin/` | Plugin marketplace definition |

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

### Install `consistent-ui` as a plugin

Keeps every page of a web UI on one set of tokens and components, then checks the result for emoji icons, broken buttons and fonts, and drifting sizes. Run in Claude Code on any computer:

```text
/plugin marketplace add sgustjd2/claude-skills
/plugin install consistent-ui@sgustjd2-skills
```

Get a newer version with `/plugin marketplace update sgustjd2-skills`, then `/plugin update consistent-ui@sgustjd2-skills`. The rules come from public design channels listed in [sources.md](skills/consistent-ui/references/sources.md); `scripts/design_sources.py` finds their new posts.

### Set up `site-lookup` on another computer

Mac, Linux, or Windows with WSL. Needs `git`, Python 3, [uv](https://docs.astral.sh/uv/), Node.js 20.19+, Google Chrome, and a signed-in Claude Code. Linux and WSL also need `bubblewrap` and `socat`.

```bash
git clone https://github.com/sgustjd2/claude-skills.git
python3 claude-skills/skills/site-lookup/scripts/install.py
```

On Windows, run both commands and Claude Code inside WSL: the sandbox does not work on native Windows. To update, run `git pull` and then `install.py` again. See the [security review](skills/site-lookup/references/security-review.md).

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
| `consistent-ui` | Lock design tokens and shared components first, then build and verify UI so every page looks like one product. | `0.1.0` | `claude-code` | `claude-code` |
| `harness-architect` | Design project-specific AI coding agent harnesses. | `0.1.0` | `claude-code` | `claude-code`, `codex`, `gemini`, `cursor` |
| `pdf-report` | Write a body-only HTML fragment and get a styled A4 PDF report with page previews. | `0.1.0` | `claude-code` | `claude-code` |
| `site-lookup` | Look up public data on websites without an API, using a pinned and sandboxed reverse-api-engineer. | `0.1.0` | `claude-code` | `claude-code` |

### Install Examples

```bash
claude-skills install consistent-ui . --agent claude-code
claude-skills install harness-architect . --agent claude-code
claude-skills install harness-architect . --agent codex
claude-skills install harness-architect . --agent gemini
claude-skills install harness-architect . --agent cursor
claude-skills install pdf-report . --agent claude-code
claude-skills install site-lookup . --agent claude-code
```

<!-- claude-skills:skills-catalog:end -->
