---
name: tech-refactor
description: 'Use when a codebase has structural problems requiring systematic analysis before any changes — competing implementations, god modules, unclear boundaries, or deep technical debt. Trigger on: "refactor this service", "overhaul this legacy system", "too much technical debt", "architectural migration". Not for tactical fixes or small cleanup (use a lighter cleanup skill if one is installed, or handle inline).'
---

> ⛔ GATE DISCIPLINE: host user-choice mechanism gates = hard stops. Never skip or auto-pick answer. Tool unavailable → numbered-text fallback → stop, wait for reply. No flag bypasses a gate; override flags pass only as user's recorded gate answer.

# /tech-refactor
Release version: 1.4.0

Architectural overhaul of existing systems. 5-phase analysis → subagent execution with TDD and two-stage review.

> **Core principle:** Deletion is the proof of centralization. Adding a new abstraction is not centralization. The old access path must be removed before centralization is complete.

> **Frontend changes = user-verified.** A model cannot see a rendered UI. Any dashboard/view change closes with a numbered visual checklist for the user, not a claimed visual pass.

**Not for:** surgical cleanup, single-function improvements, extract/rename/DRY — use `/simplify`.

---

## Pipeline

```
Phase 1 — Understand   →  confidence-rated behavioural inventory
Phase 2 — Audit        →  risk findings + additive-bias detection
Phase 3 — Clarify      →  targeted questions (conditional — skip if nothing unclear)
Phase 4 — Design       →  target architecture + migration strategy + legacy path retirement plan
Phase 5 — Roadmap      →  execution-ready task list
                          ⛔ user approval gate
Execute                →  independent implementer dispatch per task, sequential (see Execution)
```

---

## Workflow

- [ ] **Phase 1 — Understand** ⛔ BLOCKING
  - [ ] 1.1 Read target codebase: entry points, module structure, key files
  - [ ] 1.2 Produce confidence-rated inventory (high/medium/low):
    - User-facing features, inputs, outputs, side effects
    - External integrations, API shapes, wire formats, config keys, implicit contracts
    - Data models, schemas, business rules, domain rules
    - Duplicate implementations or competing sources of truth
    - Current tests and what behaviour they protect
  - [ ] 1.3 Present inventory to user; verdict via a structured choice prompt ⛔ BLOCKING (options: Proceed (Recommended) / Clarify; fallback: numbered text options). Inventory >40 lines → inventory message ends the turn; raise the gate next turn with ≤5-line digest.

- [ ] **Phase 2 — Audit** ⛔ BLOCKING
  Load `references/architectural-risk-audit.md`. Separate confirmed findings from plausible risks.
  - [ ] 2.1 Additive refactor bias indicators (primary failure mode — see reference)
  - [ ] 2.2 Competing sources of truth: same rule, constant, or schema in multiple places
  - [ ] 2.3 Partial refactor residue: old and new patterns coexisting, no migration plan or deadline
  - [ ] 2.4 Runnable-but-wrong behaviour: passes tests, wrong semantics
  - [ ] 2.5 Context drift: schemas, docs, generated files, configs out of sync with source
  - [ ] 2.6 Test coupling: tests patching private symbols or asserting implementation
  - [ ] 2.7 Unsafe operations in scope: shell exec, DB migration, file deletion, secret access — flag explicitly
  - [ ] 2.8 Unused package dependencies: scan manifests vs. runtime imports, type-only imports, build scripts, test setup, CLI scripts, framework config — see reference §Dependency bloat
  - [ ] 2.9 Orphaned test infrastructure: unused helpers, mocks, fixtures, Storybook files with no active test consumers — see reference §Orphaned test infrastructure
  - [ ] 2.10 Structure/organization: flat dumps, god modules, mislayered concerns, single-file-folder over-fragmentation — load `shared/code-organization.md`. Respect organize-on-demand threshold; flag, do not auto-split.
  - [ ] 2.11 Present findings to user; verdict via a structured choice prompt ⛔ BLOCKING (options: Continue (Recommended) / Discuss; fallback: numbered text options). Findings >40 lines → findings message ends the turn; raise the gate next turn with ≤5-line digest.

- [ ] **Phase 3 — Clarify** *(conditional: skip entirely if Phases 1-2 left no open unknowns)*
  - [ ] 3.1 Ask only: low-confidence behaviour, ambiguous business rules, non-code constraints (SLAs, deployment environment, rollback tolerance, team constraints, compliance) ⛔ BLOCKING (open questions; never fabricate options)
  - Nothing answerable from repo

- [ ] **Phase 4 — Design** ⛔ BLOCKING
  Re-state Phase 1-2 findings before proposing — context degradation guard.
  - [ ] **4a — Target architecture** ⚠️ REQUIRED
    - Propose module boundaries and canonical ownership of rules, schemas, config, integrations, workflows; apply the concern taxonomy in `shared/code-organization.md`
    - Prefer proven, boring technology choices; avoid trend-driven recommendations; prefer Node stdlib, platform feature, or installed dep before hand-rolling
    - Proposed pattern/abstraction → load `references/design-patterns.md` + `references/code-smells.md`; name why simpler form (function, guard, lookup) won't do
    - Present to user; verdict via a structured choice prompt ⛔ BLOCKING before proceeding to 4b (options: Approve (Recommended) / Revise; fallback: numbered text options). Proposal >40 lines → proposal message ends the turn; raise the gate next turn with ≤5-line digest.
  - [ ] **4b — Migration strategy**
    Load `references/cross-boundary-refactoring.md`.
    - Identify system seams; design incremental migration toward target architecture
    - Preserve public behaviour, wire formats, CLI/API contracts, config semantics throughout
    - Define rollback strategy per migration step
    - No full rewrite unless explicitly justified with risk analysis
    - Structural moves (file/folder relocation) → relocation playbook in `shared/code-organization.md`: freeze public surface, move-and-test-gated per group, zero external-caller edits
  - [ ] **4c — Legacy path retirement plan** ⛔ BLOCKING
    Load `references/legacy-path-retirement.md`. Required before Phase 5.
    - Classify every symbol in affected modules: public entrypoint / internal canonical / transitional / dead
    - Map all dependents separately — production source and tests: imports, patch targets, generated refs, config refs, docs
    - Enumerate deletion list: private aliases, re-exports, compatibility wrappers, dead constants
    - Plan test migration: move test imports and patch targets to canonical owners *before* deleting old paths
    - Plan guard tests — block: private imports from retired facades, patching deprecated paths, new local definitions of canonical constants
    - Gate check ⛔: "What old path does this retire? What import or patch target becomes impossible?" No answer → plan incomplete; stop.

- [ ] **Phase 5 — Roadmap** ⚠️ REQUIRED
  Requires the sibling `tech-implement` skill installed alongside (this skill's execution phase depends on its TDD protocol and reviewer templates). Load `../tech-implement/references/tdd-protocol.md` for integration, contract, and smoke E2E test patterns before specifying tests in tasks.
  Produce execution-ready task list. Each task specifies:
  - Characterisation tests (mandatory, before any migration task): write tests locking current observable behaviour for all functions and API surfaces in scope. Run targets with representative inputs; record actual outputs; assert those outputs. Must pass against current code and remain passing through harmless structural changes; tests protect observable behaviour, not implementation shape.
  - Files and subsystems in scope
  - Changed behaviour: observe discriminating RED before production changes, then GREEN/regressions. Refactor-only: observed passing characterization before restructuring, preserved after. Import/harness failure alone is not behavioural RED.
  - Validation gate: what must pass before next task
  - Rollback anchor
  - Type safety requirements at new boundaries: strict typing for configs, API payloads, schemas, events
  - Hard stops: shell exec, DB migration w/o backup, file deletion, permission escalation, secret access → require explicit user confirmation before executing

  Tasks sized for a single independent-implementer dispatch (subagent operator if the host supports one, else one pass through `tech-implement/workflows/execute-plan.md`). Dependencies between tasks declared explicitly.

- [ ] **Approval gate:** present roadmap; approval via a structured choice prompt ⛔ BLOCKING (options: Approve (Recommended) / Revise; fallback: numbered text options). Roadmap >40 lines (typical) → roadmap message ends the turn; raise the gate next turn with ≤5-line digest.

---

## Execution

After user approves the Phase 5 roadmap, load `shared/technical-delivery-doctrine.md` and `shared/technical-delivery-runtime-adapter.md`. Approval binds outcomes and explicitly approved constraints, not blanket write or Git authority. Complete the pre-dispatch checks below before each dispatch:

If the host supports dispatching an independent implementer subagent per task with a structured JSON contract, use the envelope in steps 1-2 below. Otherwise, run `tech-implement/workflows/execute-plan.md` directly and sequentially, treating each roadmap task as one milestone, applying the same fields (mode, language, test command, assertions, file scope, constraints) as milestone contract inputs instead of a dispatch payload.

1. Prepare sequential independent-implementer dispatches, never parallel (conflicts + confusion); dispatch only after steps 2-3 and operation-specific authority checks pass.

**Dispatch disclosure gate ⛔ BLOCKING:** Before sending any task spec, code excerpt, diff, controller evidence, or file hash/context to a dispatch backend, identify the exact payload and destination. If the payload may include confidential code, credentials, personal data, or private repository content, or if the destination is external or unknown, explain what will be sent and to whom, then ask through the host's structured choice mechanism: **Authorize this disclosure to <named destination> / Keep execution local or pause**. Use numbered-text fallback and wait. Authorization covers only the named payload and destination; changes require a new gate. If the destination or data exposure cannot be determined, do not dispatch; continue locally where the approved workflow permits or pause.
2. Full task spec inline per dispatch; the implementer never reads the roadmap file. Root `mode = execute`, detected `language`, actual scoped `test_command`, non-empty root `assertions` with unique `id`, `claim`, and exact `type` (`functional|structural|behaviour|characterisation`); nested `spec.description`, non-empty `spec.files_to_create` and/or `spec.files_to_modify`, explicit `spec.must_not_touch` and `spec.constraints`. Include authorized test/support paths in target sets. Never send `spec.assertions`; resume requires the existing `session_id` and verified source/authority identity. Supply the separate controller-evidence attachment and retained locator per the runtime adapter; verify explicit code and checkpoint authority before dispatch.
3. **Pre-dispatch — propagation surface check:** enumerate all files this task must change (tests, schemas, migrations, docs, generated clients, config keys, secondary call sites); confirm via a structured choice prompt ⛔ BLOCKING before dispatching (options: Confirm (Recommended) / Adjust scope; fallback: numbered text options). Enumeration >40 lines → enumeration message ends the turn; raise the gate next turn with ≤5-line digest.
4. Await operator result; handle per `status`:
   - `success` → proceed to independent review, not acceptance or automatic commit
   - `partial` → surface `open_issues` to user; decide via a structured choice prompt ⛔ BLOCKING (options: Re-dispatch with context (Recommended) / Split task / Accept with documented exception; fallback: numbered text options)
   - `blocked` → surface `open_issues` to user ⛔ BLOCKING (open ask; user supplies missing context); then provide context, re-dispatch, or escalate
5. **Caller-owned independent review** ⛔ BLOCKING before affected acceptance: dispatch an independent specification reviewer using `../tech-implement/agents/spec-reviewer.md`, then an independent quality reviewer using `../tech-implement/agents/quality-reviewer.md`. Supply approved requirements, scoped diff, exact file hashes and actual test evidence, not operator self-review as certification. Fix findings within authority; re-review affected contracts/risks and consumers on corrected bytes. Missing reviewer blocks completion. Cohesive grouped review is allowed only when it covers the complete integrated result; identical-snapshot reuse must cover that full scope.
6. **Post-dispatch surface audit and caller verification** ⛔ BLOCKING: check retired access paths and dependent production/tests/docs/generated surfaces; remaining old paths need an approved removal condition or remain incomplete. Independently run required scoped tests, quality commands and boundary proof; bind results to exact final hashes. Any later change invalidates affected evidence. Document exceptions without converting `partial` or `blocked` into `success`; explicit exception acceptance cannot replace binding tests or independent review.
7. **Scoped Git disposition:** inspect working tree and index read-only. Stage or commit only with explicit operation-specific authority for exact paths and intended content, after required verification; never `git add -A`, blanket staging, or an automatic WIP commit. Exclude unrelated pre-existing changes and inspect the staged diff before committing. Without Git authority, retain exact changed paths and hashes as the rollback/review anchor; an empty commit list is valid. Git history is not completion proof.
8. Mark task complete only after steps 5-6 pass; continue to next task. Before overall completion, verify the complete integrated result and affected consumers on the final snapshot, with independent spec-then-quality coverage of final integration.
9. All tasks verified → documentation close-out (default): resolve this repo's docs registry/convention if one exists, else a sensible default path (e.g. `docs/<name>-readme.md`); exists → update via the tech-blueprinting README workflow if that skill is installed alongside, otherwise update the file directly, within authorized scope, no optional offer; missing on substantive component → propose creation. Recheck affected evidence if documentation changes a contract. Default close-out does not bypass README-owner approval or publication authority.

**Worktree isolation:** git worktree branch required before first dispatch, except when the repository's own convention explicitly permits in-place changes — confirm that mode via a structured choice prompt ⛔ BLOCKING (options: Accept in-place mode (Recommended) / Abort; fallback: numbered text options).

**Context degradation guard:** re-state Phase 2 audit summary and Phase 4 design decisions before first dispatch; repeat every fifth task.

---

## Language Choice During Refactor

Language is a domain-fit decision, not a migration plan. Refactor in-language by default. Switch language only when the target domain clearly belongs to another runtime per this repository's own language-choice convention (an AGENTS.md/CLAUDE.md/CONTRIBUTING.md, e.g. a Python helper doing pure string/FS work that fits TypeScript naturally, or a TypeScript module reaching into doc-format territory better served by Python). Surface the question during analysis. Never auto-port.

## Load Policy

| Need | Reference |
| --- | --- |
| Architectural risk inventory, additive-bias detection | `references/architectural-risk-audit.md` |
| Cross-module/service boundary pattern name index; when NOT to apply | `references/cross-boundary-refactoring.md` |
| Legacy path retirement, symbol classification, guard test templates | `references/legacy-path-retirement.md` |
| Structure audit dimension + behavior-preserving relocation playbook | `shared/code-organization.md` |
| Pattern name index; when NOT to apply | `references/design-patterns.md` |
| Code-smell name index; when NOT to apply | `references/code-smells.md` |
| Parse-don't-validate name index; when not to apply | `references/parse-dont-validate.md` |
