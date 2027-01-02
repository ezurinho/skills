---
name: tech-implement
description: 'Use when committing to a full implementation cycle: isolated work, milestone execution, local test-first cycles, independent spec and quality review, verification. Trigger on: "implement this plan", "build this feature", "fix this bug", "root cause this", "implement with TDD", "subagent-driven development". Specs use /tech-blueprinting; structural overhauls use /tech-refactor.'
---

> ⛔ GATE DISCIPLINE: host user-choice mechanism gates = hard stops. Never skip or auto-pick answer. Tool unavailable → numbered-text fallback → stop, wait for reply. No flag bypasses a gate; override flags pass only as user's recorded gate answer.

# /tech-implement
Release version: 2.0.0

Deliver cohesive milestones with evidence, not a fresh dispatch per checkbox.

## Routing

| Intent | Route |
|---|---|
| Plan/spec or feature to execute | `workflows/execute-plan.md` |
| Bug or failed test to fix | `workflows/fix-bug.md` |
| Diagnosis only | `workflows/systematic-debugging.md`, no repair authority |
| Finish existing work | `workflows/finish-branch.md` |

Ambiguous intent → a structured choice prompt ⛔ BLOCKING: Execute a plan / Fix a bug / Finish in-progress branch. Fallback: numbered options in plain text; stop and wait.

## Operating contract

- [ ] Before action ⛔ BLOCKING: load `shared/technical-delivery-doctrine.md`, `references/runtime-adapter.md`, owning repository instructions and selected workflow.
- [ ] Controller binds milestone goal/non-goals, approved constraints, proof, dependencies, exact ownership and escalation. Legacy plans remain accepted; preserve user-approved constraints, not automatic authority for historical microsteps.
- [ ] Worker plans locally and retains context through cohesive test-first cycles. Authorized read-only diagnosis may precede test writing; changed behaviour requires observed discriminating RED before production behaviour changes, then GREEN; refactor-only uses characterization baseline and regressions. `references/adaptive-tdd-protocol.md` applies to every capability tier.
- [ ] Scope independent review to changed risks/contracts, affected consumers and final integration: spec first, quality second, controller verification last. Group cohesive milestones rather than repeat review per checkbox. Identical snapshot/scope reuse follows shared doctrine; final integrated result must be covered by both reviews. Missing independent reviewer blocks completion, not an invitation to relabel self-review.
- [ ] Close only after all acceptance outcomes have fresh evidence against final files. Use finish route for exact user choice and documentation close-out.

Parallel write eligibility comes from shared doctrine AND repository policy. Shared files or unstable dependencies → serialize. No automatic model pin, per-task commit, dependency install, stage, push, cleanup, or main-branch exception. Reuse existing capability before adding custom code; follow `shared/code-organization.md` without unrelated restructuring.

Frontend changes a model cannot visually verify (no browser, no rendered UI access) close with a numbered visual checklist for the user instead of a claimed visual pass. Live environment discovery determines what can actually be observed.

## Reference Loading Map

| Need | File |
|---|---|
| Shared milestone, authority, test and review doctrine | `shared/technical-delivery-doctrine.md` |
| Host capabilities, report compatibility, scoped legacy rules | `references/runtime-adapter.md` |
| Test-first and safe evidence recovery | `references/adaptive-tdd-protocol.md` |
| Final-state proof | `references/verification-protocol.md` |
| Isolation and baseline | `references/worktree-setup.md` |
| Worker status processing | `references/status-code-handling.md` |
| Worker / spec / quality dispatch | `agents/implementer.md`, `agents/spec-reviewer.md`, `agents/quality-reviewer.md` |
| Execution / fix / diagnosis / finishing | `workflows/execute-plan.md`, `workflows/fix-bug.md`, `workflows/systematic-debugging.md`, `workflows/finish-branch.md` |
| Existing test-level enum and recommendation schema | `shared/technical-delivery-test-level.md`, via runtime adapter |
| Cohesion and compatibility | `shared/code-organization.md` |

## Integration

tech-blueprinting (if installed) supplies briefs and README close-out; tech-refactor (if installed) owns structural overhauls. Apply this repository's own simplify/cleanup trigger after qualifying code changes, then reverify. Durable task records remain owned by this repo's own task-management tool if it has one; local progress tracking here grants no authority to mutate that system. Public names and worker status formats remain unchanged.

Canadian English; no em dashes. Native Windows commands receive native forward-slash paths; never assume `/workspace` exists.
