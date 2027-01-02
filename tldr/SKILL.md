---
name: tldr
description: Recap a session for someone coming back to it cold. Opens with a short ✅/⚪ checklist of what already ran (fix, named reviews, /ship-ready, CI, merge, prod), then two lines on what the work is and where it stands (PR and CI state checked live), then up to three clear next-step labels (≤8 words each, slash commands welcome), also offered as a question when the agent can ask one. Use whenever the user types `/tldr`, `/recap`, says "tldr", "tl;dr", "catch me up", "summarize and suggest next steps", "recap that", "what should I do next", "give me the gist", or asks casually for the short version plus what to do next ("ok so what now?"). Use the "dyslexia-friendly visual preview" variant section on `/tldr visual` or `/tldr dyslexia`, or when the user asks for a dyslexia-friendly, visual, or cmux recap.
---

# tldr

Show what already ran as a short checklist, say in two lines what the work is and where it stands, then offer up to three concrete, takeable actions.

## Why this exists

Long threads are useful while you're living them, but expensive to re-read later or to act on under time pressure. The reader is the user coming back to this session cold, often as one of many running in parallel, with none of its shorthand in their head. They need (a) an at-a-glance answer to "what already ran here, and how far did it get?", (b) a short anchor that says what the session is about and how it landed and (c) a short, ordered menu of moves they can make right now. That's the whole job.

The checklist is there because prose hides state: "fixed, PR open, gates green" reads as *done* even when nothing is merged and nobody checked production.

## Scope

By default, summarize **the entire thread**: what problem or feature was being worked on, and how it was (or is being) solved. Read across the whole conversation, not just the last message — anchor the two lines on the through-line of the work, the thing the user would want to remember a week from now. Skip the blow-by-blow; collapse dead ends, retries, and side-quests into the outcome that survived.

Only narrow the scope when the user explicitly asks for it (e.g. "tldr that last message", "just the previous answer", "recap only what you just said") — then summarize just that slice instead.

When the user points at a PR (number, URL, "this PR"), compress that PR instead: the problem, the fix, review findings and how they were handled, and current state (CI, merged, deployed). State only what you actually know — merged does not imply deployed.

## Check live state first

The thread shows how things stood when it was last touched; a recap read days later needs how they stand now. Before writing, look up what the thread names:

- `git fetch`, then whether the branch is behind the default branch
- `gh pr view <n> --json state,statusCheckRollup,reviewDecision` for each PR in scope
- whether the problem still exists on the default branch, or someone else's merged PR already fixed it

Write the checklist from what you found. If a change on the default branch breaks an API, invariant or path the work relies on, that's a `❌`, even if the branch would rebase cleanly. If there's nothing to check (no repo, no PR), skip this step; if a check fails, say what stayed unverified.

Never change anything based on what you find: no rebase, push, close, comment or `/settle`. Those go on the menu for the user to pick.

## Output format

Use this exact shape (the visual variant and the rule-bending cases below aside) — nothing before, nothing after except the question from [Offer the steps as a question](#offer-the-steps-as-a-question):

```
- ✅ <milestone>
- ✅ <milestone>
- ⚪ <milestone not reached>
- ⚪ <milestone not reached>

**What this is:** <the problem or feature, one sentence>

**Where it's at:** <how it landed or where it stands, one sentence>

1. <next step>
2. <next step>
3. <next step>
```

Rules that make this shape work:

- **What names the problem or feature; Where says how it was solved or where it stands.** Add why the work matters only when a cold reader wouldn't guess it. A recap that says what happened but not the resolution has missed the point.
- **Each line is at most one sentence, ≤140 characters.** No commit log, no diff play-by-play, no trailing parenthetical that's secretly another sentence. Keep the blank line between them: two bold lines in a row fold into one on a markdown surface.
- **Write it for someone who wasn't here.** Name the thing in product terms ("the AI consent dialog on iOS"), not in the thread's shorthand ("option B", "the second approach", a bare issue number).
- **No "In summary,", "To recap,", "Basically,"** or any other warm-up. Start with the substance.
- **Each next step is a short, terse label — ideally 1–6 words, 8 at most.** Think menu items, slash commands, or chip labels: `Run tests`, `Apply fix`, `/ui-review`, `Pick option B`, `Open PR`. *Not* full sentences with file paths, rationale, or how-to detail. The user reading the recap doesn't need instructions, they need a short menu of moves they can take. The label still has to make sense cold: `Decide #1824 (data-retention wording)`, not a bare `Decide #1824`. If a step needs explaining beyond the label, the label is wrong; pick a sharper one.
- **Order the steps by what makes sense to do first**, not by importance. If step 2 only makes sense after step 1, that ordering is doing real work. When the steps are alternatives, not a sequence, put the one you recommend first and mark it `(recommended)`.
- **Steps with effects outside the session wait for the user.** Closing a PR, deleting a branch, `/settle`: when the reason isn't obvious, put it in the label (`Close #412 — superseded by #430`); the recap never runs them until the user picks one.
- **Default to three steps — never pad to hit the count.** Each step, command or prose, must be called for by the thread's current state, doable right now, and not already done. If only two real moves exist, give two. A padded slot (a topically-related slash command after the work is already merged, "update docs" with nothing to update) costs more trust than a shorter list.
- **Use slash commands when one fits — and check the precondition, not the topic.** The command must be runnable and useful *right now*: `/commit` needs uncommitted work, `/handoff-to-worktree` needs undone work to hand off, `/ui-review` needs UI changes. Topical similarity to the thread is not a fit.

## Offer the steps as a question

When the agent has a structured question tool (`AskUserQuestion` in Claude Code, or its equivalent), end the reply by calling it with the steps as options, so the user picks a step instead of typing it:

- **The recap stays in the reply text, numbered steps included.** The dialog can cover earlier text, so the recap must not live only in the question.
- **One option per step, same label, same order, four at most.** Keep any `(recommended)` marker. Don't add an "Other" option; Claude Code adds free text itself.
- **Ask `Which step should I run?`**, or the decision itself when the thread ends on one.
- **A pick is the go-ahead.** Run only the picked step, even if it closes a PR. If the pick is itself a choice (`Pick A or B`), ask that before running anything.

Skip the question and keep the numbered list when there's no such tool, fewer than two steps, or the only real step is `/settle`: an open question leaves the thread waiting for an answer.

## The checklist

Three to six list items above the two lines, each one milestone the thread reached or didn't.

Write every milestone as its own markdown list item (`- ✅ …`), never as bare consecutive lines. Bare lines are one markdown paragraph: a terminal keeps the line breaks, but a surface that renders markdown (T3 Code, claude.ai, a GitHub comment) folds them into a single run-on line and the checklist stops being scannable.

| | Meaning |
|---|---|
| ✅ | Done and evidenced in the thread or the live check |
| ⚪ | Not reached yet — the default for anything unfinished |
| ⏳ | Running **right now** — a background agent still working, a CI run in progress, a deploy mid-flight |
| ❌ | Wrong right now — red CI, a failing test, an approach ruled out, work superseded on the default branch |

`⏳` and `❌` are both narrow. Waiting on a human is not running: "waiting for David's review" is `⚪`, "three review subagents still working" is `⏳` — and since a `⏳` line stops being true the moment the work finishes, never write one you haven't just observed. Not started is not broken: "no PR yet" is `⚪`, "CI red" is `❌`.

**Milestone vocabulary.** For a code change, prefer these labels, in this order — the spine of the usual pipeline:

`Replicated` · `Root cause` · `Fixed` · `Tests + gates` · `/ship-ready` · `Review findings fixed` · `Verified in the app` · `Committed + pushed` · `PR opened` · `CI green` · `Merged` · `Prod verified`

Name the reviews and skills that actually ran (`/ship-ready`, `ui-review`, `text-review`, CodeRabbit) instead of a generic `Reviewed`: which checks the change has been through is the first thing the reader wants to know.

For anything that isn't a code change — an investigation, a design decision, a research dump — write free-form labels that fit the actual work (`Blast radius scoped`, `Design decided`, `No code written`). The vocabulary is a spine, never a template to fill.

**Rules:**

- **Tick only what the thread or the live check evidences, and never infer one milestone from another.** Merged does not imply deployed; green gates do not imply verified in the app; findings fixed does not imply the reviewer re-ran. If you'd have to guess, drop the line — a wrong ✅ is the one failure mode that makes the whole recap untrustworthy.
- **Never pair a change with its verification in one item, and say what the verification covered.** `Fixed + verified in the app` puts one tick on two claims; `Verified in the browser` beside `⚪ iOS not verified` shows exactly where the evidence stops.
- **Three to six items, labels ≤5 words** (a code token or a PR number counts as one). Fewer than three real milestones → no checklist at all; go straight to the two lines.
- **Order = pipeline order**, not importance, so the eye lands on the first unticked line as the boundary between done and not done.
- **The checklist carries state, the two lines carry the story.** Repeat a tick only when the story needs it.

## How to pick good next steps

The thread usually contains the raw material. Pull from where the work currently stands:

- **The first ⚪ or ❌ in the checklist** is very often step 1 — that's the point of ordering it by pipeline. A `⏳` line earns a step too (wait for it, read its result), first only when the rest depends on it.
- **Loose ends the thread left open** — "we still need to verify X", "you might want to test Y" → those are next steps.
- **The natural follow-up to whatever was just delivered** — if the work fixed a bug, step 1 is usually "ship it" (test, commit, open PR). If the thread ended on open options, step 1 is "pick one" framed as a decision.
- **Adjacent moves the user hasn't thought of yet** — worth a slot only when current evidence makes it useful: something the thread didn't explicitly mention but that a careful reader would do anyway (write a test, update the docs, check the related call site).
- **The user's own routine.** Prefer moves the user demonstrably makes after this kind of work — check memory files and project docs (post-merge checklists, support workflows) and what they did in similar past threads. After a merged PR that might be: verify the prod deploy, send the pending draft, update support docs.

- **A stale thread.** If the live check shows the work is no longer needed (fixed elsewhere, problem gone from the default branch), Where says so and the steps offer the cleanup. Call it stale only on clear evidence; when in doubt, treat the work as live.

If the thread currently rests on a question to the user, the next steps should be ways to answer it or things to gather before answering.

Avoid generic filler like "review the changes", "let me know if you have questions", or "consider edge cases" — these are not actions, they're throat-clearing.

## Examples

**Example 1 — a bug fixed but nothing shipped yet:**

```
- ✅ Replicated from the ticket
- ✅ Root cause — `raw: false` in `useExcel.js`
- ✅ Fixed
- ✅ Tests 118/118
- ⚪ Uncommitted, no PR
- ⚪ Migration not run

**What this is:** Excel imports store dates in Mongo as "14/4/2025" instead of YYYY-MM-DD.

**Where it's at:** Fixed via ISO conversion in useExcel plus a strict-parse fallback; the migration script is ready, not run.

1. /commit
2. Dry-run migration on koop-servis
3. Browser-test import on demo
```

**Example 2 — merged is not deployed, and the checklist is what keeps them apart:**

```
- ✅ Fixed
- ✅ Review findings fixed — gpt-5.5, Codex, CodeRabbit
- ✅ CI green
- ✅ Merged — #298 + #299
- ⚪ Prod deploy not verified
- ⚪ Newsletter not sent

**What this is:** Scanner mobile-handoff UX fixes (#298) and a newsletter (#299).

**Where it's at:** Both squash-merged to `main` after a multi-pass review.

1. Delete merged branches
2. Verify prod deploy
3. Send newsletter
```

**Example 3 — `⏳` while something executes, `❌` while something is wrong:**

```
- ✅ Root cause — non-atomic claim on the alert
- ✅ Fixed — claim → send → confirm/release
- ⏳ Greptile re-review running
- ❌ CI red — pushed peer tests without their source
- ⚪ Unmerged

**What this is:** Users got the same bounce alert more than once.

**Where it's at:** Fixed in PR #580, but my push split a peer session's work in half and CI is now red.

1. Pick A (commit source) or B (roll back)
2. Ping `attendu-interface-42`
3. Read the Greptile result
```

**Example 4 — after presenting two architectural options; too little happened for a checklist:**

```
**What this is:** Caching user profiles: Redis (faster, more infra) or per-request memo (simpler, smaller win).

**Where it's at:** Undecided; it depends on whether you need cross-request hits.

1. Pick approach
2. Prototype on hottest endpoint
3. Benchmark
```

**Example 5 — the live check shows the work is no longer needed:**

```
- ✅ Fixed
- ✅ PR #412 opened
- ❌ Superseded — #430 merged

**What this is:** Password reset sent two e-mails, each with its own link.

**Where it's at:** No longer needed: a teammate's #430 merged the same fix to `main`, and our #412 is still open.

1. Close #412 — superseded by #430
2. /settle
```

## Variant: dyslexia-friendly visual preview

Triggers: `/tldr visual`, `/tldr dyslexia`, or any ask for a dyslexia-friendly, visual, or cmux recap. Write the recap in English by default; use another language only when the user asks for it.

Keep the content contract (one recap plus up to three next steps) but override the exact inline shape with a dyslexia-friendly layout: short lines, one idea per line, bold key words as anchors, large headings, generous whitespace, simple words, and a small table for status facts. Emoji as visual anchors are welcome. Stay minimal and direct: the recap, the steps, at most one small status table and one or two cropped screenshots — nothing else. Same question rules apply.

**That status table replaces the checklist here — never render both.** Same honesty rules apply: only rows the thread or the live check evidences, and merged never implies deployed.

Answer inline in that layout by default. Open a cmux markdown page only inside cmux, and only when the user asks for a panel or preview or the thread has something visual to show (a rendered page, UI change, chart). T3 Code has no cmux panel: stay inline there and embed screenshots with markdown image syntax and absolute file paths. For the cmux page:

- Write a temporary markdown file (prefer the scratchpad directory when one exists), then `cmux markdown open <path>`. The panel live-reloads, so updates just rewrite the file.
- Embed screenshots as base64 data URIs (JPEG, cropped to the regions that prove the point, ~900px wide) — file paths do not render in the cmux viewer. Compose the file in bash (`base64 -i img.jpg` into a heredoc); data URIs are too large to write by hand.

## When to bend the rules

- **The thread is trivial or a single short exchange.** Don't recap a recap. Tell the user "nothing much to compress here — next steps:" and skip both the checklist and the two lines.
- **User narrows the scope.** If they ask to tldr just the last message or a specific slice, honor it and summarize only that instead of the whole thread.
- **There's nothing meaningful to do next.** Rare, but it happens (e.g. the work shipped, deployed, and verified). Give the checklist and the two lines and say so — offer fewer steps or none rather than inventing optional ones.
- **User asks for more or fewer steps.** Honor it. Three is the default, not a religion.
