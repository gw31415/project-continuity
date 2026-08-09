# AGENTS.md

## Scope

These instructions apply to the entire Project Continuity plugin repository.

## Repository map

- `.codex-plugin/plugin.json`: plugin manifest.
- `skills/*/SKILL.md`: five reusable workflows.
- `assets/templates/`: output templates shared by the skills.
- `scripts/validate_repository.py`: dependency-free structural validator.
- `tests/`: validator regression tests.
- `DESIGN.md`: current plugin architecture and ownership model.

## Commands

- Validate repository: `python3 scripts/validate_repository.py`.
- Test: `python3 -m unittest discover -s tests -v`.

When the Codex system validators are available, resolve their installed paths and run the plugin validator at the repository root plus the skill validator for each directory under `skills/`. Do not copy those validators into this repository.

## Working agreements

- Keep skill frontmatter limited to `name` and `description`.
- Keep each skill focused on one document or lifecycle boundary.
- Update shared templates and validator expectations together.
- Do not copy installed personal skills into this repository.
- Preserve the boundary between durable policy, current design, active work, and immutable Git history.

## Completion gates

- Run repository validation, plugin validation, all skill validations, and unit tests after the final edit.
- Forward-test changed workflows with a fresh agent and realistic prompts.
- Do not leave scaffold placeholders, temporary plans, or generated test artifacts in the commit.
