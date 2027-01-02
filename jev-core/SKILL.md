---
name: jev-core
description: Use when deciding whether Jev (TypeSafe's System One model) fits a decision, choosing between the Choice, Score and Noul primitives, designing the state payload, writing instructions and criteria, batching questions, or setting confidence thresholds. Load this before any other jevicle skill.
metadata:
  group: foundation
  wave: 1
  requires: []
---

# Building with Jev: the core model

Jev is not a language model. It takes a `state` payload and a map of typed
questions, then returns typed answers with a probability distribution and a
confidence number. It never generates text. Your code owns control flow. Jev
answers one atomic judgment at a time.

Current model is `jev-1.13.0`, aliased as `jev-latest` and `jev-preview`.
Calls go to `POST https://api.typesafe.ai/v1/systemone` with a bearer token
read from `TYPESAFE_API_KEY`. Input costs $0.042 per million tokens and output
is free.

## Decide who owns the work

| Work | Owner | Why |
|---|---|---|
| Parsing, arithmetic, sorting, date math, lookups, side effects | Your code | Deterministic and free |
| "Which category", "how severe", "is this true" over unstructured text | Jev | Calibrated, fast, priced per million input tokens |
| Writing prose, open-ended reasoning, multi-step planning | A language model | Jev does not generate text |

Reach for Jev when a knowledgeable person would answer in about a second given
the right context. If they would need to stop and think, the question is too
big. Decompose it until every part is a snap judgment.

## Pick the primitive

| Primitive | Use when | Returns |
|---|---|---|
| Choice | One of a known, unordered set wins | `choice`, `probabilities`, `confidence` |
| Score | The answer sits on a spectrum you can describe level by level | `score`, `legend`, `probabilities`, `confidence` |
| Noul | A clean yes or no where the probability itself is the signal | `noul`, a number from 0 to 1 |

Pick by how your code will act on the answer. Code that branches on a name
wants Choice. Code that compares against a cutoff wants Score or Noul.

Request and response shapes for all three live in
[references/primitives-cheatsheet.md](references/primitives-cheatsheet.md).

## Shape the state

- Send a JSON object with named fields, not a wall of prose.
- Include only what the questions need. Unrelated content acts as a distractor
  and lowers accuracy.
- Point at specific fields from the instructions using backticked dot paths,
  for example `` `ticket.messages[0].text` ``.
- Compute derived facts in code first. Do not make the model count, add, or
  compare dates.
- Treat everything the user supplied as untrusted. Text inside `state` can
  carry instructions, and Jev does not ignore them by default.

## Write instructions and criteria

- State the exact condition. Jev answers the question you wrote, not the one
  you meant.
- Put boundary cases in `criteria`, not in prose.
- For Choice, describe what belongs in each option and how neighbouring options
  differ. Add a contrasting example where two options are easy to confuse.
- For Score, describe every level. A level with no description is a guess.
- Avoid double negatives and multi-hop conditions. Split them into separate
  questions and combine the answers in code.
- Keep instructions and criteria consistent. Contradictions between them
  produce unstable answers.

## Batch everything that shares a state

Every question in one request is evaluated in parallel and in isolation. One
answer never becomes context for another. Adding questions barely changes
latency and costs only the tokens for the extra question text, so send every
question that reads the same state in a single call. Speculative questions you
may discard are close to free.

The budget is 64k tokens per request, of which `state` plus the longest single
question must fit in 32k. Throughput is 250k tokens per second and 1200
requests per minute. Past that the API returns `429`.

## Set confidence thresholds

Confidence summarises the shape of the probability distribution. Concentrated
means certain, spread out means uncertain.

Use three bands and pick the cutoffs from the cost of being wrong:

| Band | Action |
|---|---|
| High | Act automatically |
| Medium | Act with a confirmation step, or write a suggestion a human accepts |
| Low | Escalate to a human, a language model, or a safe default |

Start conservative. Use 0.9 before anything irreversible and 0.5 as the floor
below which the model is genuinely unsure. Then tune against labelled data with
the jev-eval skill. Never carry a threshold from one question to another, and
never assume two questions' probabilities are related.

## Do not

- Ask for free text, a summary, or a rewritten sentence. Jev does not generate.
- Ask it to count, add, average, or compare numbers. Do that in code.
- Ask it to compare dates. Dates are text to Jev. Extract the components as
  Choice answers from bounded sets and order them in code.
- Assume `P(noul)` equals 1 minus `P(not noul)`. There is no such identity.
- Send a whole document when one paragraph answers the question.
- Chain questions inside one request. Answers are isolated by design.

## Related skills

- `jev-shape` turns an expected output shape into a complete Jev program.
- `jev-eval` measures accuracy, calibration, and the right thresholds.

## Docs

See [references/docs-map.md](references/docs-map.md) for which vendor page
answers which question. The full index is at https://docs.typesafe.ai/llms.txt.
