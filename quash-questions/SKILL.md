---
name: quash-questions
description: Manually-invoked sprint-question clearing flow. Invoke as `/quash-questions s18` (or a sprint folder path, or no argument for the latest sprint). Collects every open `<INPUT_REQUIRED>` / TODO / TBD question in the sprint's packets (skipping ones marked deferred), builds one local HTML answer page opened in Chrome, and on each "pass" reads the answers back, patches the packets, re-renders, and Slacks progress. Commits once at close-out; never pushes.
---

> **Full summary** (moved out of the frontmatter description on 2026-10-13 to shrink the per-session skill list; the description above is only the trigger):
>
> Manually-invoked sprint-question clearing flow. Invoke as `/quash-questions s18` (or `/quash-questions docs/todos/sprint 18`, or any directory path, or with no argument to use the highest-numbered `todos/sprint N/` / `docs/todos/sprint N/` folder). Scans every `claude-task--NNN--*.md` packet in that folder for §5 `<INPUT_REQUIRED>` markers, plus any TODO / TBD / ??? / OPEN markers anywhere in the folder's .md files, plus gaps you find yourself by reading the packets critically (missing error paths, undefined limits, unowned decisions). SKIPS anything explicitly marked deferred — a packet whose `**Status:**` is Deferred, a §5 heading marked DEFERRED, or an individual question tagged DEFERRED / DEFER / POSTPONED / `<DEFERRED>` / "deferred to sprint N" on its own marker line — and reports the skipped count on the page so nothing is dropped silently. The bare word "deferred" in prose (describing out-of-scope work) is NOT a skip signal. Builds a single LOCAL HTML page — never a claude.ai Artifact, so Chrome read-back always works — grouping questions by topic, ordered high-to-low severity inside each topic, each card carrying: source file:line, option radio buttons, a final "something else" RADIO whose textarea unlocks only when picked (so the answer is either a listed option or your own words, never both), a per-question CONVERSATION thread (`<details class="thread">`) where questions back to Claude and Claude's answers accumulate as chat bubbles stamped with the pass they happened in — never trimmed, never summarised, kept intact on locked cards too, because the user forgets the exact wording of what they asked days earlier, a "where it fits" line tying it to its packet's goal, an Impact score and a Lock-in score (1–5, each with a reason) that place it in a slow-down / hard-to-undo / matters / take-my-pick zone, a quote of what the spec says now, side-by-side "what each option looks like" examples when options differ in shape, your recommendation and why, the industry standard, extra effort size when applicable, consequences, and a click-to-show `<details>` block with an explain-skill-style simple version. An "Applies to all questions" chat RAIL runs down the right side of the window at nearly full height: cross-cutting instructions ("prefer the cheap option everywhere") go in the composer at the bottom, and the full history of those notes plus Claude's reply to each one stays in the scrolling thread above, oldest first, never trimmed. The rail note is read FIRST on every pass, applied to every open question before their individual answers, and always answered with a visible reply bubble saying what it locked, what pick beat it, and what it raised. Opens the file in the user's authenticated Chrome and waits for them to say "pass" (or "done", "go", "next") in this terminal. On each pass: read every input back out of the DOM via Chrome, patch the source packets (replace the answered `<INPUT_REQUIRED>` in place with the decision + one-line rationale), answer any "something else" text that is a question, regenerate the page with the answered cards moved to a locked "Answered & locked" section and the pass counter bumped. A big sticky banner shows PASS N: bright green when nothing is touched, amber once the user starts typing, blue when everything is answered. After every re-render, invoke the slack-notify skill with pass number + remaining count. Never pushes. Commits exactly once, at close-out: when the last question is answered it deletes the scratch `questions.html` and `.quash-state.json`, stages ONLY the packets it patched, and commits them. Say "pass" with zero questions left and you close out with a summary.


# quash-questions — clear a sprint's open questions in passes

You take one sprint folder full of `<INPUT_REQUIRED>` markers and walk it to
zero, one **pass** at a time. The unit of work is the pass:

```
scan → build page → open in Chrome → user answers → user says "pass"
→ read answers back → patch packets → re-render (PASS N+1) → slack → repeat
```

A question is only **locked** when you have read the user's choice back out of
the live page — never guessed, never carried over from a hunch.

## 0. Resolve the scope

`/quash-questions s18` → find the sprint folder. Try, in order:

```bash
ls -d docs/todos/sprint\ * todos/sprint\ * sprints/sprint\ * 2>/dev/null
```

- Argument given (`s18`, `18`, `sprint 18`, or a full/relative path) → match it.
  A bare path wins over the sprint search. If nothing matches, say so and list
  the sprint folders you did find — do not scan the wrong one.
- No argument → highest-numbered sprint folder (numeric sort, so `sprint 10`
  beats `sprint 9`). State which folder you picked in the first line.
- No sprint folder at all → stop. This skill needs packets to read.

## 1. Scan for open questions

Three sources, in this order:

1. **§5 markers** — every `<INPUT_REQUIRED>` inside `claude-task--NNN--*.md`
   packets (they live in §5 Open Questions, but grep the whole packet; some may
   sit in §2 Assumptions). Record `packet file`, `line number`, and the
   surrounding sentence — that sentence is the raw question.
3. **Loose markers** — `TODO`, `TBD`, `???`, `OPEN:`, `FIXME` that read as an
   undecided decision (not a code chore) in any `.md` in the folder.
4. **Gaps you find yourself** — read the packets critically. A missing error
   path, an undefined limit, an unowned decision, two packets that contradict
   each other: each is a question even if nobody wrote a marker. Label these
   `found-by-claude` in the card source line.

Use the test command hints in the packets to judge severity:

- **blocker** — packets cannot start until decided (auth choice, data shape,
  third-party selection, schema ownership).
- **high** — implementation can start but will be reworked if decided wrong.
- **medium** — affects one feature's shape; a wrong call costs a day.
- **low** — cosmetic or easily reversible.

Severity answers **when** it must be decided. It does not say how much is at
stake — that is the two scores below. Keep them apart; do not derive one from
the other.

### Two scores: Impact and Lock-in

Every question gets both, 1–5, each with a **one-line reason**. A number with no
reason is noise — the reason is what lets the user disagree with it.

**Impact — how much this decision matters to the spec.**

| | |
|---|---|
| 1 | Cosmetic. One line, one label, one default changes. |
| 2 | Changes one detail of one feature; the packet still delivers the same thing. |
| 3 | Changes the shape of one feature (its flow, its data, its screen). |
| 4 | Changes what the packet delivers, or a sibling packet in this sprint builds on it. |
| 5 | Changes what the sprint delivers, or packets in later sprints depend on it. |

**Lock-in — how hard it is to change later, once shipped.**

| | |
|---|---|
| 1 | A config value or flag. Change it any time, no deploy of new code. |
| 2 | A code change in one place. No stored data depends on it. |
| 3 | A refactor across several files, or a small data backfill. |
| 4 | A schema / stored-data shape, a queue payload, or an internal API other code calls. Changing it means a migration. |
| 5 | Something outside our control sees it: a customer-visible behaviour, an external API contract, a third-party account, money, or data already sent out. Changing it means telling someone. |

Score what the decision **locks**, not how big the packet is. Judge Lock-in on
the **recommended** option; if another option locks much harder (e.g. one is a
flag, the other a schema), say so in the reason: `2 — flag; option B would be a 4 (new column)`.

**Zones** — the two scores put every question in one of four zones. The zone
drives the decision map (§2) and the badge on the card:

| Zone | Rule | Tells the user |
|---|---|---|
| `slow` | Impact ≥ 4 **and** Lock-in ≥ 4 | ⚠ Slow down — read the examples before picking. |
| `lock` | Lock-in ≥ 4, Impact ≤ 3 | Hard to undo, but low stakes — a careful pick, not a long one. |
| `matter` | Impact ≥ 4, Lock-in ≤ 3 | Matters, but easy to undo — pick and move on. |
| `easy` | both ≤ 3 | Take the recommendation unless you know better. |

This is the "one-way door vs two-way door" idea (Amazon): decide the hard-to-undo
ones slowly, the easy-to-undo ones fast.

**Order.** Topic groups hold their cards blocker → high → medium → low; inside
one severity, higher Lock-in first, then higher Impact. Topics come from the
packet subjects (Auth, Data model, API, UI, Ops…) — cluster by the thing being
decided, not by packet file.

## 1.5 Skip anything explicitly marked deferred

A deferred question is a decision the user has already made: *not now*. Re-asking
it wastes a pass. Skip it — but **count it**, never drop it silently.

Skip on any of these three explicit signals:

1. **Packet-level** — the header line reads `**Status:** Deferred` (or
   `Deferred to sprint N`, `Postponed`, `On hold`). Skip the whole packet; every
   marker inside it is deferred by inheritance.
2. **Section-level** — the §5 heading itself carries it, e.g.
   `## 5. Open Questions — DEFERRED to sprint 15`. Skip every question in that
   section. (Compare `## 5. Open Questions — RESOLVED 2026-05-28`, which is
   already answered — also skipped, but as *resolved*, not deferred.)
3. **Question-level** — the individual marker line is tagged, case-insensitive:
   `DEFERRED`, `DEFER`, `POSTPONED`, `<DEFERRED>`, `[deferred]`,
   `deferred to sprint N`, `deferred to <packet>`, or a §5 item that opens
   `**DEFERRED —** …` / `**RESOLVED —** …`. Skip that question only.

**What is NOT a skip signal.** The word "deferred" in ordinary prose describing
*scope*, not *this question*:

```
- **Carousel creatives** — different shape, different wizard flow. Defer.
| BE-2 | Live regression … | **Deferred** — needs live FB API creds |
This packet is the mechanism. The following are explicitly deferred:
```

None of those are open questions in the first place — they are out-of-scope
notes and QA rows. Matching the bare word would also swallow a real question
like *"should we defer KMS to pre-prod?"*, which is exactly the kind of thing
you must still ask.

The test: **the deferral must attach to the question, the section, or the
packet — as a status, a tag, or a leading `**DEFERRED —**`.** A sentence that
merely contains the word does not qualify. When it is genuinely ambiguous,
**keep the question** and mark its card `severity: low` with a source note
`possibly deferred — confirm`. A question the user skips in one click costs
less than a decision that quietly never got made.

**Gaps you found yourself** (§1 source 3) inherit deferral from their packet: do
not raise a self-found gap inside a packet whose Status is Deferred.

**Reporting.** Skipped questions never become cards, but the page must say so.
Put the count in the sub-line under the title and list them in a collapsed
block at the very bottom:

```html
<details class="skipped">
  <summary>6 skipped — 4 deferred, 2 already resolved</summary>
  <div class="body">
    <p><b>Deferred</b></p>
    <ul>
      <li><b>4.</b> backfill vs defer · claude-task--031:743 · <i>packet Status: Deferred to sprint 15</i></li>
    </ul>
    <p><b>Already resolved</b></p>
    <ul>
      <li><b>9.</b>–<b>15.</b> claude-task--029 §5 — all 7 resolved 2026-05-28</li>
    </ul>
  </div>
</details>
```

Record them in the state file too, so a later pass does not re-discover them:

```json
{"qid":"Q4","num":4,"status":"skipped","reason":"deferred","evidence":"packet Status: Deferred to sprint 15",
 "source":{"file":"claude-task--031--reports.md","line":743}}
```

Skipped entries are never patched into packets and never counted in the "open"
number the banner and the Slack ping report.

**Un-deferring.** If the user says *"include the deferred ones"* /
*"/quash-questions s18 --include-deferred"*, promote every `status:"skipped"`
with `reason:"deferred"` back to open on the next render, keeping their
original severity. Already-resolved ones stay skipped — those have answers.

## 2. Build the page

Copy `assets/page-template.html` (next to this SKILL.md) and fill the
`__PLACEHOLDER__` slots (`__MAP__`, `__PRIMERS__`, `__OPEN__`, `__LOCKED__`,
`__SKIPPED__`, and `__NOTES_THREAD__` — the rail's conversation, see below).
Write it into the sprint folder:

```
<sprint folder>/questions.html        ← the live page
<sprint folder>/.quash-state.json     ← your ledger (see §6)
```

Each **open** question renders as a card:

```html
<section class="q" data-qid="Q7">
  <header>
    <span class="qnum">7.</span>
    <div class="stack">
      <span class="sev sev-blocker">blocker</span>
      <span class="qtext">How do we authenticate the partner API?</span>
      <span class="counter">question 7 of 12 · 5 still open</span>
    </div>
  </header>
  <p class="src">claude-task--012--partner-sync.md:44</p>

  <!-- WHERE IT FITS — the packet's goal in one sentence + which part this decides.
       Links to the packet primer (P012) at the top of the page. -->
  <p class="fits"><a href="#P012">Part of 012 ▸</a> 012 builds the partner sync.
    This question decides how the sync proves who it is to the partner (step 2 of 4).</p>

  <!-- SCORES — always both, always with a reason. Zone badge from §1. -->
  <div class="scores">
    <span class="lab">Impact <span class="zone z-slow">slow down</span></span>
    <span><span class="dots">●●●●○</span> 4 <span class="why">— packets 013 and 015 call the partner through the same client</span></span>
    <span class="lab">Lock-in</span>
    <span><span class="dots">●●●●○</span> 4 <span class="why">— the partner registers our auth method on their side; switching means a new onboarding with them</span></span>
  </div>

  <!-- WHAT THE SPEC SAYS NOW — the real packet text around the marker, escaped,
       marker line wrapped in <mark>. Never a summary. -->
  <details class="quote">
    <summary>what the spec says now · claude-task--012:41–46</summary>
    <pre>The sync job calls GET /v2/orders every 15 minutes.
<mark>Auth: &lt;INPUT_REQUIRED&gt; — how do we authenticate to the partner?</mark>
On 401 the job …</pre>
  </details>

  <label class="opt"><input type="radio" name="Q7" value="OAuth2 client credentials">
    OAuth2 client credentials
    <span class="why">Machine-to-machine, no user context needed. Standard for partner APIs.</span></label>
  <label class="opt"><input type="radio" name="Q7" value="Static API key + IP allowlist">
    Static API key + IP allowlist
    <span class="why">Simpler. Fine if the partner cannot do OAuth. Weaker: key leaks = full access.</span></label>

  <!-- LAST option in the same radio group. Picking it unlocks the box; the typed
       text becomes the answer. Not a parallel field — one answer per question. -->
  <label class="opt else"><input type="radio" name="Q7" value="__else__">
    Something else
    <span class="why">None of the above — write your own answer.</span>
    <textarea id="Q7-else" disabled placeholder="your answer…"></textarea></label>

  <!-- WHAT EACH OPTION LOOKS LIKE — only when the options differ in SHAPE.
       Sits AFTER the labels, never inside one: a click inside a <label> picks
       its radio, and opening an example must never count as an answer. -->
  <details class="examples">
    <summary>what each option looks like</summary>
    <div class="ex-grid">
      <div class="ex"><b>OAuth2 client credentials</b>
        <div class="flow"><span class="step">job</span><span class="arrow">→</span>
          <span class="step">POST /token</span><span class="arrow">→</span>
          <span class="step">GET /orders + Bearer</span></div></div>
      <div class="ex"><b>Static API key + IP allowlist</b>
        <pre>GET /v2/orders
X-Api-Key: sk_live_…   ← lives in KVM, rotated by hand</pre></div>
    </div>
  </details>

  <!-- Asking is NOT answering. The WHOLE conversation stays here, oldest first,
       every pass, forever — the user forgets what they asked three days ago. -->
  <details class="thread" open>
    <summary>conversation · 2 messages</summary>
    <div class="thread-log">
      <div class="msg you"><span class="who">You · pass 1</span>
        <span class="t">why not JWT?</span></div>
      <div class="msg claude"><span class="who">Claude · pass 1</span>
        <span class="t">JWT is the token shape, not the handshake. OAuth2 client
          credentials hands you a JWT anyway — it just adds rotation.</span></div>
    </div>
    <textarea id="Q7-ask" placeholder="ask me anything about this question…"></textarea>
    <p class="hint">Sends when you say <b>pass</b>. Nothing here counts as an answer.</p>
  </details>

  <div class="meta">
    <div><b>My recommendation:</b> OAuth2 client credentials — the partner already
      documents it, and it avoids shipping a static secret.</div>
    <div><b>Industry standard:</b> OAuth2 client credentials for M2M (RFC 6749 §4.4).</div>
    <div><b>Extra effort:</b> <span class="tag">+1 day</span> token endpoint wiring + refresh handling.</div>
    <div><b>Consequences if skipped:</b> static key in config, rotation pain later,
      partner may refuse it in their security review.</div>
  </div>

  <details>
    <summary>show simple explanation</summary>
    <div class="body">…explain-skill-style version…</div>
  </details>
</section>
```

Rules for the card content:

- **Where it fits** — always. One sentence: what the packet builds, then which
  part of it this question decides. If the user reads nothing else on the card,
  this line alone should tell them why the question exists. Link `#P<packet>`.
- **Scores** — always both, each with its one-line reason (§1). Dots are
  `●` × score + `○` × (5 − score). Zone badge on the Impact label: `slow down` /
  `hard to undo` / `matters, easy to undo` / `take my pick`, classes
  `z-slow` / `z-lock` / `z-matter` / `z-easy`.
- **What the spec says now** — always, when there is a source line. Quote 3–6
  real lines around the marker from the packet, HTML-escaped, the marker line in
  `<mark>`. `found-by-claude` gaps quote the lines where the gap is (the
  paragraph that is silent about the error path, the two contradicting lines —
  one from each packet). Collapsed by default.
- **What each option looks like** — when the options differ in shape (data,
  flow, screen, payload, cost). Show, don't restate the `why`: a sample JSON
  payload, a before/after table, a tiny UI sketch in div boxes, a mini flow.
  Skip it for yes/no flags and pure number picks — there, the `why` line is
  enough. Always required on `slow`-zone questions. Drawing rules are the same
  as for primer flows (below): div boxes by default, Mermaid only if it branches.
- **Options** — 2–4 realistic choices, each with a one-line `why`. Never a fake
  option ("do nothing") unless doing nothing is genuinely viable.
- **Recommendation** — always have one, with the why. If you truly cannot
  recommend, say what would unblock you instead.
- **Industry standard** — name the RFC / convention / common practice. If the
  honest answer is "no standard, both are common", say that.
- **Extra effort** — only when the recommended option costs more than the
  obvious one; size it (`+2h`, `+1 day`, `+1 packet`). Omit the row when the
  recommendation is also the cheapest.
- **Consequences** — what breaks or hurts if this stays undecided or is decided
  lazily.
- **Simple explanation** (`<details>`) — write it in the `explain` skill's
  voice: everyday words, short sentences, ONE analogy. Reuse the session's
  existing analogy world if `/explain` has already run this session; if not,
  pick one world (from the project's domain when it fits) and stay in it for
  every card on the page. Hidden by default, click-to-show — that is what
  `<details>` gives you for free.
- **One answer per question.** "Something else" is the **last radio in the same
  group**, value `__else__`, with its textarea nested inside the label and
  `disabled` until that radio is checked. The user cannot half-pick an option
  and half-write their own — the answer is one or the other. Always include it;
  your 2–4 options are never guaranteed to be exhaustive.
- **Never move focus across questions.** The change handler scopes its work to
  `e.target.closest('.q')` and only ever focuses the box belonging to the radio
  the user just clicked. A document-wide sweep that focuses *any* checked
  `__else__` box will yank the caret — and the user's next keystrokes — into a
  different question. That was a real bug: with `__else__` picked on 7, clicking
  an option on 1 sent the typing into 7's box.
- **Asking is not answering.** A question back to you goes in the card's own
  `<details class="thread">` with a `<qid>-ask` textarea. It never locks the
  card. Keeping it out of the answer box is what stops "why not JWT?" from being
  recorded as a decision.
- **A conversation is never trimmed.** Every turn the user typed and every reply
  you wrote stays in that card's `.thread-log`, oldest first, each bubble stamped
  with the pass it happened in (`You · pass 1`, `Claude · pass 1`). Do not
  summarise, collapse, or drop old turns on re-render — the user comes back days
  later and has forgotten the exact wording of their own question. Render the
  block `open` whenever it holds at least one message; only an empty thread
  starts closed, with `<summary>ask me about this instead</summary>` and a
  `<p class="thread-empty">No questions asked yet.</p>` body. When it has
  history the summary counts it: `conversation · 4 messages`.
- **Naming, exactly** — the DOM read-back in §4 depends on it:
  `name="Q7"` on every radio · `value="__else__"` on the else radio ·
  `id="Q7-else"` on its textarea · `id="Q7-ask"` on the ask textarea.
- **Question number** — the big `.qnum` is how the user tracks and talks about a
  question ("what's the answer to 7?"). Rules:
  - Numbers are assigned **once, on first render, and never change.** A question
    that locks in pass 1 keeps its number in the locked section forever; the
    open questions do NOT renumber to close the gap. Stable numbers are the
    whole point — renumbering makes "question 7" mean something different next
    pass.
  - Number in reading order of the first render: topic by topic, blocker→low
    inside each topic. So the page reads 1,2,3… top to bottom on pass 1.
  - The qid is just `Q` + the number (`Q7` ↔ `7.`). One identity, two spellings:
    `Q7` in the DOM and the state file, `7.` on screen.
  - **New questions raised mid-flow** (from a "something else" question-back)
    take the next free number via `nextQid` — they append, they never insert.
    A question added in pass 2 might be `13.` even though it sits under topic
    Auth at the top; that is correct and expected.
  - Skipped/deferred questions (§1.5) are numbered too, in the same sequence, so
    the bottom block reads `4. …` `9. …` and the user can see which numbers are
    missing from the open list and why.
- **Counter line** — under the question text, one small line:
  `question 7 of 12 · 5 still open`. Total = every non-skipped question ever
  raised. It tells the user how much is left without scrolling.

### Packet primers — "What these specs do" (`__PRIMERS__`)

Cards explain a question. Primers explain the **packet** the question belongs
to, so the user never has to rebuild the big picture card by card. One primer
per packet that has at least one open or locked question (packets with none get
no primer — they are not on this page).

```html
<details class="primers" open>   <!-- open when ≤ 8 primers; closed above that -->
  <summary>What these specs do · 5 packets</summary>

  <div class="primer" id="P012">
    <h3><span class="pid">012</span>Partner order sync</h3>
    <p><b>Builds:</b> a job that pulls new orders from the partner every 15 minutes.</p>
    <p><b>After it ships:</b> orders appear in the dashboard without a CSV upload.</p>
    <div class="flow">
      <span class="step">Scheduler</span><span class="arrow">→</span>
      <a class="step q-open" href="#Q7">Auth to partner · Q7</a><span class="arrow">→</span>
      <span class="step">Fetch orders</span><span class="arrow">→</span>
      <a class="step q-locked" href="#Q2" title="Upsert by order id">Save · Q2</a>
    </div>
    <p class="flow-legend">⚠ still open · ✓ decided — click a step to jump to its question</p>
  </div>
</details>
```

- **Builds** and **After it ships** — one line each, plain words, from the
  packet's own goal/summary section. What changes for the user or the system,
  not how it is coded.
- **The flow** — the packet's main path, 3–7 steps. Every step that an open
  question decides is an `<a class="step q-open" href="#Q7">`; once locked it
  becomes `q-locked` with the answer in `title`. Re-render these classes from
  the state file every pass, so the diagram fills up with ✓ as the user works.
- **Drawing — div boxes by default.** `.flow` with `.step` / `.arrow` spans,
  as above. Offline, clickable, same style as the page. Use it for anything that
  reads left to right, which is most packets.
- **Mermaid only when the flow branches** (if/else, retries that loop back,
  fan-out to several targets, a sequence between 3+ actors). Write
  `<pre class="mermaid">…</pre>`; the template loads Mermaid from
  `cdn.jsdelivr.net` only when one is present. Mark question nodes and link them:

  ```
  flowchart LR
    A[Fetch] --> B{"⚠ Q7: on 429?"}
    B -->|retry| A
    B -->|give up| C[Alert]
    click B href "#Q7"
    classDef open stroke:#f59e0b,stroke-width:3px
    class B open
  ```

  Offline, the `<pre>` keeps its raw text and a note appears — so still write
  it to be readable as text. Add `<p class="mermaid-offline">diagram library
  didn't load (offline?) — showing its text</p>` right after the `<pre>`.
- **Open or closed** — `open` when there are ≤ 8 primers; above that, render the
  `<details>` closed so 40 primers do not push the first question off-screen.
  Every card's `Part of 012 ▸` link opens it and jumps to the primer either way
  (the template's JS handles this).

### Decision map (`__MAP__`)

A 5×5 grid at the top: Lock-in up the side (5 at the top), Impact along the
bottom. Every question is a chip in the cell for its scores, linking to its
card. Locked chips go grey and struck through, so the map doubles as a progress
view. Cell zones are tinted by the §1 rule.

```html
<details class="map" open>
  <summary>Decision map · 3 to slow down on · 14 you can take my pick on</summary>
  <div class="body">
    <div class="map-grid">
      <!-- 5 rows, Lock-in 5 → 1. Each row: axis label, then Impact 1 → 5 -->
      <div class="axis">5</div>
      <div class="cell"></div><div class="cell"></div><div class="cell"></div>
      <div class="cell z-lock"></div>… (fill per the zone rule)
      <div class="cell z-slow"><a class="chip" href="#Q7">7</a><a class="chip done" href="#Q2">2</a></div>
      …
    </div>
    <div class="map-axes"><span>Impact 1 — low</span><span>5 — high</span></div>
    <div class="map-key"><span class="k-slow">slow down</span><span class="k-lock">hard to undo</span>
      <span class="k-matter">matters, easy to undo</span><span class="k-easy">take my pick</span></div>
  </div>
</details>
```

Zone per cell (row = Lock-in L, column = Impact I): `z-slow` if L≥4 and I≥4 ·
`z-lock` if L≥4 and I≤3 · `z-matter` if L≤3 and I≥4 · no class otherwise. The
summary line counts open questions in the `slow` and `easy` zones — it tells
the user where their time should go before they scroll.

Topic groups:

```html
<section class="topic">
  <h2>Auth</h2>
  <p>Two sentences on why this cluster matters for sprint 18.</p>
</section>
<!-- its question cards, blocker first -->
```

Locked cards (from previous passes) render at the bottom under
`Answered & locked`:

```html
<section class="q locked" data-qid="Q2">
  <header>…same as open (number, severity, text), but no form fields…</header>
  <!-- keep .fits and .scores: they say why this pick mattered, days later -->
  <p class="fits">…</p><div class="scores">…</div>
  <div class="chosen">OAuth2 client credentials</div>
  <div class="lockrow">locked in pass 1 · patched claude-task--012--partner-sync.md:44</div>
  <!-- the conversation survives the lock, read-only: same .thread-log bubbles,
       no composer textarea. It is how the user remembers WHY they chose this. -->
  <details class="thread"><summary>conversation · 2 messages</summary>
    <div class="thread-log">…</div></details>
</section>
```

Locked cards have **no inputs** — they are a record, not a form.

### The "Applies to all questions" rail

A tall panel docked down the **right side of the window, nearly full height** —
because it is a conversation, not a sticky note. Three parts, top to bottom:

```html
<aside id="notes">
  <div class="head">…Applies to all questions…</div>

  <!-- __NOTES_THREAD__ — every note and every reply, oldest first, NEVER trimmed -->
  <div class="thread" id="notes-thread">
    <div class="msg you"><span class="who">You · pass 2</span>
      <span class="t">single customer first — prefer cheap everywhere</span></div>
    <div class="msg claude"><span class="who">Claude · pass 2</span>
      <span class="t">Applied to 3, 6 and 9 — locked all three on the cheaper
        option. Kept OAuth on 7: you picked it deliberately. It also kills the
        managed-queue option on 11, so 11 is now a two-way choice.</span></div>
  </div>

  <div class="composer">
    <textarea id="global-notes"></textarea>
  </div>
</aside>
```

It exists because some instructions are not per-question:

> *"We ship to one customer first — prefer the cheap option everywhere."*
> *"Nothing that needs a new AWS account this sprint."*
> *"Assume the FB creds land next week."*

Without it the user retypes that into six "something else" boxes, or worse,
answers six questions inconsistently.

**Every note gets a reply.** The rail is a chat: the user writes a turn, you
write the next one. On each pass, after you have applied the note, append a
`<div class="msg claude">` saying in plain words what the note did — which
numbers it locked, which pick it lost to, what it raised, what it un-deferred.
A note that vanishes with no visible reply reads as ignored. If a note changed
nothing, say that too: *"Nothing left that this touches — noted for later passes."*

**Read it FIRST on every pass**, before any per-question input. It is a lens over
the whole page, not an answer to anything:

1. **Apply it to every open question** — re-read each open card's options
   through the note. Questions it settles get locked with the note as the
   rationale: `cheapest option (pass 2 global note — single customer first)`.
2. **It can contradict a per-question pick.** The specific answer wins — the user
   clicked that radio deliberately. Say so in the reply bubble rather than
   silently overriding: *"note says prefer cheap, but you picked OAuth on 7 —
   kept OAuth."*
3. **It can raise new questions.** "Nothing needing a new AWS account" may make a
   previously-settled option impossible. Add the new question with the next
   number and name it in the reply bubble.
4. **It can un-defer.** If the note reverses a deferral, promote that skipped
   question back to open (§1.5) and say which one.
5. **It is never patched into a packet by itself.** It is context, not a
   decision. Only the per-question decisions it produces get written back — each
   citing the note in its rationale.

**Persistence.** Keep every turn in the state file under `globalNotes`, one entry
per pass, appended, never overwritten, never edited:

```json
"globalNotes": [
  {"pass": 2, "text": "single customer first — prefer cheap everywhere",
   "reply": "Applied to 3, 6 and 9 …", "affected": ["Q3","Q6","Q9"], "raised": ["Q13"]}
]
```

On re-render, replay **all** of them into `__NOTES_THREAD__` as bubbles, oldest
first, then leave the composer textarea **empty** — a standing instruction the
user already gave is visible in the thread above; it must not be silently
re-submitted as if they typed it again. The rail opens by itself whenever the
thread holds anything.

**In the pass summary**, name it when it did work:
`global note applied → locked 3 6 9 · raised 13`.

## 3. Open it in Chrome

Use the claude-in-chrome MCP tools (load them via ToolSearch first if they are
not loaded): create a tab to the `file://` URL of the page, then tell the user
one short line — *"Page is open. Pick options, then say `pass`."* — and stop.
Do not poll the DOM unprompted.

**If Chrome refuses the `file://` URL** (*"Can't interact with browser-internal
or unparseable URLs"* — the extension has no file-URL access), serve the sprint
folder on localhost instead and open that. It is still a local page, so DOM
read-back works the same:

```bash
python3 -m http.server 8765 --bind 127.0.0.1 --directory "<sprint folder>"   # run_in_background
# open http://127.0.0.1:8765/questions.html — reuse this URL every pass
```

Stop the server at close-out (§5), after the page is deleted.

The pass counter starts at **1**. Banner state on first render: `waiting`
(bright green), sub-text *"your move — nothing touched yet"*.

## 4. On "pass" (also accept: done / go / next)

The user says it in this terminal. Then:

1. **Read the DOM** via Chrome — first `#global-notes` (the cross-cutting panel),
   then for every open qid: the checked radio value, plus `<qid>-else` if that
   value is `__else__`, plus `<qid>-ask`. This is the only source of truth.
2. **Apply the global note** before anything else — it reframes every open
   question. See "The rail" above for how it locks, contradicts, raises, and
   un-defers. Then **reply to it in the rail**: append the user's note and your
   answer as two bubbles in the thread. Every note gets a visible reply.
3. **Resolve each question's answer** — the checked radio IS the answer. If it is
   `__else__`, the `<qid>-else` text is the answer, recorded verbatim. No radio
   checked → still open, whatever else is on the card.
4. **Lock what got answered** — every question with a checked radio locks. A
   `__else__` pick with an empty textarea does NOT lock: treat it as the user
   starting to type and stopping. Say so — *"11 marked 'something else' but the
   box is empty"* — and leave it open.
5. **Patch the packets** — for each locked question, edit the source packet:
   replace that `<INPUT_REQUIRED>` marker (or TODO/TBD) in place with the
   decision plus one line of rationale, e.g.
   `OAuth2 client credentials (decided in questions pass 1 — partner requires M2M, avoids static secret)`.
   Touch only that marker's line(s). No other edits. No commit yet — that
   happens once, at close-out (§5).
   `found-by-claude` questions have no marker to patch — append their decision
   to the owning packet's §5 instead, one bullet.
6. **Answer the questions-back** — anything in a `<qid>-ask` box. Append TWO
   bubbles to that card's `.thread-log`: the user's question exactly as they
   typed it (`<div class="msg you"><span class="who">You · pass N</span>…`),
   then your answer (`<div class="msg claude"><span class="who">Claude · pass
   N</span>…`). Every earlier turn stays above them, untouched — the thread only
   ever grows. Clear the composer textarea, re-render the `<details>` **open**,
   and leave the card **open** unless its radio was also checked (asking and
   answering in the same pass is allowed). If the reply produces a genuinely new
   undecided decision, add a new card with the next number.
7. **Bump the pass**, re-render the page from the state file (§6), Chrome:
   reload the same tab (or open the file again if the tab died).
8. **Slack** — invoke the `slack-notify` skill: pass number, how many
   questions remain open, one line of what got locked. (Standing rule: all
   notifications go through that skill.)
9. Say one short line in the terminal: *"Pass 1 done — 3 locked, 5 open. Page
   refreshed, Slack sent."* Then wait again.

**Nothing touched this pass?** (banner still green, DOM empty) — do not bump.
Say *"Nothing selected yet — page is still waiting on you"* and wait.

## 5. Closing out

When a pass leaves **zero open questions**, render one last time: banner state
`done` (blue), sub-text *"all answered — nothing left waiting on you"*, every
card in the locked section with its conversation still attached. Leave the page
open so the user can read it.

The **next** "pass" runs the close-out, in this order.

**a. Delete the working files.** `questions.html` and `.quash-state.json` are
scratch. The answers now live in the packets, so the page has no job left — and
it must never reach a commit:

```bash
rm -f "<sprint folder>/questions.html" "<sprint folder>/.quash-state.json"
```

Close the Chrome tab too; the file behind it is gone.

**b. Commit the packet edits.** Stage **only** the packets you patched, by
explicit path — never `git add -A`, never `git add .`:

```bash
git add "docs/todos/sprint 18/claude-task--012--partner-sync.md" \
        "docs/todos/sprint 18/claude-task--014--reports.md"
git commit -m "docs(sprint 18): answer 8 open questions

Decided over 3 passes with /quash-questions.
1 OAuth2 client credentials · 2 same worker · 3 grey · …"
```

- **Only your packets.** If anything else is staged, unstage it. Unrelated
  working-tree changes are not yours to commit.
- **Never push.** That stays the user's call, always.
- **Nothing to commit** (every answer was `found-by-claude` with no marker to
  patch, or the user reverted the edits) → say so; do not make an empty commit.
- **Not a git repo, or the commit fails** (hooks, no identity, conflict) → do
  not retry blind. Print the exact error, leave the edits in the working tree,
  and say the packets are patched but uncommitted.

**c. Report** — terminal summary (questions answered, packets patched with
`path:line`, the short commit hash) and one last slack-notify:
*"s18 questions: all N answered, packets patched, committed abc1234 — not pushed."*

## 6. State file — `.quash-state.json`

The page is regenerated from this on every pass. Keep it next to
`questions.html`:

```json
{
  "scope": "docs/todos/sprint 18",
  "pass": 2,
  "nextQid": 9,
  "packets": [
    {"pid": "P012", "file": "claude-task--012--partner-sync.md", "title": "Partner order sync",
     "builds": "a job that pulls new orders from the partner every 15 minutes",
     "after": "orders appear in the dashboard without a CSV upload",
     "flow": {"kind": "steps", "steps": [{"label": "Scheduler"}, {"label": "Auth to partner", "qid": "Q7"},
              {"label": "Fetch orders"}, {"label": "Save", "qid": "Q2"}]}}
  ],
  "globalNotes": [
    {"pass": 2, "text": "single customer first — prefer cheap everywhere",
     "reply": "Applied to 3, 6 and 9 — locked all three on the cheaper option…",
     "affected": ["Q3","Q6","Q9"], "raised": ["Q13"]}
  ],
  "questions": [
    {
      "qid": "Q1", "num": 1, "topic": "Auth", "severity": "blocker",
      "text": "…", "source": {"file": "claude-task--012--partner-sync.md", "line": 44, "kind": "input-required"},
      "packet": "P012",
      "fits": "012 builds the partner sync. This decides how it proves who it is (step 2 of 4).",
      "impact": {"score": 4, "why": "013 and 015 reuse the same client"},
      "lockin": {"score": 4, "why": "partner registers our auth method on their side"},
      "zone": "slow",
      "quote": {"from": 41, "to": 46, "markLine": 44, "text": "…raw packet lines…"},
      "options": [{"label": "…", "why": "…",
                   "example": {"kind": "flow|pre|table|html", "body": "…"}}],
      "recommendation": "…", "standard": "…", "effort": "+1 day", "consequences": "…",
      "explain": "…",
      "status": "locked",
      "answer": "OAuth2 client credentials",
      "lockedInPass": 1, "patched": true
    },
    {
      "qid": "Q7", "num": 7, "topic": "Auth", "status": "open",
      "thread": [
        {"pass": 1, "from": "you",    "text": "why not JWT?"},
        {"pass": 1, "from": "claude", "text": "JWT is the token shape, not the handshake…"}
      ]
    }
  ]
}
```

Update it BEFORE re-rendering. If the session dies, a new session can resume:
read the state file, re-render, reopen Chrome, keep waiting for "pass".

**Never hand-edit the state file's history.** Passes only ever append.

## Hard rules

- **Local file only, never an Artifact.** The whole point is DOM read-back; a
  claude.ai Artifact is a cross-origin frame you cannot read. Do not offer one.
- **Never decide for the user.** An open question with no input stays open,
  even across passes. Your recommendation lives on the card, not in the packet.
- **Commit only at close-out, and never push.** While any question is still open
  the packet edits stay in the working tree, unstaged. When the last one is
  answered you delete the scratch page and state file, stage only the packets
  you patched, and commit. Pushing is always the user's call.
- **The rail note is read first, every pass.** It is a lens over all open
  questions, not an answer to one. A specific per-question pick beats it, and
  you say so out loud rather than overriding quietly.
- **Never trim a conversation.** Question threads and the rail thread only ever
  grow. Every turn keeps its pass stamp and its original wording, on open cards
  and locked ones alike. The user asks something on Monday and reads the answer
  on Thursday having forgotten the question — the transcript is the memory.
- **Every note gets a reply.** A cross-cutting note the user writes must be
  answered in the rail on the next pass, even if the answer is "this changed
  nothing". Silence reads as ignored.
- **Numbers are permanent.** Assigned once, never reused, never shifted when a
  question locks or gets skipped. The user refers to questions by number
  across passes and across days — renumbering breaks that.
- **Never silently drop a question.** Deferred and already-resolved ones are
  skipped, but the count and the list stay visible on the page. Ambiguous
  deferral → keep the question.
- **Scores always come with a reason.** Impact and Lock-in are 1–5 on the §1
  scale, never bare. Score what the decision locks, judged on the recommended
  option. Do not inflate — if everything is `slow`, the map says nothing.
- **Examples never sit inside a `<label>`.** A click there picks the radio;
  opening an example must never count as an answer.
- **Diagrams: div boxes first, Mermaid only for branches.** The answer
  read-back never depends on the CDN.
- **Never batch sprints.** One invocation = one folder. `/quash-questions s17`
  while s18 is in flight → confirm which folder before touching anything.
- **Banner truthfulness.** Green means untouched, amber means dirty, blue means
  done. The user reads it from across the room — never set it wrong.
- **One page, one tab.** Reuse the same Chrome tab across passes. Do not open
  a new one each pass.
- **If Chrome is not reachable** (MCP down, browser closed), say so and fall
  back to telling the user the file path to open themselves — but then you
  cannot read answers back, so on "pass" ask them to paste their picks. Keep
  the state file honest either way.

## Summary line format (terminal)

After each pass:

```
pass 2 → locked: 1 3 6 · open: 2 4 5 7 (slow down: 7) · skipped: 6 · packets patched: 2 · slack sent
```

On close-out:

```
all 8 questions answered across 3 passes.
patched: claude-task--012 (1,3) · claude-task--014 (6) · claude-task--017 (2,4,5,7,8)
skipped 6 (4 deferred, 2 already resolved).
removed questions.html + .quash-state.json · committed abc1234 — not pushed.
```
