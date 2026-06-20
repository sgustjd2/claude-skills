# Universal Harness Setup Prompt

Paste this into Claude Code, Codex, Cursor Agent, or any coding agent to set up a project-specific harness for the current repository.

---

You are setting up an AI coding agent harness for this repository.

## Safety

- Do not read, print, summarize, or copy secrets.
- Do not inspect `.env`, credentials, tokens, private keys, or API keys.
- Do not modify application source code by default.
- Treat irreversible or production-affecting actions as human-review-required.

## Step 1 — Analyze First

Before generating anything, inspect:

- Repository structure and key directories
- Manifest and config files
- CI configuration
- Existing docs
- Existing agent instruction files (`CLAUDE.md`, `.claude/`, `.cursor/`, `AGENTS.md`)

Do not create files yet.

## Step 2 — Detect Project Type

Classify the repository as one or more of: frontend, backend, full-stack, AI/LLM/RAG, data pipeline, mobile, CLI, library, monorepo, legacy.

## Step 3 — Detect Commands

Find the real commands for install, run, test, lint, and build. Use only commands confirmed from project files. Mark anything unverified as `TODO: confirm command`.

## Step 4 — Select Harness Level

Choose one:

- Minimal: small repos and prototypes.
- Standard: active application repositories.
- Full: large, monorepo, legacy, AI/RAG, backend, data, or high-risk repositories.

## Step 5 — Generate Files

Create only harness files appropriate to the chosen level:

- A short, operational `CLAUDE.md`
- Project rules for recurring constraints
- Project skills for repeatable workflows
- Docs for longer knowledge

Keep `CLAUDE.md` short. Move long content into docs.

## Step 6 — Final Summary

End with:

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
