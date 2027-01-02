---
name: jev-shape
description: "Use when you have an expected output shape and need the Jev program that produces it: a JSON Schema, a TypeScript type or interface, a Zod schema, a Pydantic model, or a sample JSON object. Turns that shape into typed Choice, Score, and Noul questions, a request sequencing plan, a confidence policy, and the assembly code that turns answers back into the shape. Load this to replace a language model structured-output call, to decide which fields Jev can answer directly and which it must flag for code or for a language model, or to design the question set for a new recipe before writing any code by hand."
metadata:
  group: foundation
  wave: 1
  requires: [jev-core, jev-eval]
---

# Turning a shape into a Jev program

jev-shape takes "here is the output I expect" and produces the Jev logic
that fills it in: which primitive answers each field, how many requests it
takes, what happens when confidence is low, and the code that assembles
the answers back into your shape. It replaces the habit of asking a
language model for structured output and hoping the shape holds.

## Accepted inputs

- A JSON Schema.
- A TypeScript type or interface.
- A Zod schema.
- A Pydantic model.
- A sample JSON object, when no formal schema exists yet.

Optionally, the language model prompt currently producing this shape, and
a few sample inputs. These help you see which fields the prompt is
actually generating versus judging, which matters for step 1.

## The workflow

### 1. Type every field to a primitive

Walk the shape field by field and assign each one a primitive using
[references/type-mapping.md](references/type-mapping.md). A field Jev
cannot produce, such as free text, is flagged `external`, never faked with
a Choice or a Score standing in for a generation task.

### 2. Design candidate extraction for non-judgment fields

Fields with a pattern, a date, or an open value set are not judgment
calls; they are extraction calls with a judgment layered on top. Extract
candidates in code first, with regular expressions, parsers, dictionaries,
or sentence splits, then let Jev pick among the real candidates with
Choice. Always add a `none_of_these` option, so a state with no valid
candidate has somewhere honest to land.

Make each candidate a literal Choice option only when the same candidate
set applies to every input, such as a fixed list of team names. When the
candidate set varies per input, such as an order id or a date pulled
from that one message, use fixed generic slots instead (`candidate_1`,
`candidate_2`, and so on) and carry the real candidate strings in
`state`. `jev-eval` evaluates every fixture row against 1 static question
set, so a Choice built from 1 input's literal candidates has nowhere to
put a different input's candidates, and the fixture set cannot be
evaluated at all. See
`skills/foundation/jev-shape/examples/support-ticket/` for a full worked
example of the generic-slot form.

### 3. Build the dependency graph

Default to fan-out: one request, every question that shares the state
batched together, with code discarding any answer that turns out
irrelevant once you see which branch the other answers took. Use a second
round only when one question's option set genuinely depends on a prior
answer, such as a subcategory list that changes with the chosen category.
Recommend at most 2 rounds, and trim state between them so round 2 only
carries what its own questions need. The full argument, with the token and
pricing numbers behind it, is in
[references/sequencing.md](references/sequencing.md).

### 4. Assign a confidence policy per field

Group fields by risk class and give each class a threshold: low for
reversible, low-stakes fields, high for anything irreversible or costly to
get wrong. Emit the policy as `policy.json` in the format documented in
[references/sequencing.md](references/sequencing.md), including the
action each field takes when its confidence falls below threshold.

### 5. Emit code

Produce a `questions` builder, an `assemble` function that turns Jev's
answers plus any code-owned fields back into the target shape, output
types, `policy.json`, a `fixtures.jsonl` skeleton with 5 rows, each
carrying a distinct placeholder `state`, and a `SHAPE.md` table naming
each field's primitive, source, threshold, and fallback. Templates for
both languages live in `templates/`. Running the question builder
directly, `python3 questions.py` or `node questions.ts`, prints the
`questions.json` file `jev-eval` needs: see `templates/questions.py`'s
module docstring.

### 6. Hand off to jev-eval

Thresholds you assigned in step 4 are a starting guess, not a measurement.
Hand `questions.json` (produced by running the emitted question builder,
per step 5), `policy.json`, and the `fixtures.jsonl` skeleton to
`jev-eval` with instructions to label 20 to 50 fixtures before trusting
any threshold in production.

## Emitted artifacts

- `questions.py` and `questions.ts`: the question builder. Run either
  directly to serialise `questions.json`.
- `assemble.py` and `assemble.ts`: turns answers into the target shape.
- `types.py` and `types.ts`: the output types.
- `policy.json`: per-field confidence thresholds and low-confidence
  actions.
- `fixtures.jsonl`: 5 rows shaped for `jev-eval`, each with a distinct
  placeholder `state` ready to replace before labelling.
- `SHAPE.md`: one row per field, with its primitive, source, threshold,
  and fallback.

## Do not

- Ask Jev to generate free text, a summary, or a rewritten sentence. Flag
  the field `external` instead.
- Ask Jev to count, add, average, or otherwise compute an arbitrary
  number. Extract it in code.
- Ask Jev to order or compare dates. Dates are text to Jev; extract
  candidates in code and compare the extracted values there.
- Assume 2 questions' probabilities are complementary, or that a
  probability from one question says anything about another. There is no
  such identity between separate questions, and Jev gives you no identity
  or consistency across them to rely on.
- Send an oversized state. A request's `state` plus its longest single
  question must fit in 32k of the 64k token budget; trim to what the
  questions actually read rather than forwarding a whole document.

## Related skills

This skill assumes `jev-core`'s primitive choices, state rules, and
confidence tiers, and hands its output to `jev-eval` for measurement. See
`skills/foundation/jev-eval/examples/support-ticket/` for a real worked
evaluation: 24 fixtures across 3 questions, recorded against the live API.

See `skills/foundation/jev-shape/examples/support-ticket/` for this
skill's own worked example: a full schema-to-program walkthrough, 6
questions across 32 fixtures, including the generic-slot design step 2
above describes for a candidate set that varies per input.

## Thresholds are placeholders until measured

Every threshold this skill emits in step 4 is a starting guess picked from
a risk class, not a number backed by data. Treat it as a placeholder until
`jev-eval` has run on at least 20 labelled fixtures. The support-ticket
example above shows what that measurement can change: across its 24
fixtures, its urgency question first reached no cutoff at or above the
0.95 target at all. What moved it was not a wording change to the
criteria. It was relabelling fixtures whose expected values did not match
the stated criteria. Once corrected, the sweep recommended a cutoff of
0.7, covering 22 of the 24 fixtures at 0.955 accuracy. A guessed threshold
cannot find a mislabelled fixture; a measured one can.
