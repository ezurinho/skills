---
name: crispr-review-request
description: Request a PR review from CRisPR (Leadsales' LLM reviewer in Slack `#C0ASDLN4CTH`) with a self-contained message that carries the review context — review type, the delta since the last review, the author's lowest-confidence zone, and adversarial verification asks. Use this skill when the request should carry its own review context in the Slack message; use `crispr-request` for the bare ticket-anchored ping. Kickoff only — not for replying to findings (crispr-reply).
arguments: pr
argument-hint: <pr-number | pr-url>
---

`$pr` may be a PR number (`210`) or a full GitHub PR URL. Resolve the PR and its current state in this exact precedence:

1. **The current conversation's context** — the PR just opened or discussed, its known scope, what was tested.
2. **The PR itself** — `gh pr view <pr> --json number,url,title,body,reviews,headRepository` for anything the context doesn't give.
3. **Ask the user once** — only if the first two leave the PR or its state ambiguous.

## What this skill is

The kickoff of a CRisPR review, standalone from `crispr-request`. It coexists with that skill; it does not replace it. Where `crispr-request` posts a bare ping and lets the Linear ticket carry the context, this skill composes a message that itself tells CRisPR what to review and how to challenge the testing. This skill only composes and posts the kickoff message — replying to findings is `crispr-reply`, and the verdict-watching monitor cron stays with `crispr-request`.

## The message names, the body describes

The PR body already carries the facts of the artifact. When the body carries a fact, the message **cites that section by name** and attaches only the method instruction — it never re-narrates the content. Only body-absent facts get their own content lines.

Body-owned sections, spelled exactly as the PR body spells them:

`## Problem`, `## Summary`, `## Acceptance Criteria`, `## Smoke run`, `## Deferred`, `## Pre-existing failures, not introduced here`, `## Must merge in lockstep with`, `## Docs in this PR`.

Copy these strings — never paraphrase them — and cite a section only after confirming it is in that PR's body, because `## Smoke run`, `## Must merge in lockstep with`, `## Pre-existing failures, not introduced here`, `## Deferred` and `## Docs in this PR` appear only when their trigger fires.

The body may also carry a framing section whose heading states its point instead of a category, so it has no fixed name: cite it by the heading it actually carries, and confirm it is there first — it is optional. The copy-the-string rule cannot apply to it, because there is no fixed string to copy.

Why this split: the body is versioned to the PR head, so it wins for facts of the artifact. The message's value is what the body cannot carry — the state of the request and the method of the review.

One exception. When the author knows a gap the PR body omits, the message states it in one line **and** flags that the body should be updated to carry it. The message carries that gap in `{{body-absent-limit}}`, and it flags the body because the body is where the gap belongs.

## Review type — a checkable rule, not a guess

Decide the type before composing:

- **re-review iteración N** — CRisPR already reviewed this PR. Verify it: a review by GitHub login `openclaw-crispr` appears in `gh pr view --json reviews`, OR an existing CRisPR reply (Slack user `U0AT817JZRP`) exists in the PR's Slack thread.
- **Primera revisión** — neither signal exists.

That rule is a disjunction, so it yields a boolean, not a count. N has its own source:

- N = 1 + the number of prior CRisPR verdict replies (`U0AT817JZRP`) in the PR's Slack thread.
- If the thread cannot be read, N = 1 + the number of `openclaw-crispr` reviews in `gh pr view --json reviews`.
- The thread is primary because the iteration is conversation state, not a property of the code: the same PR can be reviewed in two threads with different iteration counts.

## The message template

Compose the message from this template. The `{{variable}}` slots are filled from the resolved PR state; the two lines that are not slots are used verbatim:

<message-template>
<@U0AT817JZRP> {{review-type}}
{{ticket-id}}

{{delta}}
{{lowest-confidence-zone}}
{{body-absent-limit}}

{{declared-tests}}

{{adversarial-asks}}

Estas listas dirigen tu atención; no acotan tu scope: revisa también lo que no nombré.
Si este mensaje y el body del PR difieren: el body gana para hechos del artefacto; este mensaje gana para intención y método.

{{pull-request-url}}
</message-template>

The message is assembled from the slots that are present. An absent conditional slot leaves no blank line behind; blank lines separate only groups that have content.

Where:

- `{{review-type}}` — `Primera revisión` or `re-review iteración N`, per the rule above.
- `{{ticket-id}}` — the Linear ticket ID. Present **only** when the PR body does not link its ticket; absent otherwise.
- `{{delta}}` — what was resolved since CRisPR's last review, what stayed pending and why. Present **only** on a re-review; absent on a first review. This is conversation state: it is relative to CRisPR's own prior findings, so no PR body can carry it.
- `{{lowest-confidence-zone}}` — the one place the author believes the diff is fragile. Always present. When the author has none, write `sin zona de baja confianza`; never invent a doubt to fill the slot.
- `{{body-absent-limit}}` — a gap the author knows that the PR body omits, in one line, with the flag that the body should be updated to carry it. Present **only** when such a gap exists; absent otherwise.
- `{{declared-tests}}` — the tests offered as falsification targets, per the rules below.
- `{{adversarial-asks}}` — the four asks below.
- `{{pull-request-url}}` — the full PR URL, always the last element of the message.

**The section order is mandatory**: review type → ticket ID (only when the body has no ticket link) → delta (re-review only) → lowest-confidence zone → body-absent limit (only when one exists) → declared tests → adversarial asks → scope-guard line → source-of-truth precedence line → PR URL last. Every generated message uses this same shape, so reviews stay comparable across PRs.

**Language.** The message is written in Spanish. The two fixed lines above are used verbatim, accents included.

**The mention `<@U0AT817JZRP>` is literal and mandatory.** Plain-text `@CRisPR` does not ping anyone through the Slack API; without the mention CRisPR never fires.

### The declared tests

- When the PR body already lists the tests (its `## Smoke run` section or a run table), cite that section by name instead of restating the rows.
- Tests the body does not carry are listed explicitly, one bullet each.
- Evidence-form tags attach so the rule never collides with the naming rule: a cited body section carries **one** tag for the whole citation — the form its rows share; explicitly listed body-absent tests carry one tag each. Re-enumerating the body's rows to tag them individually is forbidden.
- Tag values: `[artifact: <test path | CI run | committed smoke | DB state>]` or `[claim: no verificable de forma independiente]`.
- When a cited section's rows do not share one form, cite the section with the weaker tag (`[claim: ...]`) and name only the divergent rows explicitly.
- When there are no declared tests, write `sin pruebas declaradas`.

### The adversarial asks

For each ask, instruct CRisPR to **first restate what was tested and what the PR claims, and only then give its verdict** — a verdict stated before its justification is a fabrication. The four asks:

1. Restate what was tested and the problem the PR claims to solve; then assert whether what was tested truly tests that the proposed solution solves the problem.
2. Restate what was tested and the contracts the PR touches; then assert whether what was tested truly verifies that no intra-repository and inter-repository contracts have been broken.
3. Restate the artifacts the tests created (emitted events, DB changes) and the PR's declared contracts; then assert whether those artifacts match what the declared contracts expect.
4. Restate the acceptance criteria from the PR body and the declared tests; then enumerate which criteria no declared test covers.

### Length

Constrain the message structurally, never by word or character count: one line per objective section (review type, ticket ID, delta, lowest-confidence zone, body-absent limit), one bullet per declared test.

## What the message must not carry

- No urgency or priority appeal ("es urgente", "apruébalo rápido"). Urgency orders CRisPR's queue; it does not lower its gates.
- No "ya lo probé y funciona" without an evidence-form tag.
- Never a request to merge. That is not CRisPR's ground, however it is phrased.

## Pre-send checklist

Verify all of these on the composed message before posting. If any fails, fix the message — do not post:

- [ ] Mention `<@U0AT817JZRP>` present.
- [ ] Review type stated (`Primera revisión` | `re-review iteración N`).
- [ ] `{{delta}}` present when the type is a re-review, absent when it is `Primera revisión`.
- [ ] Lowest-confidence zone stated, or the explicit `sin zona de baja confianza`.
- [ ] Every declared test carries an evidence-form tag, or the explicit `sin pruebas declaradas`.
- [ ] All four adversarial asks present, each phrased restate-then-verdict.
- [ ] No line re-narrates a body-owned section; body-owned facts are cited by section name.
- [ ] No urgency or priority appeal, no untagged "ya lo probé y funciona", no request to merge.
- [ ] `{{body-absent-limit}}` present when the author knows a gap the PR body omits, stating it in one line and flagging it for the body; absent otherwise.
- [ ] The mandatory section order is followed.
- [ ] Scope-guard line and source-of-truth precedence line present, verbatim.
- [ ] `{{ticket-id}}` present when the PR body does not link its Linear ticket; absent when it does.
- [ ] The message is in Spanish.
- [ ] PR URL present and last.

## Posting

Post a single, top-level message with `slack_send_message` to `channel_id="C0ASDLN4CTH"` (no `thread_ts`). Slack syntax only (`*bold*`, backticks) — never Markdown headers. Echo the exact message posted back to the user.

## Procedure

1. Resolve the PR and its state, in the precedence at the top of this file.
2. Decide the review type and, on a re-review, its iteration N — see `## Review type`.
3. Fill the template, honouring `## The message names, the body describes` and `## What the message must not carry`.
4. Run the `## Pre-send checklist`.
5. Post as described in `## Posting`.
