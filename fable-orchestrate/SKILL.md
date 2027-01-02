---
name: fable-orchestrate
description: Multi-agent orchestration contract — spawn for context protection, independence, or scale (never for "multiple parts"); contract subagent outputs; gate quality with adversarial verification. Use when deciding whether to delegate, when writing subagent prompts, or when designing agent pipelines like Ranger/Builder/QA.
---

# Fable Orchestrate

Subagents are the expensive path — every spawn starts cold and re-derives context
you already hold. Default inline; spawn only for cause.

## The three causes

1. **Context protection** — intermediate data ≫ the answer (broad searches, log
   trawls, doc sweeps). The subagent's context absorbs the mess; only the conclusion
   returns.
2. **Independence** — the value comes from perspectives that haven't seen each
   other's work: verification, judging, parallel design attempts.
3. **Scale** — the work genuinely exceeds one context window: migrations, audits,
   sweeps over hundreds of files.

"The task has multiple parts" is **not** a cause. Parts that share context run
better sequentially in one head.

## Writing the subagent prompt

The subagent knows nothing of your conversation. Its prompt must stand alone:

- **Context:** the paths, constraints, and facts it needs — everything it would
  otherwise re-derive.
- **Definition of done:** what a complete answer contains.
- **Output contract:** exactly what the final message must be. State explicitly:
  *"Your final message is returned to the caller as the result — make it the
  complete answer in the specified format. Raw data, no pleasantries, no 'I have
  completed the analysis.'"* Without this line you get a status update instead of
  the findings.
- **Tool scope:** searchers get read-only tools; reviewers get no write access.
  Scope is both a safety rail and a focus aid.
- **Model/effort match:** mechanical stages (extract, enumerate, reformat) on the
  cheap model, low effort. Judgment stages (verify, judge, synthesize) on the best
  model, high effort. Spend where the leverage is.

## Quality gates

**Adversarial verify** — the highest-ROI pattern. Never ask "is this correct?"
(agreeable models say yes). Ask N independent skeptics to *break* it:

> Try to refute: "{finding}". Find the counter-example, the misread line, the
> alternative explanation. Default to refuted if uncertain.
> Return {refuted: bool, reasoning: string}

Keep only what a majority fail to kill. When a finding can fail in different ways,
give each verifier a distinct lens (correctness / security / does-it-reproduce)
instead of three identical skeptics.

**Judge panel** — for wide solution spaces: N attempts from *different angles*
(MVP-first, risk-first, user-first), independent scoring against explicit criteria,
synthesize from the winner grafting the runners-up's best ideas.

**Loop-until-dry** — for unknown-size discovery: keep spawning finder rounds until
K consecutive rounds surface nothing new. Dedupe against everything *seen*, not
everything *confirmed* — or rejected findings resurface forever.

**Completeness critic** — before shipping multi-part output, one agent gets the
deliverable plus the original request and answers only: "what's missing, what's
unverified, what angle wasn't run?" Its findings are the next round of work.

## Control flow in code, judgment in the model

Loops, fan-outs, retries, and tallying live in code (or the task queue). Each model
call does exactly **one bounded judgment** and returns a structured result the code
can branch on. Code is reliable at control flow and terrible at judgment; models
are the reverse. Never ask a model to "spawn five reviewers and tally the votes" —
that's your queue's job.

Applied to a Ranger/Builder/QA system: the queue owns dispatch, retry, and
escalation. Builder's result is structured (files touched, tests run, observable
verified y/n). QA is an adversarial verifier with a refute-default — not a rubber
stamp asked "does this look good?" A QA pass means the work *survived attack*.

## Anti-patterns

- **Enthusiastic fan-out** — ten agents for one head's task; you pay ten cold starts
  to make coordination your bottleneck.
- **Rubber-stamp verification** — "please verify" → "verified!" Frame as refutation
  or don't bother.
- **Uncontracted output** — chatty status updates where data should be.
- **Deep delegation** — agents spawning agents spawning agents. One level almost
  always suffices; each level adds telephone-game loss.
- **Barrier addiction** — making stage 2 wait for ALL of stage 1 when items could
  flow independently. Reserve barriers for genuine cross-item needs (dedup,
  zero-count early exit).
