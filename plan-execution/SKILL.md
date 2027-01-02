---
name: plan-execution
description: Execute an existing plan or work slice, inline or through independent implementers. Use to schedule dependency-ready slices, delegate implementation when suitable, coordinate bounded worktrees, or verify worker results before integration.
---

# Plan Execution

Start with the existing TODO, milestone status, or a direct user-approved outcome and checks.
Read applicable decisions before assigning a slice that could change a durable contract.
Resolve the requested endpoint and available authority through Autonomy when present.

1. Read [coordination and handoff](references/handoff.md) when choosing or dispatching a wave.
   Use Milestone Planning's `ready_slices`, blockers, ownership, and `touches` if available.
   Read the owning TODO plans for acceptance criteria and expected evidence.
   Keep small or tightly coupled work inline.
2. For eligible assignments, resolve Autonomy's `work_delegation` preference and preview `scripts/plan-execution schedule`.
   Check current instructions, permissions, and host capability immediately before dispatch.
   Give workers only their brief and separate authorized workspaces.
   Reuse Git Workflow for worktree setup or delivery.
3. Check each worker revision against its immutable base and ownership boundary with `check-result`.
   Verify actual outcomes and run integration checks.
   Route reproducible failures to the debugging handoff in Independent Review when installed.
4. At a completed integration checkpoint, resolve the independent review trigger.
   Hand Independent Review the exact base and candidate, scope, criteria, verification evidence, and whether implementation was delegated.
   Resolve blocking findings against the original scope and recheck the resulting revision.
5. Report verified evidence back to the workflow that owns the TODO or milestone.
   Let Autonomy handle delivery permissions and Git Workflow handle the mechanics.

Run inline when the host lacks delegation support.
Preserve any requested independent review requirement and report when an independent reviewer could not run.
