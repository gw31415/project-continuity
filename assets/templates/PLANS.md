# {{ACTIVE_WORK_TITLE}}

This is a rolling execution plan. It contains only uncommitted or unfinished work plus current-state facts needed to resume it. Verified completed slices move to detailed Git commit bodies before their progress history is removed.

## Purpose / Big Picture

{{USER_VALUE_AND_HOW_TO_OBSERVE_IT}}

## Current State and Orientation

{{REPOSITORY_RELATIVE_PATHS_MODULES_TERMS_AND_BASELINE}}

## Progress

- [ ] ({{UTC_TIMESTAMP}}) {{UNFINISHED_OR_IN_FLIGHT_STEP}}

Keep only unchecked or in-flight items. Split partial work into completed and remaining portions before archival.

## Remaining Milestones

### {{MILESTONE_NAME}}

Describe the goal, exact paths or symbols to change, work sequence, resulting behavior, and independent proof in prose.

## Active Slice

{{TEMPORARY_UNCOMMITTED_IMPLEMENTATION_CONTEXT}}

## Surprises and Discoveries

- Observation: {{UNCOMMITTED_OR_STILL_RELEVANT_DISCOVERY}}
  Evidence: {{CONCISE_EVIDENCE}}

## Decision Context

- Decision: {{UNCOMMITTED_OR_STILL_CONSTRAINING_DECISION}}
  Rationale: {{RATIONALE}}

## Concrete Steps

Working directory: `{{WORKING_DIRECTORY}}`

1. Run `{{EXACT_COMMAND}}` and expect {{EXPECTED_OBSERVABLE_RESULT}}.

## Validation and Acceptance

- `{{VALIDATION_COMMAND}}` — expect {{EXPECTED_RESULT}}.
- Observe {{USER_VISIBLE_OR_END_TO_END_ACCEPTANCE}}.

## Idempotence and Recovery

{{SAFE_RETRY_ROLLBACK_AND_CLEANUP}}

## Outcomes for the Active Slice

{{TEMPORARY_OUTCOME_GAPS_AND_LESSONS_TO_ARCHIVE}}
