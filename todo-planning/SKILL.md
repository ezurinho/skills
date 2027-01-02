---
name: todo-planning
description: "Manage a project's durable TODO backlog and focused plans. Use when asked to start or build a new project, adopt an existing roadmap or backlog, add or triage TODOs, recommend what to do next or propose new work, resume or finish a tracked task, or audit backlog consistency. Skip ordinary read-only questions and untracked work that has no durable planning request or necessary follow-up."
---

# TODO Planning

Keep one project backlog in root `TODO.md`.
Use `list` for compact inventory, including ownership and items outside the ready queue.
Label new work `agent`, `human`, or `shared` and record the required intervention for human or shared ownership.
Apply these labels to existing plans when resuming them and work through actual human sign-off before closure.
For new projects, put focused plans in `agent-planning/todos/` and look for milestones in `agent-planning/milestones/`.
Use the project's established planning location if one exists.
Markdown is authoritative. Use the installed [CLI](scripts/todo-planning) for structured operations and [the contract](references/records.md) for exact formats.

- **Starting a project or adopting plans.** Extract the user-approved outcomes from the initial brief and the project's own sources. Read [intake and adoption](references/intake.md) before importing an existing backlog. Start small and add outcomes as real commitments emerge.
- **Adding or triaging work.** Check for duplication, existing implementation, project decisions and missing information. Preserve all meaningful details when amending an existing TODO. Use [intake and adoption](references/intake.md) to write an observable outcome and a focused plan.
- **What should we do next?** Run `todo-planning --cwd <project> next`. Prefer relevant in-flight work, then dependency-ready work ranked by priority. Consider the user's current goal, active milestones and dependencies, and explain the top choice. Show the exact dependency, evidence, or human decision blocking important alternatives.
- **Recommend new TODOs.** Read the current backlog, roadmap, linked milestones, and relevant code or evidence. Suggest a short ranked list of distinct outcomes, each with a source, user benefit, priority, and an observable first acceptance criterion. Present proposals for discussion and record the ones the user asks to keep.
- **Starting or resuming a tracked task.** Identify the TODO by stable ID, read the plan, verify its dependencies and record the current progress, next step, and relevant branch, PR or test reference. Use Plan Execution when available, with the existing ID and acceptance criteria. Hand off the ID, acceptance criteria and existing authorization when Autonomy is available.
- **Verified task completion.** Check the criteria for each affected TODO. For automatic closure, record one short verification line or link per outcome and run `todo-planning --cwd <project> reconcile`. Reuse a link when the same evidence covers several TODOs. When the user explicitly marks an item Complete, checked criteria are sufficient. Leave unmet criteria open with the next step or precise blocker.
- **Consistency.** Run `todo-planning --cwd <project> check` after edits and when asked to audit. Read its findings and repair only with project evidence.

For consequential contract, product, security, provider, or release changes, optionally use `todo-planning decision-context T0001 | decision-planning search --context` before implementation.
Pass the impacted code paths or symbols when known and verify scope in matching records.

Read existing milestone records as context for priority and dependencies.
Give a milestone stable TODO IDs and links to the plans.
Keep milestone-level sequencing and acceptance with the milestone owner.
For optional turn-end automation, see [Codex Stop hook](references/records.md#codex-stop-hook).
