---
name: jev-publish-guardrails
description: "Use when gating an article before it publishes: checking house-style rules paragraph by paragraph, verifying that a claim matches the passage it cites, detecting formulaic or generated-sounding prose, matching an article's voice against an author brief, or cutting the cost of a language-model review pass by sending it only what Jev flags. Load this before writing a pull-request check for editorial content, before deciding whether an unverified claim should block a publish, or before sending a whole article to an expensive model for a review it does not need to do in full."
metadata:
  group: content
  wave: 1
  requires: [jev-core, jev-python-batch, jev-eval]
---

# Editorial guardrails before publish

An editor reviewing every paragraph of every article by hand does not scale;
a language model reviewing every paragraph of every article does not scale
either, once the bill arrives. This recipe puts Jev in front of a language
model as a cascade: Jev screens every paragraph against house style, checks
every claim against its own citation, scores the article's voice and how
generated its prose reads, all cheaply, and only the handful of claims Jev
itself is unsure about get sent on to a language model, with nothing else
riding along. See [recipe.md](recipe.md) for the full state schema, question
wording, the 2-dimensional id scheme, and the exact thresholds, and
[examples/check_article.py](examples/check_article.py) for a runnable
version.

## The cascade, and what it costs

Checking a 20-paragraph article against 3 house rules plus a voice score and
a generated-prose score is, at $0.042 per million input tokens, a small
fraction of a cent: Jev reads short, focused state and answers 1 atomic
question at a time. A language model reading the same article start to
finish, forming its own judgement about every paragraph, costs far more per
run and adds latency an automated pull-request check cannot always absorb.
This recipe never asks Jev to do what a language model does; it asks Jev
cheap, narrow questions first, and reserves the expensive model for exactly
the claims Jev's own `claim_supported` answer landed below 0.4 on, sending
only that claim and the passage it cites, not the rest of the article.

## Per paragraph, per claim, never per article

Code splits the article into paragraphs and pairs each claim with its own
cited passage before any request is built. Every rule question, and both
Score questions, are asked per paragraph, packed into as few requests as the
token budget allows; `claim_supported` is asked per claim, in its own
separate request, since a claim's own passage is all it ever needs to read.
Asking 1 question about a whole article collapses which paragraph is at
fault the moment more than 1 paragraph could be the culprit; see recipe.md's
"Splitting the article".

## The 4 question groups

- **House rules**, 1 Noul per rule, phrased as its own violation, evaluated
  per paragraph. The shipped fixtures carry 3: an unverified superlative
  claim, an unattributed statistic, and an undisclosed promotional push.
  Packed as `rules[<r>].para[<p>]`, a genuinely 2-dimensional id scheme; see
  recipe.md for the round trip that builds and safely takes these ids apart.
- **`voice_match`**, a Score with 4 levels, judged per paragraph against a
  supplied voice brief.
- **`reads_generated`**, a Score with 3 levels, judged per paragraph, from
  concrete and specific through padded to fully formulaic.
- **`claim_supported`**, 1 Noul per claim, judged only against that claim's
  own cited passage.

## Block and warn

A `hard` rule at 0.8 confidence or above blocks; any rule, `hard` or not, at
0.5 or above but not already blocked, warns; a non-`hard` rule never blocks,
at any confidence. A claim's `claim_supported` below 0.4 is escalated to a
language model rather than blocked on directly: a low reading from the cheap
model is exactly the case that deserves a second, more careful opinion
before an editor loses a correctly cited claim to a false alarm. See
recipe.md's "Thresholds and composition" for the full decision list.

## Where to run it

As a pull-request step in continuous integration, gating the merge on the
report's exit code (see
[examples/github-action.yml](examples/github-action.yml), a sample for a
reader's own repository, not something this repository runs), or as a direct
call from an editor's own publishing tool at the moment they hit "check"
before hitting "publish." Either way, treat a block as a real stop, not a
suggestion: a hard rule only fires at 0.8 confidence, which is already a
conservative bar.

`examples/check_article.py`, on its own, is not runnable: copy it together
with `jev-python-batch`'s `batch.py` and this recipe's own
`fixtures/questions.json` and `fixtures/policy.json`, all 4 files in 1
directory, or set `JEV_BATCH_PATH`, `JEV_QUESTIONS_PATH` and
`JEV_POLICY_PATH` to wherever you keep them instead. A copy missing any of
the 3 fails at import time with a named, helpful error rather than a bare
"no such file"; see the module's own docstring, "Copying this example."

## Do not

- Ask Jev to rewrite a flagged paragraph. Jev never generates text; it
  answers whether a paragraph violates a rule, not what the paragraph should
  say instead. Rewriting is an editor's job, or a language model's, once
  Jev's report tells them where to look.
- Judge a whole article in 1 question. A single "does this article follow
  house style" Noul cannot say which paragraph is at fault, and Jev has no
  identity between questions to let it reason about several paragraphs at
  once inside 1 answer; ask per paragraph and combine the answers in code.
- Send a claim to Jev with no passage. `require_citations` in
  `examples/check_article.py` refuses this in code, naming the claim, before
  a `claim_supported` question is ever built: a claim with no citation is a
  fact you already know without asking a judgement model about it.
- Gate the exit code on `voice_match` or `reads_generated` alone. Both are
  recorded per paragraph for an editor to read; a stylistic drift or some
  generic-sounding phrasing is not the same class of problem as an
  unverified claim or an undisclosed promotion, and treating it as a hard
  block will train editors to ignore the report.
- Reuse `jev-python-batch`'s `items[<n>].<question_id>` convention for the
  rules grid. The rules axis needs the rule index outside the id
  (`rules[<r>].para[<p>]`), not inside it; mixing the 2 conventions in 1
  request leaves 2 differently-named ids pointing at the same paragraph
  array.
- Trust an estimate of the request size instead of measuring it.
  `plan_paragraph_batches` serialises the real request and measures that; see
  recipe.md's "Measuring the request budget" for the batch runner's own miss
  when it modelled this instead: about 13,200 tokens over the usable budget.

## Related skills

- `jev-core` for the primitives and the state-shaping rules this question set
  follows.
- `jev-python-batch` for `pack`, `indexed_questions`, `unpack` and
  `estimate_tokens`, reused unchanged for the claims axis and for measuring
  the real request.
- `jev-eval` for the fixture contract, the accuracy report, and the 0.95 ship
  gate this recipe's `fixtures/` clears.
