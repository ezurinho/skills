---
name: eltoto-startup
description: Route a new or resumed project session to the smallest set of installed Eltoto and Penpals skills. Use when starting a session with this router enabled, resuming unclear work, or asking which workflow handles a request.
---

# Eltoto Startup

Read the current request and applicable project guidance.
A worker with a bounded assignment follows its handoff and skips general session routing.
Handle ordinary questions directly.
Use the primary workflow and open a companion skill only when its handoff condition applies.
If a skill is unavailable, use the project's established workflow and preserve any required review or authorization gate.

| Request | First workflow | Handoff |
| --- | --- | --- |
| Pick up the current milestone | Milestone Planning | Use current, then pass a ready slice and its checks to Plan Execution if asked to do the work. |
| Pick up a TODO | TODO Planning | Pass its acceptance criteria to Plan Execution when implementation is requested. |
| Implement an accepted plan | Plan Execution | Check ownership and use Autonomy's delegation preference before delegating. |
| A check failed or something is broken | Independent Review debugging | Take the repro and exact revision. Return diagnosis and verification to the originating workflow. |
| Review this change | Independent Review | Ask a separate fresh reviewer to inspect the exact candidate, and announce when review starts and ends. |
| Ship, merge, push, or release | Autonomy | Resolve the authorized endpoint, then use Git Workflow and any required independent or docs review. |
| Find or record a durable choice | Decision Planning | Route implementation work to its existing plan. |
| Update or audit docs | Docs Workflow | Use the project's existing docs conventions and validation. |

The eltoto-startup route command provides a machine-readable handoff for an intent already understood in context.
An optional SessionStart hook loads this short guide.
A startup event supplies context and grants no permission to take action.
