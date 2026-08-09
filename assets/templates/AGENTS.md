# AGENTS.md

## Scope

This file applies to `{{SCOPE_PATH}}`. Put narrower rules in a closer nested `AGENTS.md`.

## Repository orientation

- Purpose: {{PROJECT_PURPOSE}}
- Key paths: {{KEY_PATHS}}
- Current architecture: see `DESIGN.md`.
- Active work: see `PLANS.md` when it exists.

## Commands

- Install: `{{INSTALL_COMMAND}}`
- Format: `{{FORMAT_COMMAND}}`
- Lint or static analysis: `{{LINT_COMMAND}}`
- Test: `{{TEST_COMMAND}}`
- Build: `{{BUILD_COMMAND}}`

Remove commands that do not apply. Verify every retained command from repository evidence.

## Working agreements

- Read applicable guidance and current design before changing code.
- Keep durable architecture in `DESIGN.md` and unfinished execution state in `PLANS.md`.
- Preserve unrelated changes and stage only explicitly owned paths.
- Update tests and user documentation with behavior changes.

## Completion gates

- Run checks relevant to the changed paths after the final edit.
- Report exact commands and actual results; never claim an unexecuted check.
- Resolve conflict markers, secrets, and generated-file drift before completion.

## Safety

- Ask before destructive data migrations, publishing, deployment, push, force-push, or external side effects not already authorized.
- Do not use broad destructive Git or filesystem commands to repair a dirty worktree.
