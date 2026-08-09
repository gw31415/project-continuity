# Project Continuity Design

## Purpose

Project Continuity gives a new repository a low-friction way to separate durable working rules, current architecture, active execution state, and completed implementation history. A user can start with one skill and later invoke a focused skill without loading every workflow.

## Goals

- Make `AGENTS.md`, `DESIGN.md`, and `PLANS.md` easy to create and keep useful.
- Keep completed-plan context out of the active plan without losing rationale or verification.
- Make Git mutations explicit, scoped, recoverable, and independently verifiable.
- Package the workflows as one installable Codex plugin with no runtime dependencies.

## Non-goals

- Enforce repository policy through hooks or modify external systems.
- Replace code, tests, schemas, ADRs, or user documentation as authoritative specifications.
- Automatically push, deploy, amend published commits, or manage issue trackers.

## Document ownership

| Surface | Owns | Must not become |
| --- | --- | --- |
| `AGENTS.md` | Durable contributor and agent instructions | Design document or progress log |
| `DESIGN.md` | Current architecture, invariants, interfaces, and tradeoffs | Changelog or task checklist |
| `PLANS.md` | Self-contained unfinished execution state | Archive of completed work |
| Commit body | Immutable completed-slice rationale and evidence | Current specification |
| Code/tests/docs | Executable behavior and public contracts | Hidden planning history |

## System overview

`project-start` is the onboarding entry point. `maintain-agents`, `maintain-design`, and `rolling-plan` own focused maintenance. `archive-commit` is the only workflow that combines verified completed work with plan compaction and an actual commit.

Skills share templates from `assets/templates/` but do not invoke external services or depend on an MCP server. The Python validator checks package structure and generated project documents using only the standard library.

## Lifecycle

1. Bootstrap missing documents without overwriting existing context.
2. Route durable rules, design facts, and unfinished execution state to their owners.
3. Implement and verify one coherent plan slice.
4. Build a detailed archival commit from the diff, plan, decisions, and final evidence.
5. Prune only archived completed context while preserving a self-contained remaining plan.
6. Read the Git object back and restore the plan if commit creation fails.

## Safety invariants

- Actual commits require explicit user intent; draft-only requests have no repository mutation.
- Unrelated changes are never staged, restored, deleted, or committed.
- A missing acceptance condition blocks archival and pruning.
- Planning policy and task-local active plans are identified separately.
- Secrets, personal data, fabricated references, and unexecuted test claims never enter permanent history.
- Tracked plan pruning and implementation share one commit; untracked task plans survive until commit readback succeeds.

## Validation strategy

Static validation checks the plugin manifest, skill frontmatter, UI prompts, required templates, scaffold markers, conflict markers, and common secret patterns. Unit tests cover successful validation and representative failures. Fresh-agent forward tests exercise bootstrap, document maintenance, rolling-plan compaction, and draft-only archive behavior.

## Risks and open questions

- Plugin installation workflows vary by environment; this repository keeps packaging standard and leaves marketplace placement to the distributor.
- Project templates require adaptation; unresolved double-brace template markers in generated project documents are validation failures.
- Long commit bodies can become repetitive; skills require semantic evidence and reject raw diff narration.
