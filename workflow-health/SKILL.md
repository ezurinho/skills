---
name: workflow-health
description: Build or improve operational dashboards, command centers, or overview pages that expose workflow stages, bottlenecks, backlog, readiness, and next-best actions. Use when the user wants a funnel snapshot, operator dashboard, command-center page, lane comparison, workflow health view, or a clearer picture of where work is getting stuck across any multi-step process.
---

# Workflow Health

Use this skill when the goal is not just to show records, but to help an operator understand how a workflow is performing and where to act next.

This applies to any multi-step process, including lead funnels, recruiting, approvals, onboarding, document review, loan ops, fulfillment, campaign execution, and other queue-based workflows.

## Core Outcome

Build views that help answer:

- Where is the backlog?
- What is ready right now?
- What is blocked or waiting on review?
- What is the current bottleneck?
- What are the next best actions?
- Where should the next hour of work go?

## Design Principles

- Prefer operational clarity over raw data dumps.
- Show stages, lanes, or queues explicitly.
- Surface bottlenecks, not just totals.
- Preserve important differences between lanes instead of flattening everything into one ranked list.
- Keep the overview actionable: the user should be able to decide what to do next from the screen.
- Treat summary views as orchestration layers above detailed workspaces, not replacements for them.

## Default Building Blocks

When relevant, prefer some combination of:

- top-line summary metrics
- stage or lane comparisons
- readiness counts
- backlog counts
- review / approval bottlenecks
- contactability or actionability rates
- next-best action cards
- queue health snapshots
- explicit bottleneck labels
- direct links into the deeper workflow pages

## Recommended Workflow

1. Identify the workflow units.
   Units might be stages, lanes, queues, teams, owners, or approval states.

2. Define what matters operationally.
   Usually this includes readiness, backlog, review state, blocked items, throughput proxies, and next actions.

3. Preserve meaningful distinctions.
   If two lanes have different economics, source quality, ownership, or process rules, compare them side by side instead of merging them into one undifferentiated view.

4. Build the smallest useful command center first.
   Start with a compact overview that helps with decision-making, then deepen only if the user needs more drill-down.

5. Make next actions explicit.
   A good workflow-health view should point the operator toward the most important immediate work.

6. Check information density.
   Reduce scrolling, repetition, and duplicated panels. Keep the most decision-critical information above the fold when practical.

## Questions To Answer During Design

- What counts as ready?
- What counts as blocked?
- What is waiting on research, approval, or review?
- What is the highest-value lane or stage?
- Which metric best captures the current bottleneck?
- What should appear as the next-best action?
- Should this be a standalone overview page, or a summary section inside an existing workspace?

## UI Patterns To Prefer

- lane comparison cards
- health snapshot cards
- stage metrics with short explanations
- compact action lists
- operator summaries with plain-language bottleneck labels
- responsive grids instead of long single-column dumps

## Avoid

- giant tables as the only overview
- merging unlike workflows into one score without context
- using the same score to compare records from fundamentally different lanes
- dashboards that show totals but do not help prioritize action
- decorative complexity that reduces scanning speed

## Useful Trigger Phrases

This skill should be considered when the user says things like:

- "show me the bottlenecks"
- "build an ops dashboard"
- "make a command center"
- "give me a funnel snapshot"
- "compare these workflows"
- "show workflow health"
- "where is the backlog"
- "what should we work on next"
- "make this easier to operate"

## Deliverable Standard

The resulting view should make it easy for a human operator to:

- understand workflow health quickly
- spot the bottleneck
- see what is ready now
- understand what is blocked
- choose the next action with confidence
