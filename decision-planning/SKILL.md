---
name: decision-planning
description: Find and apply prior decisions, or compare and record new consequential choices about project contracts, architecture, user-visible behavior, providers, and releases. Use when a durable decision may govern or change the work, or when the user asks to propose, accept, review, or replace one.
---

# Decision Planning

Use the [CLI](scripts/decision-planning) for records and the [CLI contract](references/records.md) for inputs.
Use this workflow for choices whose consequences and rationale will matter after the current task.
Keep routine local choices in the owning work plan.

## Trigger and lookup

Check for governing decisions when starting work that could change a durable contract, product rule, architecture, security or data boundary, provider commitment, release policy, or accepted design.
Check once per affected scope and repeat when the scope or evidence changes materially.
Run `decision-planning search` first using the decision question, scope, affected symbols or paths, and topic or alias terms.
When a companion provides `decision-context ID`, pipe its JSON to `search --context`.
Open only the best matching records to confirm their scope, status, and current successor.
Apply a relevant accepted choice within its scope and surface a conflict if the request would change it.
Resume an existing proposal for the same unresolved question.
Automatically prepare a new Proposed record when the choice is consequential, will outlast the work, and needs a durable answer.
Link a replacement proposal to the accepted decision it would supersede.

## Workflow

1. Search the decision index and related records before creating a proposal.
   Reuse the existing record for the same question and link any replacement to its predecessor.
2. Compare credible options against the same decision drivers, using repository evidence and current primary sources when needed.
   For consequential trade-offs with credible alternatives that benefit from independent research, delegate one bounded comparison to a research subagent when available.
   Supply the question, constraints and criteria, and ask for primary sources, comparable costs, uncertainty, and evidence for each option.
   Check the research against the project before recommending an option.
   Perform the same comparison directly when delegation is unavailable.
   Record a recommendation, integer confidence in each assessment, uncertainty, and what evidence would change the recommendation.
   Capture one-time and recurring costs, assumptions, and sources when cost could change the choice.
3. Record the owner responsible for progressing the proposal and the named person or authorized role that can approve it.
   Keep the record Proposed until approval is obtained through the applicable policy.
   Use `policy ID` and bind the exact proposal revision from `show` to its selected option.
   If the approver selects an alternative, check that the consequences describe that choice and obtain approval for any material revision.
   Record the selected option, acceptance source, and consequences when it is accepted.
4. Hand off implementation consequences to their owning plans.
   Use TODO Planning optionally to create or link follow-up TODOs, and Milestone Planning optionally to link milestones.
   In standalone use, record stable references or follow-up outcomes directly.
5. Revisit time-sensitive decisions using a date or concrete trigger.
   Preserve the history when deprecating, superseding, or reversing an accepted decision.

## Records

Keep decision records and their `DECISIONS.md` index under `agent-planning/decisions/` at the project root.
Existing projects with records in `planning/decisions/` continue to use that tree.
Each decision gets its own compact Markdown file.
Keep index rows short with an ID, link, title, status, scope, topics or aliases, and a one-line decision summary.
The CLI supports search with short matching excerpts, status and topic filters, due reviews, and replacement timelines.
Keep monthly, quarterly, annual, or event-triggered reviews with the individual records and support optional reminder reporting.
Use the short ADR-style format for this iteration and defer RFC templates.

Use the current user's approval or an applicable Autonomy rule for acceptance.
For inferred acceptance, use the project modes `ask`, `always`, and `never`.
Without a configured rule, ask the named approver only when a consequential unresolved choice remains.
An `always` rule applies within delegated authority.
A `never` rule disables inferred acceptance.
Decision acceptance and implementation authority are separate.

Use a separate Autonomy preference for material ambiguity after checking existing choices, code, and sources.
The modes are `ask` for one focused question with a recommendation, `resolve` for a choice supported by project evidence within delegated judgment, and `defer` for recording the blocker and continuing independent work.
Default to `ask` when a material user preference is genuinely unresolved.
An unresolved material ambiguity keeps the decision Proposed regardless of the auto-accept mode.

## Deferred project conventions

Add project-guidance discovery and format adoption in a later iteration.
When project guidance specifies a decision workflow, location, template, or IDs, adopt it.
Use this skill's default for any conventions the project leaves unspecified.
