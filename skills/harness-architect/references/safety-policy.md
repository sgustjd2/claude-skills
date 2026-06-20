# Safety Policy

Apply this policy before reading files, creating hooks, or suggesting automation.

## Secret Handling

- Never read, print, summarize, or copy secret files.
- Treat as secret: `.env`, `.env.*`, credential files, token files, private keys, SSH keys, API keys, certificate files.
- If a command would expose a secret, stop and flag it for human review.
- Never write fake or placeholder secrets into committed files.

## Dangerous Commands

Require explicit confirmation before suggesting or running:

- `rm -rf`, recursive deletes, mass file moves
- `git push --force`, history rewrites, `git reset --hard`
- Database drops, destructive migrations, truncate operations
- Production deploys and infrastructure teardown
- Disabling tests, linters, or CI checks

## Hooks Policy

- Hooks must be documented before they are enabled.
- Prefer read-only or validation hooks over auto-mutating hooks.
- A hook must not access secrets.
- A hook that modifies files must be reversible and reviewable.

## Human Approval Required

Always defer to a human for:

- Anything touching production data or infrastructure
- Anything irreversible
- Anything that changes security posture
- Anything outside the requested scope
