---
name: gen-time-estimator
description: Trigger this Skill whenever a user asks for development effort, delivery time, sprint sizing, or feasibility estimates from a task description, feature request, code change, bug fix, refactor, migration, integration, or implementation plan. Use it for phrases such as “how long will this take,” “estimate this task,” “give optimistic pessimistic most likely,” “size this ticket,” “is this a one-day task,” or “break down the effort.” The Skill estimates effort in developer hours or days using optimistic, most likely, and pessimistic scenarios, identifies complexity drivers, separates implementation from testing, review, and deployment, and exposes assumptions and risks. It should produce a concise estimate table, a workstream breakdown, and a confidence note. Not used for fixed-price contracts, legal SLAs, performance benchmarking, exact calendar scheduling without team capacity, or estimating work with no meaningful task description. Do not use it when the user only wants a task decomposition without effort estimates.
---

# Development Time Estimator

Users provide a task description, feature request, bug fix, refactor, migration, integration request, or code change scope. This Skill produces an optimistic, most likely, and pessimistic development effort analysis based on complexity, uncertainty, dependencies, testing needs, and release risk. It returns explainable estimates, assumptions, risks, and recommendations that can be used for planning or agent execution.

## When to Use This Skill

Use this Skill when the user asks questions such as:

- “How long will this feature take?”
- “Estimate this task”
- “Give optimistic, pessimistic, and most likely estimates”
- “Is this an S/M/L task?”
- “How long will this bug fix take?”
- “Will this refactor take more than one day?”
- “Can this requirement fit into one sprint?”
- “Estimate development time from this task description”

Do not use this Skill for fixed-price commitments, legal SLAs, performance benchmarks, exact calendar scheduling without team capacity, or guesswork when no meaningful task description is provided.

## Core Estimation Workflow

### 1. Define the Estimation Target

Confirm what is being estimated:

| Check | Purpose |
|-------|---------|
| Task target | What must be delivered |
| Current system | What code, APIs, data models, or workflows already exist |
| Scope boundary | What is included and explicitly excluded |
| Dependencies | Other tasks, external services, approvals, or environments |
| Verification method | How completion will be checked |
| Release requirements | Migration, config, rollout, rollback, or documentation needs |

If information is missing, output **Assumptions** first. Do not pretend the estimate is certain.

### 2. Split Workstreams

Break the task into estimable workstreams instead of giving one unexplained number.

Common workstreams:

| Workstream | Include When |
|------------|--------------|
| Clarification | Requirements or business rules are ambiguous. |
| Data / Schema | Tables, fields, migrations, indexes, or historical data are involved. |
| Core Logic | Business rules, algorithms, state machines, or calculations are involved. |
| API / UI / CLI | Interfaces, pages, components, or commands are changed. |
| Integration | Third-party services, webhooks, queues, or external systems are involved. |
| Permissions / Validation | Login, roles, permissions, input validation, or error handling are involved. |
| Testing | Unit tests, integration tests, E2E tests, fixtures, mocks, or regression tests are needed. |
| Config / Deploy | Env vars, feature flags, CI/CD, rollout, rollback, or monitoring are needed. |
| Documentation / Migration Notes | README, changelog, runbook, or migration notes are needed. |

### 3. Use Three-Point Estimation

Provide three values for each workstream:

| Scenario | Meaning |
|----------|---------|
| Optimistic O | Everything goes smoothly, dependencies are clear, and there is little rework. |
| Most Likely M | Normal development pace, including common small issues. |
| Pessimistic P | Dependencies block progress, requirements need clarification, compatibility issues appear, or test fixes are needed. |

Use PERT estimation:

```text
Expected = (O + 4M + P) / 6
StdDev = (P - O) / 6
```

Interpretation:

| Range | Meaning |
|-------|---------|
| Expected ± 1σ | Rough confidence range |
| Expected ± 2σ | More conservative risk range |
| P / O > 3 | High uncertainty; split or clarify further |

### 4. Separate Implementation Time from Delivery Time

Development hours are not the same as calendar time.

State whether the estimate includes:

- Local implementation
- Self-testing
- Code review changes
- Test fixes
- Integration work
- Data migration
- Deployment verification
- Rollback plan
- Documentation updates

If the user only asks “how long to develop,” include implementation and self-testing by default, but exclude external waiting time.

### 5. Mark Uncertainty and Risks

Every estimate must include:

- Key assumptions
- Main risks
- Conditions that could expand the estimate
- Suggested clarification questions or next steps

**CRITICAL**: Do not output a single isolated number. An unsupported estimate can mislead planning.

## Estimation Rules

- Default to hours. Convert to days only when the estimate exceeds 16 hours.
- Do not hide buffers. If a buffer is needed, show it separately.
- If the most likely estimate exceeds 2 days, recommend splitting the task.
- If the pessimistic estimate is more than 3x the optimistic estimate, mark it as high uncertainty.
- If the task depends on an external team or third-party service, increase the pessimistic estimate.
- If the task involves data migration, permissions, external integration, or compatibility constraints, include extra testing and rollback time.
- For bug fixes, estimate investigation first, then fix and verification.
- For refactors, estimate understanding the existing code and building a safety-net test suite first.

## Output Template

```markdown
## Time Estimate: <Task Name>

### Summary

| Scenario | Estimate |
|----------|----------|
| Optimistic | <hours> |
| Most Likely | <hours> |
| Pessimistic | <hours> |
| PERT Expected | <hours> |
| Confidence Range | <Expected ± 2σ> |

### Workstream Breakdown

| Workstream | Optimistic | Most Likely | Pessimistic | Notes |
|------------|------------|-------------|-------------|-------|
| <area> | <hours> | <hours> | <hours> | <reason> |

### PERT Calculation

- Expected = (O + 4M + P) / 6
- StdDev = (P - O) / 6
- Conservative Range ≈ Expected ± 2σ

### Assumptions

- <assumption>

### Complexity Drivers

- <driver>

### Risks

- <risk>

### Recommendation

<short recommendation>
```

## Complexity Factors

| Factor | Low Complexity | Medium Complexity | High Complexity |
|--------|----------------|-------------------|-----------------|
| Requirement clarity | Clear acceptance criteria | Some unknowns | Multiple business decisions are unclear |
| Code familiarity | Familiar module | Need to read related code | Legacy code or implicit behavior |
| Dependency count | No external dependency | 1-2 internal dependencies | Multiple teams or third-party dependencies |
| Data change | No migration | Simple field migration | Multi-table migration with backfill and rollback |
| Integration complexity | No integration | Internal API | External API, webhook, queue, or SDK |
| Permission complexity | No permission change | Single role check | Multi-role, multi-tenant, audit, or compliance rules |
| Testing burden | Simple unit tests | Multiple scenarios or mocks | Complex integration/E2E tests or no test harness |
| Release risk | Low risk | Config or rollout needed | Migration, rollback, monitoring, or maintenance window |

## Common Pitfalls

### Pitfall 1: Giving Only One Number

Bad:

```markdown
This should take about 4 hours.
```

Good:

```markdown
Optimistic 3h, most likely 5h, pessimistic 9h, PERT expected about 5.3h. Main risk: the third-party API documentation is incomplete.
```

### Pitfall 2: Ignoring Testing and Fix Time

Bad:

```markdown
Implement the endpoint: 2h.
```

Good:

```markdown
Implement the endpoint: 2h, verification and error handling: 1.5h, tests and fixes: 2h, most likely total about 5.5h.
```

### Pitfall 3: Counting Calendar Waiting Time as Development Hours

Bad:

```markdown
Third-party approval takes 2 days, so development is 16h.
```

Good:

```markdown
Development effort is about 6h. External approval and integration waiting time are calendar risks, not development hours, but they affect the delivery date.
```

### Pitfall 4: Not Splitting High-Uncertainty Work

Bad:

```markdown
Refactor the payment module: 40h.
```

Good:

```markdown
Split into: understand current flow, add characterization tests, extract boundaries, replace incrementally, and run regression verification. Estimate each subtask separately.
```

## Quick Reference

| Situation | Method | Note |
|-----------|--------|------|
| User gives only one sentence | List assumptions first, then estimate | Make uncertainty explicit |
| Task is vague | Add a clarification workstream | Do not pretend precision |
| Database is involved | Include migration and rollback | Historical data can expand pessimistic time |
| Third party is involved | Include integration and failure handling | External dependencies increase P |
| Bug fix | Split investigation, fix, and verification | Investigation may be the largest part |
| Refactor | Estimate test safety net first | Refactors without tests are risky |
| Estimate is too large | Recommend splitting | Most likely > 2 days should be split |
| P/O > 3 | Mark high uncertainty | Ask for clarification or a spike |

## Automation

Use the included script to quickly generate a three-point estimate Markdown draft:

```bash
python3 scripts/estimate-time.py "Add password reset" --optimistic 4 --most-likely 7 --pessimistic 13
```

Or pass a JSON file:

```bash
python3 scripts/estimate-time.py --input estimate-input.json
```

The script has no external dependencies and runs by default on Ubuntu 24 aarch64 with Python 3.

## References

| Reference | When to Read |
|-----------|--------------|
| `references/estimation-checklist.md` | Before returning an estimate; use it to check for missing scope, testing, risks, or buffers. |
| `references/complexity-factors.md` | When judging task complexity and adjusting optimistic, most likely, and pessimistic values. |
| `references/examples.md` | When you need examples for bug fixes, features, refactors, migrations, and integrations. |
