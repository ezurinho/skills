---
name: gen-priority-sorter
description: Trigger this Skill whenever a user pastes a list of TODOs, tasks, tickets, backlog items, feature requests, bug fixes, or implementation steps and needs them re-ordered by urgency, risk, dependency, value, or effort. Use it for phrases such as “prioritize these tasks,” “sort this backlog,” “what should I do first,” “order by importance and dependency,” “re-rank this task list,” “top 3 things to start with,” or “sprint priority order.” The Skill scores each item on urgency, impact, dependency depth, risk of delay, effort, and business value, then produces a ranked list with clear reasons, suggested first-action items, and dependency chains. Not used for task decomposition, time estimation, or technology selection. Do not use it when the user only wants to add new tasks or describe features without sorting them.
---

# Priority Sorter

Users provide a list of TODOs, tasks, tickets, backlog items, feature requests, or implementation steps. This Skill re-orders the list by urgency, dependency, risk, value, and effort, producing a ranked execution order with clear reasoning, dependency chains, first-action recommendations, and deferral suggestions.

## When to Use This Skill

Use this Skill when the user asks questions such as:

- "Prioritize these tasks"
- "Sort this backlog"
- "What should I do first?"
- "Order by importance and dependency"
- "Re-rank this task list"
- "Top 3 things to start with"
- "Sprint priority order"
- "Which tasks are blocking which?"
- "What can wait?"
- "Rank these by urgency"

Do not use this Skill for task decomposition, time estimation, technology selection, or when the user only wants to add new tasks without sorting them.

## Core Sorting Workflow

### 1. Ingest the Task List

Accept input in any of these formats:

- Markdown checklist (`- [ ] Task`)
- Numbered list (`1. Task`)
- Raw text lines
- Table of tasks with metadata

If the list is too large or unstructured, ask the user to group or clarify.

### 2. Extract Sorting Dimensions

For each task, determine:

| Dimension | Question |
|-----------|----------|
| Urgency | How soon must this be done? Does it block a deadline, release, or user? |
| Impact / Value | How many users or downstream systems benefit? Is it a bottleneck? |
| Dependency Depth | How many tasks depend on this task being done first? |
| Dependency Count | How many other tasks must be done before this one? |
| Risk of Delay | What breaks or escalates if this is not done soon? |
| Effort | Rough effort level (XS/S/M/L). Lower effort may mean faster wins. |
| External Blockers | Is this waiting on someone else, an approval, or a release window? |

### 3. Build a Dependency Graph

Identify explicit and implicit dependencies:

```text
Task A -> Task B  (B needs A done first)
Task C -> no dependencies
Task B -> Task D  (D needs B done first)
```

A task that many other tasks depend on should be ranked higher.

Rules:

- If D depends on B and B depends on A, then A must come before B, and B before D.
- If multiple tasks depend on one task, that one task has higher blocking priority.
- If a task has unresolved external dependencies, deprioritize it or assign it a prerequisite.
- Mark cycles if they exist and flag them as needing resolution.

### 4. Score Each Task

Use a simple weighted formula:

```text
Priority Score = w1·Urgency + w2·Impact + w3·(Dependency Depth) + w4·(1/Effort) + w5·Value
```

Default weights (adjustable by context):

| Factor | Weight | Why |
|--------|--------|-----|
| Urgency | 0.30 | Time pressure and deadlines |
| Dependency Depth | 0.25 | Blocking impact on other work |
| Impact / Value | 0.20 | User or business value delivered |
| Effort (inverse) | 0.15 | Favor quick wins where appropriate |
| Risk of Delay | 0.10 | Cost of not doing it soon |

### 5. Produce Ranked Order

Order tasks by:

1. Dependency-first ordering (prerequisites before dependents).
2. Within each dependency level, sort by priority score descending.
3. Surface "do this first" items (low effort, high impact, no dependencies).
4. Mark "defer" items (low urgency, low risk, no dependents).

### 6. Add Execution Recommendations

For the top-ranked task(s), add:

- Why it is ranked first.
- What is needed before starting.
- What it unblocks.
- Whether it can be worked in parallel with anything else.

## Priority Levels

| Label | Meaning | Action |
|-------|---------|--------|
| P0 — Critical / Now | Blocks a release, SLA, or immediate user impact. | Start immediately. |
| P1 — High / This Week | Important and should be started as soon as dependencies clear. | Queue for this sprint or this week. |
| P2 — Medium / Next | Valuable but can wait for higher-priority work to finish. | Queue for next sprint or after P0/P1. |
| P3 — Low / Eventually | Nice-to-have, no urgency, low risk of delay. | Backlog. Revisit when priorities shift. |
| P4 — Defer / Watch | No active demand; may never be needed. | Keep in backlog with a review date. |

## Output Template

```markdown
## Prioritized Task Order

**Total tasks**: N  
**Dependency chains detected**: M

---

### Priority Summary

| Rank | Task | Priority | Score | Why This Rank |
|------|------|----------|-------|---------------|
| 1 |  | P0 |  |  |
| 2 |  | P1 |  |  |
| 3 |  | P1 |  |  |
| ... |  |  |  |  |

---

### Dependency Chains

```text
Task A -> Task B -> Task D
Task C -> no dependencies
```

---

### Start Here: Top Actions

1. **Task X** — <Reason>
   - Ready to start: Yes / Needs <prerequisite>
   - Unblocks: <dependent tasks>

2. **Task Y** — <Reason>
   - Ready to start: Yes / Needs <prerequisite>
   - Unblocks: <dependent tasks>

---

### Do In Parallel

Tasks that can be worked on simultaneously because they share no dependencies:

| Group | Tasks |
|-------|-------|
| A |  |
| B |  |

---

### Defer or Revisit

Tasks that can safely wait:

| Task | Defer Reason | Recommended Review Date |
|------|-------------|------------------------|
|  |  |  |

---

### Risks and Assumptions

- <assumption or risk>
```

## Dependency Rules

### Rule 1: Prerequisites First

If Task A must be done before Task B, A always ranks higher than B, regardless of urgency score.

### Rule 2: Blocking Impact

If multiple tasks depend on Task A, A gets a priority boost proportional to its impact on downstream work.

### Rule 3: External Dependencies

If a task depends on an external team, approval, or release, mark it as blocked. Move it down unless the dependency is resolved or being actively unblocked.

### Rule 4: Quick Wins

If two tasks have equal priority and similar dependency positions, prefer the lower-effort task. This keeps momentum.

### Rule 5: Risk Escalation

If delaying a task creates growing risk (security, compliance, data loss), escalate its priority even if its other scores are low.

### Rule 6: Single Owner

A task that blocks multiple people or teams should be a top priority to avoid multi-team idle time.

## Common Pitfalls

### Pitfall 1: Sorting by Gut Feeling

Bad:

```markdown
Just do task A first because it seems important.
```

Good:

```markdown
Task A ranks first because it has the highest urgency score, is a dependency for 3 other tasks, and is blocked by nothing.
```

### Pitfall 2: Ignoring Hidden Dependencies

Bad:

```markdown
Task B is urgent because the stakeholder said so.
```

Good:

```markdown
Task B has high urgency but depends on Task A which is not started. Task A should be ranked first to unblock B.
```

### Pitfall 3: All Tasks Are P0

Bad:

```markdown
All 15 tasks are priority P0.
```

Good:

```markdown
P0 should be limited to tasks that block a release or cause immediate user impact. Most urgent tasks are P1. Mark a hard limit: no more than 3 P0 items at a time.
```

### Pitfall 4: Ignoring Parallelization

Bad:

```markdown
Task A, B, C, D in sequential order.
```

Good:

```markdown
Task A must come first, but Tasks B and C have no dependencies on each other and can be worked in parallel after A finishes.
```

## Quick Reference

| Situation | Method | Note |
|-----------|--------|------|
| Many tasks, no dependencies | Sort by urgency and impact only | Use weighted score |
| Dependency chains exist | Dependency-first, then score | Prerequisites always before dependents |
| External blocker | Mark as blocked, move down | Do not rank above ready tasks |
| Two tasks equal priority | Prefer the lower-effort task | Momentum matters |
| Everything looks urgent | Force a P0 limit of 3 | All-caps P0 means nothing is P0 |
| Task blocks many others | Boost its priority | Blocking impact is a multiplier |
| Task is a prerequisite for many | Rank it higher | Dependency depth matters more than isolated urgency |
| Quick win available | Include a note recommending it | Fast wins build momentum |

## Automation

Use the included script to score and rank a task list from JSON input:

```bash
python3 scripts/sort-priorities.py --input priority-input.json
```

The script has no external dependencies and runs by default on Ubuntu 24 aarch64 with Python 3.

## References

| Reference | When to Read |
|-----------|--------------|
| `references/priority-framework.md` | When defining urgency, impact, risk, and effort scoring criteria. |
| `references/examples.md` | When you need examples of dependency chains, blocking analysis, and ranked task lists. |
| `references/output-templates.md` | When formatting a finalized priority report for a team or stakeholder. |