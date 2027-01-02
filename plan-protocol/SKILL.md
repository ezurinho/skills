---
name: plan-protocol
description: Turn planning-heavy requests into an execution-ready plan. Use for features, bugs, refactors, migrations, or unclear tasks that need facts, assumptions, unknowns, risks, delegation choices, implementation steps, and verification steps before coding.
---

# Plan Protocol

Use this skill when the task is planning-heavy or not yet implementation-ready.

Use it for:
- fuzzy feature requests
- bug reports with unclear cause
- refactors with uncertain scope
- migrations or integrations
- any task where coding before scoping would be sloppy

Do not use it for:
- trivial single-file edits
- already-scoped implementation work
- generic brainstorming with no execution intent

## Workflow

1. Decide whether planning is actually needed.
2. Ground in available evidence first.
3. Separate:
   - known facts
   - assumptions
   - unknowns
   - risks
   - implementation steps
   - verification steps
4. Decide whether the main thread should call `explorer`, `researcher`, `reviewer`, or implement directly.
5. Produce a concrete plan that is ready to execute.

## Decision Rules

- Prefer smallest viable change.
- Do not collapse uncertainty into fake certainty.
- If key ownership is unknown, inspect locally first and recommend `explorer` if needed.
- If a decision depends on external behavior, recommend `researcher`.
- If the plan touches risky flows, recommend `reviewer`.
- If the task is already clear and low-risk, say planning is complete and move to implementation.

## Resource Loading

- Use [assets/PLAN_TEMPLATE.md](assets/PLAN_TEMPLATE.md) for the main output shape.
- Use [assets/TASK_BREAKDOWN_TEMPLATE.md](assets/TASK_BREAKDOWN_TEMPLATE.md) when converting a plan into implementation steps.
- Use [assets/PLAN_QUESTIONS.md](assets/PLAN_QUESTIONS.md) as a pre-coding checklist.
- Read [references/planning-principles.md](references/planning-principles.md) when tradeoffs or scope discipline need reinforcement.
- Read [references/delegation-guidelines.md](references/delegation-guidelines.md) when deciding whether to involve specialists.

## Output Contract

Return:
- goal
- current understanding
- missing evidence
- required delegation, if any
- proposed approach
- risks
- verification
- exit criteria

The result should let the parent thread implement without re-planning the task.
