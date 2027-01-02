---
name: gen-task-decomposer
description: Trigger this Skill whenever a user gives a vague feature request, user story, product requirement, backlog item, or “build X” instruction and needs it converted into atomic, executable subtasks before implementation. Use it for phrases such as “break this down,” “decompose,” “split into tasks,” “what are the steps,” “turn this into tickets,” “make an agent plan,” or “help me start on X” when X is multi-step. This Skill extracts the real goal, separates requirements from assumptions, maps work across data, logic, API, UI, validation, testing, config, and deployment layers, then returns an ordered task list with dependencies, acceptance criteria, risks, and complexity. It actively prevents oversized tickets by splitting any task that contains multiple responsibilities or hidden dependencies. Not used for writing production code directly, debugging existing failures, designing open-ended architecture without a concrete feature target, or producing final user/API documentation only. Do not use it when the work is already fully specified and ready to implement.
---

# Requirements Decomposer

Users provide a vague feature description, user story, product requirement, or high-level implementation request. This Skill produces a structured, ordered list of atomic subtasks that can be executed by Claude Code, Open Code, a developer, or a ticket system. Each task includes a clear goal, bounded scope, dependencies, implementation steps, acceptance criteria, and risks or unknowns.

## When to Use This Skill

Use this Skill when the user says or implies any of the following:

- “Break this feature down”
- “Turn this into tasks”
- “Split this into tickets”
- “What are the steps to build X?”
- “Make an implementation plan”
- “Help me start on this”
- “Create a task list for an agent”
- “This requirement is too vague; decompose it”

Use it when the request is broad, ambiguous, multi-step, or likely to produce oversized tasks.

Do not use this Skill when the user asks you to write production code directly, debug a specific bug, refactor an existing implementation without a feature target, or generate final user/API documentation only.

## Core Workflow

### 1. Extract the Real Goal

Identify what is being built, who uses it, what outcome matters, and what “done” means at the feature level.

Ask or infer:

- What problem is the feature solving?
- Who is the user or consumer?
- What behavior must exist after implementation?
- What already exists in the system?
- What constraints are known?
- What is explicitly out of scope?

If critical information is missing, output a **Clarification Block** first, then continue using explicit assumptions.

### 2. Separate Requirements from Implementation

Distinguish between:

| Category | Meaning | Example |
|----------|---------|---------|
| Requirement | What must be true | “Users can reset their password” |
| Constraint | Rule or limit | “Reset link expires in 15 minutes” |
| Assumption | Unconfirmed detail | “Use email as the user identifier” |
| Implementation detail | How to build it | “Add a reset_tokens table” |
| Out of scope | Explicitly excluded | “No refresh-token support in this ticket” |

Do not let assumptions silently become requirements.

### 3. Map the Feature to Layers

Only include layers that apply.

| Layer | Use When the Feature Touches |
|-------|------------------------------|
| Data / Schema | Tables, migrations, models, persistence |
| Core Logic | Business rules, algorithms, state machines |
| API / Interface | Endpoints, UI components, CLI commands, SDK methods |
| Validation | Input checks, auth checks, authorization rules |
| Integration | External APIs, webhooks, queues, third-party services |
| Testing | Unit, integration, E2E, fixtures, mocks |
| Config / Infra | Env vars, feature flags, deployment, observability |
| Documentation | README, changelog, usage notes, migration notes |

### 4. Generate Candidate Tasks

For each applicable layer, create the minimum number of tasks needed to cover the requirement.

Prefer verbs:

- Add
- Create
- Update
- Refactor
- Validate
- Implement
- Remove
- Migrate
- Test
- Document

Avoid topic labels:

- “Authentication”
- “Dashboard”
- “Backend”
- “Tests”

### 5. Enforce Atomicity

A task is atomic only if it satisfies all rules in **Atomic Task Rules**. If a candidate task fails any rule, split it.

### 6. Order by Dependency

Order tasks so upstream outputs exist before downstream tasks use them.

Default ordering:

1. Clarification / assumptions, if needed
2. Data / schema
3. Config / env
4. Core logic
5. Integration
6. API / UI / CLI interface
7. Validation and error handling
8. Tests
9. Documentation or migration notes

Parallel tasks are allowed when they do not depend on each other.

## Atomic Task Rules

A task must be:

- **Action-oriented**: written as a concrete action, not a topic.
- **Single responsibility**: one main deliverable per task.
- **Bounded**: small enough for one focused implementation pass.
- **Verifiable**: has acceptance criteria that can be checked.
- **Explicitly dependent**: lists upstream tasks or `none`.
- **Independent enough**: does not require hidden changes elsewhere.
- **Agent-ready**: a coding agent can understand what to change and how to verify it.

**CRITICAL**: Never output an oversized task. If a task contains “and”, “also”, “then”, or multiple layers, split it unless the actions are trivially coupled.

## Required Task Output Template

Use this template for every decomposed feature:

```markdown
## Task Breakdown: <Feature Name>

**Total tasks**: N  
**Layers involved**: Data, Logic, API, Validation, Testing, ...

---

### [TASK-001] <short action-oriented task title>

- **Goal**:
- **Scope**:
- **Files / Components**:
- **Dependencies**:
- **Implementation Steps**:
  1.
  2.
  3.
- **Acceptance Criteria**:
  - [ ]
  - [ ]
- **Risks / Unknowns**:
  -
```

Also provide a compact execution checklist when the user asks for a short plan:

```markdown
- [ ] <action verb> <specific deliverable> — Acceptance: <verifiable result>
```

## Clarification Block

Prepend this when the input is too ambiguous to decompose safely:

```markdown
## Clarifications Needed

The following gaps affect decomposition. I will proceed using the assumptions below unless the user corrects them.

| # | Gap | Why It Matters | Assumption Used |
|---|-----|----------------|-----------------|
| 1 |  |  |  |
```

After the Clarification Block, continue with the task list. Do not stop unless the user explicitly asks only for questions.

## Decision Guide

Use this table to decide how to split tasks:

| Situation | Split By | Example |
|-----------|----------|---------|
| Multiple user actions | User journey step | “Create order” and “Cancel order” are separate |
| Backend plus frontend | API contract first, then UI | Endpoint task before UI component |
| Database plus business logic | Schema first, then logic | Migration before service method |
| Auth or permissions involved | Authorization task before interface | Permission check before protected route |
| External service involved | Contract/mock first, then integration | Webhook parser before live provider call |
| Testing spans many areas | Test per unit or flow | Utility tests separate from API tests |
| Migration needed | Data migration separate from code | Migration task before model update |
| Feature flag needed | Config task before behavior | Flag definition before guarded code |

## Good and Bad Task Examples

| Bad Task | Why It Fails | Better Atomic Task |
|----------|--------------|--------------------|
| Implement authentication | Too broad | Create password hashing utility |
| Improve dashboard | Vague outcome | Add error state to revenue chart |
| Refactor backend | No boundary | Extract invoice total calculation into service method |
| Add AI features | Ambiguous scope | Implement prompt template for support ticket summarization |
| Write all tests | Too broad | Add unit tests for invoice discount calculation |
| Handle errors | Vague output | Return `400 { code, fields }` for invalid signup input |

## Common Pitfalls

### Pitfall 1: God Tasks

A god task hides many changes behind one title.

Bad:

```markdown
- [ ] Implement user management
```

Good:

```markdown
- [ ] Add user schema migration — Acceptance: migration creates `users` table
- [ ] Implement user creation service — Acceptance: service validates email and stores user
- [ ] Add `POST /api/users` endpoint — Acceptance: valid request returns `201`
```

### Pitfall 2: Hidden Dependencies

Bad:

```markdown
- [ ] Add login button
```

Better:

```markdown
- [ ] Add login button — Acceptance: button calls existing `/api/auth/login` endpoint
```

Only use the better version if the endpoint already exists. Otherwise add an endpoint task first.

### Pitfall 3: Over-Decomposition

Atomic does not mean microscopic.

Bad:

```markdown
- [ ] Create variable `email`
```

Good:

```markdown
- [ ] Validate email format before submitting signup form — Acceptance: invalid email shows inline error
```

### Pitfall 4: Vague Acceptance Criteria

Bad:

```markdown
- [ ] Works correctly
```

Good:

```markdown
- [ ] Invalid email returns `400 { code: "VALIDATION_ERROR" }`
```

### Pitfall 5: Ignoring Unknowns

If a decision affects scope, dependency order, or acceptance criteria, mark it as a risk or unknown.

```markdown
- **Risks / Unknowns**:
  - Token expiry is not specified; assumed to be 24 hours.
```

## Quick Reference

| Task | Method | Note |
|------|--------|------|
| Start from vague request | Extract goal, users, constraints, and done criteria | Do not jump to files yet |
| Find missing facts | Add Clarification Block | Continue with assumptions |
| Split by layer | Data, logic, API, validation, testing, config | Not every layer applies |
| Make task atomic | One action, one deliverable, one verification path | Split at “and” |
| Order tasks | Dependency first, then layer order | Parallel tasks are allowed |
| Write acceptance criteria | Use observable results | Avoid “works correctly” |
| Keep agent-ready | Include files/components and dependencies | Agents need explicit boundaries |
| Handle ambiguity | State assumptions clearly | Do not silently guess |
| Scaffold task template | Use `scripts/scaffold-task-breakdown.py` | Useful for starting a structured breakdown |
| Avoid oversized work | Recursively split L/XL candidates | Never output a god task |

## Automation

Use the included script when you need a Markdown scaffold before filling in the actual decomposition.

Run from the Skill directory:

```bash
python3 scripts/scaffold-task-breakdown.py "user-profile-settings" --tasks 6 < requirement.txt
```

Or pipe a requirement directly:

```bash
echo "Add password reset to the API" | python3 scripts/scaffold-task-breakdown.py "password-reset" --tasks 5
```

The script has no external dependencies and runs on Ubuntu 24 aarch64 with Python 3.

## References

Read the reference files only when they are needed:

| Reference | When to Read |
|-----------|--------------|
| `references/atomic-task-checklist.md` | Before finalizing a task list; use it to verify that every task is atomic, testable, and agent-ready. |
| `references/decomposition-patterns.md` | When deciding how to split a vague feature across layers, user journeys, data models, APIs, UI, testing, or infrastructure. |
| `references/examples.md` | When you need good and bad examples of task titles, scope boundaries, dependencies, and acceptance criteria. |
| `references/worked-example.md` | When you need a complete end-to-end decomposition of a multi-layer feature. |

