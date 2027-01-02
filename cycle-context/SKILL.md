---
name: cycle-context
description: Load cycle context (briefing + Decisions Log) for a Linear ticket, or post a new decision to the cycle's Decisions Log. Use before implementing any sub-issue of a Shape-Up cycle, or when a cross-stream decision emerges during work.
disable-model-invocation: false
allowed-tools: Bash, Read, AskUserQuestion, mcp__linear-server__get_issue, mcp__linear-server__list_issues, mcp__linear-server__list_comments, mcp__linear-server__get_document, mcp__linear-server__list_documents, mcp__linear-server__save_comment, mcp__linear-server__save_document, mcp__linear-server__save_issue
---

Load the cycle-level context for a Linear ticket — the mandatory pre-read briefing (cycle-scoped agent instructions + non-negotiable rules) and the Decisions Log (append-only history of cross-stream decisions). Or post a new decision to the cycle's Decisions Log.

The briefing is the **spec** (PM-owned, edited in place). The Decisions Log is the **delta stream** (dev-owned, reply-appended). Both must be loaded before implementing any sub-issue of a cycle that has them. Decisions taken during work that affect other streams MUST be posted to the log — undocumented decisions are assumed not agreed.

## Arguments

Free-form. The skill parses two things from the args:

- **Mode**: `post` triggers post mode; anything else (including empty) is read mode.
- **Ticket ID** matching `/[A-Za-z]{2,5}-\d+/` (case-insensitive; canonicalize to uppercase when calling Linear MCP). Examples: `RET-1230`, `ret-1230`. If absent from args, infer from the current git branch the same way (`raulguzman/ret-1216-...` → `RET-1216`). If still unresolved, ask via `AskUserQuestion`.

Examples:
- `/cycle-context` — read mode, infer ticket from branch
- `/cycle-context RET-1230` — read mode, explicit ticket
- `/cycle-context post` — post mode, infer ticket from branch
- `/cycle-context post RET-1230` — post mode, explicit ticket

## Read mode

### Step 1: Resolve the ticket and the cycle parent

1. Extract the ticket ID from args or branch. Fail loud if unresolved.
2. Fetch the ticket via `mcp__linear-server__get_issue`.
3. Identify the cycle parent:
   - If the ticket has a `parentId`, the parent is the cycle.
   - If not, **before** treating the ticket as its own cycle, check **project membership**: a ticket can belong to a Shape-Up cycle via its `project` without having a parent (common for post-rollout bugs filed straight into the cycle's project). When the ticket has a `projectId`, list the project's issues (`list_issues` filtered by `project`) and look for the cycle epic — the issue that owns the briefing (title `/📖|lectura obligada|briefing del cycle/i`) or the `📋 Decisions Log` pinned comment, or whose sub-issues are the streams (A1/B5/C2…). If found, treat that epic as the cycle parent. (Real case: RET-1418 had no parent yet belonged to the "Lead Agent Paywall MVP · Cycle 1" project whose epic is RET-1216; parent-only resolution would have silently skipped the briefing.)
   - Only if there is neither a `parentId` nor a project-cycle epic is the ticket treated as its own cycle.
4. Fetch the cycle parent (if different from the ticket) to get title and description.

### Step 2: Locate the briefing sub-issue

1. List sub-issues of the cycle parent via `mcp__linear-server__list_issues` filtered by `parentId`.
2. Find the briefing: title matches `/📖|lectura obligada|briefing del cycle/i`.
3. Outcomes:
   - **Zero matches**: no briefing for this cycle. Continue without it (graceful skip).
   - **One match**: that is the briefing.
   - **Multiple matches**: stop and ask via `AskUserQuestion` which one is the canonical briefing.
4. Fetch the briefing issue via `mcp__linear-server__get_issue` to get its full description and `updatedAt`.

### Step 3: Locate the Decisions Log

1. List comments on the cycle parent via `mcp__linear-server__list_comments`.
2. Find the pinned log: top-level comment (`parentId: null`) whose body starts with `## 📋 Decisions Log` or contains the marker `📋 Decisions Log`.
3. Outcomes:
   - **Zero matches**: no log for this cycle. Continue without it (graceful skip).
   - **One match**: that is the log. Collect the comment's `id`, body, and all replies (`parentId == <log comment id>`).
4. Order replies oldest → newest.

### Step 3.5: Fetch sub-issue ADRs

When the resolved ticket is a sub-issue (i.e., distinct from the cycle parent), the developer's own technical decisions for that piece of work live as **top-level comments on the sub-issue itself**, separate from the cross-stream Decisions Log on the cycle parent. Per briefing §"Linear es el lugar correcto":

- **Sub-issue comments** = own ADRs, tradeoffs, approach reasoning, links to code (audience: future-self and PR reviewers).
- **Cycle Decisions Log** = decisions affecting other streams (audience: A/B/C/D devs working in parallel).

The two surfaces are non-overlapping by convention — cross-stream decisions get posted to the cycle log; own-work ADRs to the sub-issue. The skill surfaces both so the orchestrator sees the full decision history relevant to the current piece.

Steps:

1. If the resolved ticket is the cycle parent itself, skip this step (no sub-issue context to fetch).
2. Otherwise, list comments on the sub-issue via `mcp__linear-server__list_comments` (`issueId = <sub-issue id>`).
3. Filter out any comment that is a reply (`parentId != null`) — those are reply threads on individual comments, not standalone ADRs. Keep top-level comments.
4. Order oldest → newest.

### Step 3.6: Fetch Architecture Center docs (SADs/ADRs)

Cycles may carry architecture decisions that live in the **Architecture Center** (Linear team ARC) rather than in the Decisions Log — the log then holds only a pointer entry, and the briefing's reading-order table (§2) lists the SAD/ADR documents. The briefing is the index; do NOT search the ARC corpus by keyword.

Steps:

1. Scan the loaded briefing description for Linear document links (`linear.app/leadsales/document/...`) whose link text or surrounding row matches `/ADR|SAD|Solution (Architecture )?Design|RFC/i`. Typically these sit in the §2 reading table.
2. For each match, fetch via `mcp__linear-server__get_document` and extract from the doc's metadata block: title, `Estado` (Draft / En revisión / Aprobado — field may appear as `Estado` or `Status`), author, date, the decision one-liner (the `## Title` section or first paragraph), and `Supersede a` (if present).
3. Do NOT pull full SAD bodies into the emission — they are long. Emit the compact card per doc; the orchestrator fetches the full document on demand when the piece of work touches it.
4. Zero matches is the common case — graceful skip.

### Step 4: Emit the context block

Emit a single structured markdown block back to the orchestrator. Sections, in order:

```
## Cycle context · <Cycle title>

- **Cycle:** <RET-XXXX> · **Briefing:** <RET-YYYY> (updated <YYYY-MM-DD>) · **Log:** N entries (latest <YYYY-MM-DD>)
- **Current ticket:** <RET-ZZZZ> · **Stream:** <A1/B5/C2/...> (inferred from sub-issue title prefix)

### Briefing (verbatim · RET-YYYY)

<full briefing description, unmodified>

### Cycle Decisions Log (RET-XXXX · cross-stream)

#### [YYYY-MM-DD HH:MM author] <one-line summary lifted from "Decisión:" sentence>

<full entry body>

---

#### [...next entry...]

### Sub-issue ADRs (RET-YYYY · own-work history)

*Only emitted if the resolved ticket is a sub-issue and it has any top-level comments.*

#### [YYYY-MM-DD HH:MM author] <one-line summary>

<full comment body>

---

### Architecture context (ARC · SADs/ADRs)

*Only emitted if Step 3.6 found linked Architecture Center docs.*

- **<ADR-NNN / SAD — title>** · Estado: <Aprobado|En revisión|Draft> · <author, date> · <decision one-liner> · <supersedes X / superseded by Y, if any> · <doc URL>
- ...

> Aprobado = hard constraint, same rank as briefing §3. Draft / En revisión = proposal — do NOT code against it without explicit owner waiver.

### Supersede notes

- <entry from YYYY-MM-DD>: supersedes <prior entry from YYYY-MM-DD>. Active binding: <current rule>.
- ...
```

Rules for the emission:

- **Briefing is verbatim.** Do NOT summarize §3 rules or §7 anti-patterns. They're agent instructions that must reach the calling context unmodified.
- **Log entries are verbatim.** Do NOT summarize. Truncating a "Impacto por stream" list loses constraints.
- **Supersede notes are derived.** Detect in two passes, strong signal first:
  1. **Explicit header**: an entry whose body starts with `⚠️ SUPERSEDED` (or `⚠ SUPERSEDED` / `**SUPERSEDED**`) is definitively retired. Treat as canonical regardless of other content — the author manually edited the entry to mark it dead. Read the header text for the pointer to the replacement entry.
  2. **Keyword scan**: in entries without an explicit header, scan the body for `Supersede`, `supersede`, `CANCELADA`, `revierte`, `recortado`, `reemplaza`, `OBSOLET`. When found, infer the supersede target from the entry text (typically the prior entry on the same topic).

  Surface findings as a "current binding" line per topic so the orchestrator does not have to re-derive trivial cases. When the explicit header and keyword scan disagree (e.g., an entry marked `⚠️ SUPERSEDED` whose body still says "supersede the prior X"), trust the header — it's the latest manual signal.
- **Stream inference**: parse the current ticket's title prefix (`A1`, `B5`, `C2`, etc.) and stamp it in the header so downstream reasoning can filter log entries by stream.

### Step 5: Hand off

Before returning, report a brief chat-side summary (English) to the user:

> Loaded cycle context for `<cycle ticket>`. Briefing: `<briefing ticket>` (last updated <date>). Decisions Log: N entries, latest <date>. Active supersedes: <count>. ARC docs: <count> (<n> aprobados). Full context block emitted above.

## Post mode

The default destination is the **sub-issue** (own-work ADR). The skill then auto-classifies the decision against the cycle's cross-stream criterion and, if matched, suggests cross-posting to the Cycle Decisions Log. The developer can confirm, override, or skip.

### Step 1: Resolve targets

Same as read mode Steps 1–3, capturing four IDs:

- `subIssueId` — the current ticket (the developer's sub-issue, or the cycle parent if working on it directly).
- `cycleParentId` — the cycle ticket. Equal to `subIssueId` when working on the cycle parent directly.
- `logCommentId` — the pinned `📋 Decisions Log` top-level comment, if present.
- `stream` — inferred from sub-issue title prefix (`A1` / `B5` / `C2` / etc.), or `None` for the cycle parent.

If `cycleParentId == subIssueId` (no sub-issue exists), the only valid destination is the cycle log; skip the auto-classifier and go straight to Step 5 with `Cycle log` selected. If no `logCommentId` exists either, fail loud — there is nowhere to post.

### Step 2: Draft the decision from session context

Draft these three from the session and show them in chat for correction. Do not use `AskUserQuestion` for them — it offers options, not text fields:

1. **Decision (one line)** — the `Decisión` sentence.
2. **Context / why** — what made the prior assumption wrong, or what tradeoff was evaluated.
3. **Sub-issue this decision belongs to** — the current ticket unless the session says otherwise.

When the session gives no basis for the decision line, ask for it in prose. A decision the skill invents is worse than a question.

Do NOT settle the destination yet. The default is the sub-issue ADR; the classifier in Step 3 decides whether to also offer the cycle log. The rule here is about what `AskUserQuestion` is for, not a list of the only places it may appear: never use it as a multi-field form for drafted prose. Its other uses in this skill stay as they are — cross-post (Step 5), ARC routing (Step 5.5), the final confirmation (Step 7), the escalation question in the never-re-open convention and read mode's canonical-briefing question are all discrete choices, and read mode's unresolved-ticket question asks for one short value the user types through the automatic "Other" escape, which is what that escape is for.

### Step 3: Auto-classify against the cross-stream criterion

The cross-stream criterion is read from the artifacts read mode loaded, never from this file: the Decisions Log header on the resolved cycle parent, briefing §3 (non-negotiable rules), briefing §"Linear es el lugar correcto", and briefing §5 (escalation rules).

Examine the user's `Decision` + `Context` text. Flag the decision as cross-stream if **any** of the following triggers fire:

| Trigger | Signal |
|---|---|
| **Schema / event** | Mentions DB schema, table, column, migration, RabbitMQ event, routing key, exchange, queue binding, event payload, message shape |
| **Contract / API** | Mentions HTTP endpoint shape, request/response payload, public function/method signature, cross-service interface |
| **Convention / naming** | Establishes or changes a naming convention, prefix, key format, or shared identifier — a plan or price key, an event property name, a header name |
| **Fallback / default** | Establishes a default value, error path, retry policy, or rollback behavior other consumers rely on |
| **Scope cut / cancellation** | Removes work from cycle scope; cancels a sub-issue; defers something previously committed |
| **Different-stream reference** | Text references a sub-issue code whose **first letter** (stream letter) differs from the current ticket's stream — any other stream letter fires, same-letter siblings do not. For dev-name matching, read the stream-to-owner map from the loaded briefing: a dev-name mention fires only when that dev's stream differs from the current one, and a name the briefing marks as a cross-cutting reviewer fires regardless of stream. When the briefing carries no owner map, the dev-name half does not fire and the stream-letter half still does. |
| **Briefing §3 rule** | Touches any rule listed in the briefing's non-negotiable section (§3), as loaded in read mode |
| **Supersede** | Explicitly overrides a prior entry in the cycle log or briefing |
| **ADR-sized (Architecture Center)** | Architectural blast radius: introduces a new service, changes a cross-service contract, moves data ownership between services, or establishes a pattern that outlives the cycle. This trigger routes to the **Architecture Center** (Step 5.5), not just the cycle log — the log gets only a pointer entry. |

When at least one trigger fires, record the **shortest verbatim phrase** from the decision/context that fired it (for example, a phrase naming a new RabbitMQ event fires *Schema / event*). This becomes the rationale shown in Step 5.

### Step 4: Draft the sub-issue ADR

Format:

```
[YYYY-MM-DD HH:MM Raúl + Claude] Decisión (<RET-XXXX>): <one-line summary>.

Contexto: <why>.

<optional expanded body if the orchestrator has additional context worth surfacing>
```

Rules:

- **Spanish only.** Match the existing log's language even if the chat is in English.
- **Date and time** from `date +"%Y-%m-%d %H:%M"` (local, 24-hour). Always include both.
- **Author**: `Raúl + Claude` (with accent, plus the Claude co-author marker).
- **Cite the source ticket** in the `Decisión` line as `(<RET-XXXX>)`.
- **No `Impacto por stream` section.** This entry's audience is the sub-issue itself and PR reviewers; cross-stream impact belongs in the cycle log entry if Step 5 confirms cross-post.
- **No emdashes**, no voseo, Mexican Spanish (briefing §3).

### Step 5: Offer cross-post when classifier fired

If Step 3 surfaced at least one trigger, ask via `AskUserQuestion`:

> This decision looks cross-stream — trigger: **<trigger name>** ("<verbatim phrase>"). Per briefing §"Decisions Log", decisions affecting other streams must also be posted to the Cycle Decisions Log on the resolved cycle parent. Cross-post?
>
> - **Yes, also post to cycle log** (recommended when the trigger is *Schema*, *Contract*, *Convention*, *Fallback*, *Scope cut*, *Briefing §3 rule*, or *Supersede*).
> - **No, sub-issue only** — keep this as own-work context. *Use when the cross-stream mention is incidental (e.g., the decision references another stream but does not change anything for them).*
> - **Cancel** — abort all posts.

If user says **Yes**, do NOT open a second `AskUserQuestion` — the stream set is larger than the two-to-four options a question admits. Derive both fields and put them in the Step 7 review card for correction in prose:

1. **Affected streams** — every stream whose sub-issue code, owner, or owned contract appears in the decision or context text, plus the current stream.
2. **Per-stream impact** — one concrete line per affected stream.

Raúl corrects the list or adds streams in chat before confirming at Step 7.

If user says **No**, proceed with sub-issue ADR only.

If no triggers fired in Step 3, skip this step — the developer can still opt in manually by editing the destination at Step 6, but the skill does not prompt.

### Step 5.5: Route to the Architecture Center (only when the ADR-sized trigger fired)

When Step 3 fired **ADR-sized (Architecture Center)**, the decision's SoT belongs in an ARC document, not in the cycle log. Ask via `AskUserQuestion`:

> This decision has architectural blast radius — trigger: **ADR-sized** ("<verbatim phrase>"). Per the team's routing rule, it should live as a SAD/ADR in the Architecture Center (team ARC), with only a pointer entry in the cycle log. Route to ARC?
>
> - **Yes, draft the ARC doc** (recommended)
> - **No, cycle log only** — *use when the architectural read is wrong or the decision is genuinely cycle-internal.*
> - **Cancel**

On **Yes**:

1. **Pick the document type**: ADR (a single decision with alternatives + consequences) vs SAD (a solution's architecture: components, flows, contracts). A decision extracted from a solution usually wants ADR; a new subsystem wants SAD + companion ADR(s).
2. **Fetch the template**: `list_documents(teamId = <ARC team id>)`, find the blank template (title `Solution Architecture Design` for SADs; for ADRs, mirror the metadata-table format of the latest `ADR-NNN —` doc). Fetch via `get_document` and fill it — never draft free-form.
3. **Numbering**: list existing `ADR-NNN` docs and propose the next number, BUT surface the known collision risk (the ARC corpus has duplicate ADR-001s; global numbering is not yet settled). Ask the user to confirm the number.
4. **Language and format**: Spanish, metadata table (Autor / Fecha / Estado: Draft / Label / Supersede a / Companion), matching the existing ARC docs.
5. **Create, after explicit confirmation of the full draft in chat** (same never-post-without-confirmation rule as Step 7):
   - `save_document` with `team: ARC`, the filled template as content.
   - `save_issue` in team ARC: title `Revisión — <doc title>`, description linking the doc; the review/approval state lives on this issue (per the ARC process doc).
   - Post the **pointer entry** to the cycle Decisions Log (Step 6 format): `Decisión` one-liner + `Contexto` + `Impacto por stream`, with the ADR/SAD URL as the SoT reference. Do NOT duplicate the ADR's body into the log.
6. The sub-issue ADR from Step 4 still gets posted (own-work record), also pointer-style.

The drafted doc starts as `Estado: Draft`. Remind the user: per the briefing, nobody codes against it until the Revisión issue approves it (or the owner explicitly waives).

### Step 6: Draft the cycle log entry (only when cross-post confirmed)

Format extends the sub-issue ADR with stream context and per-stream impact:

```
[YYYY-MM-DD HH:MM Raúl + Claude] Decisión (<stream> / <RET-XXXX>): <one-line summary>.

Contexto: <why>.

Impacto por stream:
- <stream> (<RET-XXXX>): <concrete change required>.
- <stream> (<RET-XXXX>): <concrete change required>.
- ...
```

Same Spanish/format/author rules as the sub-issue draft.

### Step 7: Show the review card, then confirm

Emit two parts, in this order.

**Part 1 — the review card.** English, plain prose, no markdown headers. One line per field:

- **Decision:** the `Decisión` one-liner, verbatim from the draft.
- **Why:** the `Contexto`, condensed to one line.
- **Posts to:** every confirmed destination — the sub-issue, the cycle log, the ARC doc. On the path where no sub-issue exists and the cycle log is the only valid destination, that line names the cycle log alone.
- **Streams affected:** one line per stream, each impact note verbatim from the draft. Omit this line when there is no cycle-log draft, since only that draft carries per-stream impact.
- **Trigger:** the trigger name and the verbatim phrase that fired it. Omit this line when no trigger fired.

**Part 2 — the payload.** Each draft in its own fenced block, headed by its destination, exactly as it will be posted: Spanish, timestamp tag, author marker, full body. Nothing in the payload is shortened for display.

What the card may compress: the timestamp tag, the `Raúl + Claude` marker, markdown scaffolding, and the `Contexto` prose. What it must show verbatim: the `Decisión` line and every `Impacto por stream` line. Anything the card paraphrases still appears in full in Part 2.

Then ask via `AskUserQuestion`:

- **Post both** (or **Post** if only sub-issue).
- **Edit** — return to Step 2 with the current drafts as the starting point.
- **Cancel** — abort.

Never post without explicit confirmation.

### Step 8: Post

For the sub-issue ADR, call `mcp__linear-server__save_comment` with:
- `issueId`: `subIssueId`
- `parentId`: *(omit — top-level comment, not a reply)*
- `body`: the approved sub-issue draft

For the cycle log entry (when confirmed), call `mcp__linear-server__save_comment` with:
- `issueId`: `cycleParentId`
- `parentId`: `logCommentId`
- `body`: the approved cycle log draft

Verify each call returns a comment ID. Report both URLs in chat.

## Conventions to preserve

- **Destinations are scoped, never mixed by accident.** Per briefing §"Linear es el lugar correcto":
  - **Sub-issue comments** = own ADRs, tradeoffs, approach reasoning. Default destination of `post` mode.
  - **Cycle Decisions Log** (pinned comment on cycle parent) = decisions affecting other streams. Opt-in via Step 5 classifier nudge, never the default.
  - **Architecture Center (team ARC)** = decisions with architectural blast radius, as SAD/ADR documents with a paired `Revisión` issue carrying approval state. The cycle log holds only a pointer entry; the ADR is the decision's SoT. Step 5.5 handles this destination; never duplicate ADR content into the log.
  - **Sub-issue attachments** = short diagrams or schemas that do not merit ARC. Out of scope for this skill; do them manually via the Linear UI or `prepare_attachment_upload`.
  - **Code + commits** = tactical why. Out of scope for this skill; `/commit` handles commit messages.
- **Sub-issue is the default; cycle log is opt-in.** The classifier in Step 3 surfaces evidence; the developer confirms with informed consent. Never auto-post to the cycle log without the explicit Step 5 confirmation.
- **Cross-stream classifier triggers come from the cycle's own rules**, not the skill author's opinion. Source: the Decisions Log header on the resolved cycle parent (schema / contract / convention / fallback / scope cut) + briefing §3 (non-negotiable rules) + §5 (escalation rules). When the cycle has no briefing or no log, the classifier is skipped — no cycle context, no cross-stream criterion.
- **Briefing is read-only from this skill.** Only its owner — the PM named in the briefing — edits it. The skill never proposes briefing edits.
- **Spanish in Linear, English with the user.** All posted comments are Spanish. All chat-side summaries with Raúl are English.
- **Time is always included** in the entry tag (`HH:MM`, 24-hour, local). The parent comment spec mandates it; most existing entries skip it — match the spec, not the prior practice.
- **Author is always `Raúl + Claude`** for entries posted via this skill. The `+ Claude` co-author marker is non-optional (parent comment convention for AI-assisted decisions).
- **One decision per post.** If multiple decisions emerged in a session, post them as separate runs of `post` mode — each gets its own Decisión / Contexto block.
- **Never re-open a closed decision unilaterally.** If the read output surfaces a decision that contradicts the planned approach, raise it via `AskUserQuestion` and let Raúl decide whether to escalate — to the briefing's owner, or at the cycle's sync — or adapt the approach. The briefing's own §3 rule against re-opening closed Decisions Log entries without new data is what applies.
- **Graceful no-op when artifacts are absent.** A ticket without a parent, without a briefing sub-issue, or without a Decisions Log comment is the common case for non-cycle work. Skip the missing artifact silently; only the present ones are emitted.
