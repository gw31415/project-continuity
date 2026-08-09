# Project Continuity

Project Continuity is a Codex plugin for keeping project context useful from the first design conversation through verified Git history.

It separates four kinds of information that commonly get mixed together:

| File or surface | Purpose |
| --- | --- |
| `AGENTS.md` | Small, durable repository instructions |
| `DESIGN.md` | Current architecture and durable decisions |
| `PLANS.md` | Self-contained unfinished execution state |
| Git commit body | Immutable completed-slice rationale and evidence |

## Skills

- `$project-start`: initialize missing `AGENTS.md`, `DESIGN.md`, and `PLANS.md` without overwriting existing work.
- `$maintain-agents`: record stable commands, conventions, review gates, and safety boundaries.
- `$maintain-design`: maintain current architecture, interfaces, invariants, and tradeoffs.
- `$rolling-plan`: create, execute, resume, or compact a plan containing only active context.
- `$archive-commit`: draft or create a detailed Conventional Commit and safely archive verified completed-plan content.

Start a new project with:

> Use $project-start to initialize this repository with concise AGENTS.md, DESIGN.md, and a rolling PLANS.md for the first milestone.

Then use focused skills as the project evolves. Actual commits are never inferred from a draft request; ask `$archive-commit` explicitly to commit when you want Git state changed.

## Context lifecycle

```text
durable rules ───────> AGENTS.md
current architecture > DESIGN.md
unfinished work ─────> PLANS.md
verified completed ──> detailed Git commit body
```

When a slice is verified, completed progress, decisions, deviations, and test evidence move to the same commit that contains the implementation. The active plan retains only unfinished work and minimum current-state facts needed to resume it.

## Package layout

The repository root is the plugin package. `.codex-plugin/plugin.json` points to `./skills/`. Distributors can publish the package or place it under `plugins/project-continuity` in a local or team marketplace.

The plugin has no MCP server, hook, network dependency, or third-party Python package.

## Development

Run from the repository root:

```bash
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -v
```

When Codex system skills are available, also run the plugin and skill validators described in `AGENTS.md`.
