---
name: pending-todos
description: >-
  Reconcile pending action items from recent Claude Code conversation
  transcripts into a verified, priority-laned TODO list plus a single-page
  visual board. Use when the user asks "what are my pending todos", "what's
  pending / carryover for Monday", "loose ends from today / this week",
  "what didn't I finish", or wants a recap of unfinished work across today's
  sessions. Reads transcripts, fans out extraction agents, then cross-checks
  every ticket against Linear and every customer escalation against Slack
  before listing anything. Do NOT use for planning new work, single-PR status,
  or release coordination (use release-train for that).
---

# Pending TODOs

Turn the day's Claude Code conversations into a trustworthy "what's still open"
list. The value of this skill is the **verification pass** — raw transcript
summaries (especially from sub-agents) routinely hallucinate ticket numbers,
invent customers, and mis-attribute fixes. Nothing reaches the final list until
it is confirmed against Linear and/or Slack.

## Defaults (chosen by the user)

- **Scope:** today. Override only if the prompt names another window
  ("this week", "since Friday", explicit dates).
- **Verification:** always cross-check (never skip — it is the whole point).
- **Output:** priority-laned markdown in chat **and** a single-page board via
  `visual-explainer:generate-web-diagram`, every run.

## Workflow

### 1 — Resolve scope
Default to today's date. If the prompt names a window, convert it to an
absolute start datetime. On a Monday, "Friday" / "since I last worked" means
spanning the weekend — include Fri+Sat+Sun+today.

### 2 — Find transcripts
The current project's transcripts live in
`~/.claude/projects/<cwd-with-slashes-as-dashes>/*.jsonl` (e.g. `/Users/x/Proj`
→ `-Users-x-Proj`). List `*.jsonl` files modified since the scope start:

```
find ~/.claude/projects/<dir>/ -maxdepth 1 -name "*.jsonl" -newermt "<start>"
```

Exclude:
- Sub-agent transcripts under `*/subagents/` (they are fragments).
- The current meta-session — i.e. the one running THIS skill. A transcript that
  is itself "what are my pending todos" is not a work session; skip it or it
  produces a recursive, hollow summary.

### 3 — Fan out extraction (one parallel agent per transcript)
Send all agents in a single message so they run concurrently. Give each the
exact file path and this fixed contract:

> Parse the JSONL transcript at `<path>`. User messages: `type=="user"`,
> `message.content` is a string or an array with `type=="text"` parts.
> Assistant: `type=="assistant"`. Ignore tool_use/tool_result noise.
> Report concisely: **TOPIC** (one line); **PENDING ITEMS** (work not finished,
> deferred, blocked, or named as a next-step/follow-up/TODO — each with *why*
> it's pending and any ticket IDs, PR numbers, branches verbatim); or
> **NOTHING PENDING**. Do not invent follow-ups that weren't discussed. <200 words.

Filter out `null` returns (skipped agents).

### 4 — Merge
Collapse the same incident across multiple sessions into one item (a single bug
or customer often spans two or three transcripts). Note which sessions each
merged item came from.

### 5 — Verify before listing  ← do not skip
Treat every sub-agent claim as **unverified**. Before an item appears on the
final list:

- **Every ticket ID** → `mcp__linear-server__get_issue`. Confirm it exists, and
  that its title/status/assignee match how the summary described it. A summary
  that calls `RET-XXXX` "the downgrade fix" when Linear says it's a different
  feature is a mis-attribution — correct or drop it.
- **Every customer-facing escalation** → read its Slack thread
  (`mcp__claude_ai_Slack__slack_read_thread`, or search if no link). The thread
  often changes the story (intended behavior vs. bug; already-resolved;
  re-routed to CS; a stated expiry that voids a restitution).
- **Confabulations get retracted explicitly.** If a claimed customer, workspace
  ID, or ticket returns zero matches in its source transcript (grep it) or in
  Linear/Slack, drop it and say so in a "Retracted" section with the reason.
- Linear prefixes map to teams: RET / INT / BUG / GRO. Leadsales uses Linear,
  not Jira.

### 6 — Output
Markdown grouped into priority lanes, in this order:
1. **Can't wait** (weekend / today / hard external deadline)
2. **Customer-facing** (gated or time-sensitive)
3. **Engineering** (from incident investigations)
4. **Tracked tickets** (Linear cycle work, with milestone + priority)
5. **Follow-ups / admin**

Every ticket reference carries a one-line description, never a bare number.
Add a short **Provenance** note listing what was verified and what was retracted.

Then always render the board:
invoke `visual-explainer:generate-web-diagram` with the reconciled content,
laid out as priority lanes with status badges and a deadline strip.

## Notes
- Sub-agents have inconsistent Bash/git perms; they only read + summarize. The
  orchestrator does the Linear/Slack verification and the final write-up.
- Dates in items are absolute (convert "next Monday" → the real date).
- If a transcript is huge, the extraction agent reads it directly rather than
  loading it into the orchestrator's context.
