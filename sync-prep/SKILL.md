---
name: sync-prep
description: Produce a Block 1 briefing for a Shape-Up cycle's daily sync. Outputs a Spanish one-liner ready to read aloud summarizing what I decided since [date], plus cross-stream entries by other devs since [date] that might constrain my work today. Use before the cycle's daily sync at 09:00.
disable-model-invocation: true
allowed-tools: Bash, Read, AskUserQuestion
---

Produce a pre-sync briefing for a Shape-Up cycle's daily sync (e.g., RET-1237 in the Lead Agent Paywall cycle). The dev consumes the output in chat — no Slack post, no Linear write, no file. The Block 1 draft is delivered verbally at the daily; this skill drafts what to say.

The skill operates on the same cycle artifacts as `/cycle-context` (cycle parent's pinned `📋 Decisions Log` comment + the current sub-issue's top-level comments) but with a date filter and a concise, partitioned-by-author presentation.

## Arguments

Free-form. The skill parses:

- **Ticket ID** matching `/[A-Za-z]{2,5}-\d+/` (case-insensitive; canonicalize to uppercase before calling Linear MCP). If absent from args, infer from the current git branch the same way `/cycle-context` does. If still unresolved, ask via `AskUserQuestion`.
- **Since window** matching `--since YYYY-MM-DD` (or ISO-8601 timestamp). Default: yesterday 00:00 local time, computed via `date -v-1d +"%Y-%m-%dT00:00:00%z"` on macOS.
- **`--draft-to-slack` flag** (no value). When present, after emitting the chat briefing the skill prompts to create a Slack DM-to-self draft with the same content. Off by default — chat-only is the safer default since Slack drafts can't be edited or deleted programmatically.
- **`--no-confirm` flag** (no value). When present, Step 7's pre-Slack confirmation prompt is skipped — the Slack draft is created immediately after rendering. Use ONLY in headless/scheduled runs where no human is watching the chat. No-op without `--draft-to-slack` (it has nothing to skip).

Examples:
- `/sync-prep` — infer ticket from branch, since = yesterday 00:00 local, chat-only
- `/sync-prep RET-1230` — explicit ticket, chat-only
- `/sync-prep --since 2026-05-29` — explicit window (e.g., Monday run reaching back to Friday)
- `/sync-prep --draft-to-slack` — chat output, then opt-in Slack DM-to-self draft (interactive confirmation)
- `/sync-prep RET-1216 --draft-to-slack --no-confirm` — headless/scheduled-run shape (no interactive prompts; falls back to local file if Slack auth is missing)

## Workflow

### Step 1: Resolve targets and time window

Same ticket → cycle parent resolution as `/cycle-context` read mode Steps 1–3. Required outputs:

- `cycleParentId` — the cycle ticket.
- `subIssueId` — the current ticket (may equal `cycleParentId` if working on the cycle directly).
- `stream` — inferred from the sub-issue title prefix (`A1` / `B5` / `C2` / etc.). `None` when working on the cycle parent directly.
- `logCommentId` — the pinned `📋 Decisions Log` comment ID on the cycle parent.
- `since` — ISO-8601 timestamp of the start of the window.

Fail loud if `logCommentId` is absent. Sync prep is only meaningful for cycles with a Decisions Log; no point producing an empty briefing.

### Step 2: Fetch recent entries

Fetch in parallel:

1. **Cycle log replies**: `mcp__linear-server__list_comments(issueId = cycleParentId)`. Filter to comments where `parentId == logCommentId` AND `createdAt >= since`.
2. **Sub-issue ADRs**: `mcp__linear-server__list_comments(issueId = subIssueId)`. Filter to comments where `parentId == null` AND `createdAt >= since`. Skip this fetch when `subIssueId == cycleParentId`.

### Step 3: Partition by author

Classify each fetched entry by author email:

- **Me**: `author.name` (Linear stores it as the email) starts with `raul.guzman` (case-insensitive).
- **Others**: any other email (JC = `juan.carlos…`, Ivan = `ivan.diaz…`, Fanny = `stefanny.torres…`, Walo, Damián).

The partition applies independently to both fetched sources: cycle-log replies (feeds the "What others decided" and "Block 1 draft" sections in Step 5) and sub-issue comments (feeds the "Others' notes on my sub-issue" and "My sub-issue ADRs" sections in Step 5).

### Step 4: Detect entries that name my stream

For each entry authored by **others**, scan the `Impacto por stream:` (or `Impacto cross-stream:`) section. Flag any entry whose impact list mentions the current `stream` code — e.g., for `C2`, flag entries that list `C2 (RET-1230)`, `C1-C4`, or any explicit `C*` reference under Impacto. These are the entries Raúl most needs to know about before walking into the daily.

If `stream` is `None` (working on the cycle parent), skip this filter — surface everything.

### Step 5: Emit the briefing

Output a chat block with three sections. Author tag formatting follows the same `[YYYY-MM-DD HH:MM author]` convention as the rest of the cycle artifacts.

```
## Sync prep · <Cycle title> · since YYYY-MM-DD HH:MM

### Block 1 draft (Spanish, para leer en voz alta)

<one-liner per cycle-log entry I authored, chained if multiple. Format:
"Ayer apenté al log: <decision one-liner>. Afecta a <streams>. Link en el comentario.">

<If multiple: "Ayer apenté N decisiones al log: <a>; <b>; <c>. Detalle en cada comentario.">

<If zero cycle-log entries authored by me: "Nada nuevo de mi parte ayer.">

### What others decided since YYYY-MM-DD HH:MM

For each entry authored by others (newest first), bullet:
- `[YYYY-MM-DD HH:MM <author>] <decision one-liner>. Streams listed in Impacto: <streams>. Link: https://linear.app/leadsales/issue/<RET-XXXX>#comment-<comment-id>`

If none: "No cross-stream entries from others since <since>."

### Entries naming my stream (`<stream>`)

For each flagged entry from Step 4:
- `<author>: <decision>. Impact on me (verbatim): "<per-stream impact note>". Link: <URL>`

If none: "No entries from others name my stream's impact since <since>."

### Others' notes on my sub-issue

For each top-level comment on the sub-issue authored by someone other than me, newest first:
- `[YYYY-MM-DD HH:MM <author>] <one-liner summary of the note>. Link: https://linear.app/leadsales/issue/<sub-issue>#comment-<comment-id>`

Common pattern: the PM (Fanny) propagates a cycle-log decision into the sub-issue's context with implementation implications spelled out. These are usually the highest-signal items for the dev — already filtered to your work. Surface BEFORE the cycle-log entries when scanning, even though they appear later in the layout.

If none: omit this section entirely.

### My sub-issue ADRs since YYYY-MM-DD HH:MM

For each sub-issue ADR I authored:
- `[YYYY-MM-DD HH:MM] <decision one-liner>. Link: <URL>`

If none: omit this section entirely (don't emit a "No ADRs" placeholder — own-ADR absence is fine and doesn't need callouts).
```

### Step 6: Hand off

End with a one-line chat-side summary (English):

> Sync prep emitted. Window: since <since>. My cycle-log entries: N. My sub-issue ADRs: M. Others' cycle-log entries: K (J name my stream). Others' notes on my sub-issue: P.

### Step 7: Slack DM-to-self draft (only when `--draft-to-slack` was passed)

Skip this step entirely when the flag was absent. The chat output from Steps 5–6 is the only artifact.

When the flag was passed:

1. **Confirm before posting**, unless `--no-confirm` was passed:
   - **`--no-confirm` present** — skip the prompt entirely and proceed to step 2. The flag is the explicit headless-run signal; no human is watching the chat to answer the prompt.
   - **`--no-confirm` absent** — ask via `AskUserQuestion`: "Briefing looks good — create as Slack DM-to-self draft? (Slack drafts cannot be edited or deleted programmatically once created; you'll need to manually clean up if you change your mind.)"
     - **Yes, create the draft** — proceed.
     - **No, skip** — abort the Slack step. Chat output stands as the only artifact.
2. **Load the Slack tool schema** via `ToolSearch("select:mcp__claude_ai_Slack__slack_send_message_draft")` if not yet loaded — the tool's parameter shape (channel vs user_id, text vs blocks) is needed to call it correctly.
3. **Resolve the recipient.** The draft target is the dev's own Slack user (DM-to-self). Pass the dev's own user identifier in whichever parameter the tool requires — most Slack APIs accept your own user ID as a channel for self-DM. If the tool surfaces an ambiguous error about recipient, fall back to step 6 of this section (manual-paste fallback).
4. **Render the body as Slack mrkdwn.** Slack does NOT render Markdown `###` headers; convert each `### Heading` to a bold line (`*Heading*`) before sending. Other transformations:
   - `### ` → `*` … `*` (bold heading)
   - Keep bullet `-` lists as-is — Slack renders them.
   - Keep the Spanish Block 1 verbatim. It should appear as the first bold section so it's the easy-scroll target during the meeting.
   - Strip any link `<…>` syntax artifacts if Slack mrkdwn ever conflicts; otherwise leave Linear URLs as plain `https://…` (Slack auto-linkifies).
5. **Create the draft.** Call `mcp__claude_ai_Slack__slack_send_message_draft` with the rendered body. Verify the response returns a draft ID.
6. **Report in chat:** "Slack draft created — open it in Slack to review before the daily. The skill cannot edit or delete this draft; manual cleanup if you decide not to use it."
7. **Fallback path.** If the Slack tool is unavailable, errors out, or the schema is unresolvable, do NOT fail the whole skill. Behavior splits by mode:
   - **Interactive run (`--no-confirm` absent):** print the rendered Slack-ready body in chat under a `### Slack-ready draft (paste manually)` heading and instruct the user to paste it into their own Slack DM-to-self.
   - **Headless run (`--no-confirm` present):** chat is not being watched. Write the rendered body to `~/.claude/skills/sync-prep/runs/<YYYY-MM-DD>.md` via Bash (create the directory if missing). Report the file path in chat (in case logs are captured). The dev can open the file the next time they open Claude Code or a terminal.

## Conventions to preserve

- **Chat-only output by default.** No Slack post, no Linear write, no file write. The skill is informational; the Block 1 draft is read aloud at the daily. The opt-in `--draft-to-slack` flag adds a Step 7 Slack DM-to-self draft for second-screen reference during the meeting — never auto-default-on, never invoked without the user passing the flag explicitly. The `--no-confirm` flag (meaningful only alongside `--draft-to-slack`) bypasses the Step 7 confirmation for headless/scheduled runs; when Slack auth is unavailable in a headless run, the Step 7 fallback writes the briefing to `~/.claude/skills/sync-prep/runs/<date>.md` so it is not lost.
- **Spanish for Block 1 only.** The verbal sync is Mexican Spanish (briefing §3 rule). Other sections (what others decided, conflicts, summary) are English for Raúl's reading convenience.
- **`since` default is "yesterday 00:00 local".** Works Tue-Fri. Monday runs should pass `--since` explicitly (typically the previous Friday) to catch Friday's late-day decisions. The skill does NOT auto-extend across weekends — that's a judgment call about how much context the dev wants.
- **No supersede resolution.** Sync prep shows recent posts as-is. If an entry was superseded between [since] and now, surface it anyway — the daily can discuss it. Resolution is `/cycle-context read`'s job, not this skill's.
- **Author matching by email substring.** `raul.guzman` (me) vs anything else (others). Hardcoded for Raúl. If another dev adopts this skill, they pass their own email or rename a constant — out of scope for now.
- **Stream filter for "entries naming my stream" is exact prefix match.** From C2's perspective, an entry that lists `C2`, `C1-C4`, or `C*` under Impacto fires. Entries that mention only `A*`, `B*`, or `D*` do not — they're cross-stream but irrelevant to me today.
- **Graceful fail-loud when artifacts are absent.** No Decisions Log = no point running. Unlike `/cycle-context`, this skill does NOT no-op silently — there's nothing useful to emit, so tell the user the cycle has no log and stop.
- **Cycle-internal only.** This skill is purpose-built for Shape-Up cycles with a Decisions Log and a pinned daily sync. Not a generic standup helper — for that, use `slack:standup`.
