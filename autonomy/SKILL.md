---
name: autonomy
description: Carry a requested outcome through authorized, verified completion. Use for “finish this”, “ship this”, “babysit CI”, “merge once ready”, multi-stage delivery, resuming uncertain work, or showing, changing, or forgetting saved project preferences and approvals. Use project rules for PR readiness, prerequisite and final merges, release preflight, conflicts, and recovery.
---

# Autonomy

For “show preferences,” run the installed [preferences command](scripts/autonomy-preferences) with `--cwd <checkout> --list --color never` and report the project, decisions, conditions, and sources.
Mention the interactive `autonomy-preferences` editor when the user wants to manage rules directly.

When the user asks in chat to save, change, or forget standing preferences, run the installed `scripts/autonomy-preferences apply --cwd <checkout>` with a single JSON batch on stdin.
Read the [apply contract and example](references/state.md#apply-standing-changes-from-chat) to build the batch, then run the command and report what its JSON result says changed.
Use it as the sole write path for standing preference requests in chat.
Save only explicitly requested standing rules. Use the approval workflow for a one-time request.

1. **Resolve the endpoint.** Identify the project, requested observable result, exclusions, and authority.
   Current instructions take precedence over saved preferences.
   Expand “ship” using the project's saved endpoint when it fits the request.
   If ambiguous, advance shared work and resolve the ambiguity before crossing an external boundary.
2. **Preflight.** Reuse the existing plan and acceptance criteria.
   Identify conflicts, dependencies, owners, and meaningful steps with no expected result.
   Apply the project conflict policy and record missing expected results.
   Continue independent work around genuine blockers.
3. **Execute through the endpoint.** Complete every dependency-ready, authorized step, including validation and recoverable fixes.
   Hand Git, milestones, backlog, and release execution to the project's existing tools or companion skills.
   For an existing multi-step implementation plan, hand the ready slice and its checks to Plan Execution when available.
   Pass the effective `work_delegation` and `independent_code_review` preferences.
   Resolve those preferences again at a dispatch or review checkpoint when scope changes.
   If eligible delegation resolves to `ask`, preview the assignment and wait for a decision.
   If it resolves to `stop`, pause the affected work at that point.
   Delegation and review preferences grant no Git or external action authority.
   Carry the original endpoint, target, evidence, and authority across handoffs.
   For inferred milestone intake, expose the effective `milestone_accept_todos` and `milestone_create` preferences.
   Apply execution guards separately and record the verified outcome against the relevant slice and criterion.
4. **Track external effects.** Read [state and approval commands](references/state.md) before recording a grant or dispatching a guarded action.
   Reserve the exact operation, recheck authority and live conditions at dispatch, execute once, and verify the result.
   For an ambiguous outcome, inspect remote state before any retry.
5. **Verify and finish.** Record the actual evidence against the expected result.
   For work linked to an existing managed TODO, use the installed `todo-planning` skill to record a short verification line or link and reconcile the backlog before finishing.
   If that skill is unavailable, use the project's existing completion workflow.
   If a required result cannot be verified, report the exact missing evidence, decision, access, or approval after independent work is done.
   When useful, offer one undecided next action after reaching the endpoint.
   Distinguish approval for this instance from a standing project preference.

Read [delivery and recovery](references/delivery.md) for PR readiness, multi-PR work, implicit release effects, procedure discovery, and restart recovery.
Use the installed skill's `scripts/autonomy_state.py` for approvals, attempts, and other workflow state.
Keep state in the user-owned skill installation outside the target checkout.
