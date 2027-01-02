---
name: user-story-to-prompt
description: Convert a user story, feature request, or plain-language requirement into a production-ready LLM prompt. Use when someone provides a requirement ("As a user, I want...", a Jira ticket, an acceptance-criteria list, or a one-line feature description) and needs the prompt that would make an LLM fulfil it. Also use when asked to review, harden, or improve an existing prompt against a requirement.
license: Apache-2.0
---

# User Story → Prompt

Turn a requirement into a prompt a team can ship, plus the reasoning that justifies its shape.

A requirement describes **what the software should do**. A prompt specifies **how a model should behave** to do it. The gap between them is where most prompt quality is won or lost: acceptance criteria silently dropped, edge cases never mentioned, output formats left implicit, ambiguity resolved by guessing instead of by asking. This skill closes that gap with a fixed six-stage pipeline.

Work through the stages in order. Do not skip Stage 5 — the self-critique is what separates an optimal prompt from a merely plausible one.

---

## Stage 1 — Parse the requirement

Extract the following into an explicit inventory. Write it out; do not do this silently.

| Field | What to capture |
|---|---|
| **Actor** | Who or what invokes this. End user, internal operator, another system, a scheduled job. |
| **Action** | The single capability being requested, stated as a verb phrase. |
| **Benefit** | The "so that…" — the outcome that tells you what "good" means when criteria conflict. |
| **Acceptance criteria** | Every explicit condition. Preserve Given/When/Then structure if present. |
| **Implicit constraints** | Tone, audience, reading level, latency, cost, language, regulatory or privacy limits, house style. These are rarely written down and frequently mandatory. |
| **Input shape** | What the model actually receives at runtime, and how much of it. A paragraph, a 40-page PDF, a JSON blob, a conversation history. |
| **Output shape** | What the consumer of the output needs. Prose, a label, JSON matching a schema, a diff, a tool call. |
| **Volume & stakes** | One-off vs. thousands per day; reversible vs. irreversible; reviewed by a human vs. auto-applied. This drives how much guardrailing the prompt needs. |

Then produce an **ambiguity list**: everything the requirement does not settle. Do not resolve these by guessing here — carry them to Stage 3, where the `explicit-assumptions` pattern handles them.

> If the requirement is a one-liner ("summarise support tickets"), most of this table will be empty. That is a finding, not a failure — an empty table predicts a long ambiguity list and a prompt that must state its assumptions loudly.

## Stage 2 — Classify the task type

Identify the **primary** type and any **secondary** types. Most real stories are a primary plus one or two secondaries; classify honestly rather than forcing a single label.

- **Generative** — produce new content that did not exist (draft, reply, description, code).
- **Transformative** — restate existing content in a new form (summarise, translate, rewrite, reformat).
- **Extractive** — pull specified fields out of unstructured input. Correctness is checkable against the source.
- **Classificatory** — assign to a fixed set of labels, routes, or scores.
- **Agentic** — multi-step, involves tools, external state, or decisions that branch.
- **Conversational** — governs an ongoing multi-turn exchange rather than a single response.
- **Evaluative** — judge, score, or critique something against criteria.

The distinction that matters most in practice is **closed-output vs. open-output**. Extractive, classificatory, and evaluative tasks have a checkable right answer and should be prompted with tight constraints and examples. Generative and conversational tasks do not, and over-constraining them degrades quality.

## Stage 3 — Select patterns

Read the pattern files in `patterns/` and select the ones the classification calls for. Do not apply every pattern; each one you add costs tokens and attention, and bloated prompts underperform focused ones.

| Signal from Stages 1–2 | Pattern |
|---|---|
| Classificatory or extractive primary | `few-shot` — label boundaries are learned from examples far better than from definitions |
| Output consumed by code, or a schema exists | `structured-output` |
| Multi-step, tool-using, or branching logic | `agentic-tool-use` |
| Reasoning must be correct, not just plausible (maths, diagnosis, multi-constraint decisions) | `chain-of-thought` |
| Deployed as a persistent role rather than a one-shot call | `system-prompt-architecture` |
| Answers must be grounded in supplied documents | `rag-grounding` |
| Any non-empty ambiguity list from Stage 1 | `explicit-assumptions` — always |

Record which patterns you selected and, in one clause each, why. This becomes part of the Stage 6 rationale.

## Stage 4 — Draft

Assemble the prompt using XML-tag sectioning. Tags are the convention here because they delimit unambiguously, survive nesting, and let you refer to a section by name inside another section (`follow the rules in <constraints>`). Include only the sections the task needs.

```
<role>          Who the model is, only if it changes behaviour. Skip decorative personas.
<task>          The single job, in the imperative, in one or two sentences.
<input>         What is being supplied, and how it is delimited at runtime.
<constraints>   Every acceptance criterion from Stage 1, rewritten as an enforceable instruction.
<examples>      Worked input/output pairs. Include only if few-shot was selected.
<reasoning>     The thinking scaffold. Include only if chain-of-thought was selected.
<output_format> The exact shape required, with a literal template or schema.
<edge_cases>    What to do with missing, malformed, out-of-scope, or adversarial input.
<assumptions>   Assumptions the prompt makes, stated so a reader can correct them.
```

Three drafting rules that do most of the work:

1. **Translate criteria, don't copy them.** "The summary should be concise" is a requirement, not an instruction. `Write 3–5 sentences. Do not exceed 80 words.` is an instruction. Every constraint should be something a reviewer could check by looking at an output.
2. **Say what to do, not what to avoid.** Models follow positive instructions more reliably than negative ones. Replace "don't be verbose" with "one paragraph maximum". Where a prohibition is genuinely necessary, pair it with the alternative: "If the answer is not in the source, reply exactly `NOT_FOUND` rather than inferring."
3. **Specify the failure path.** Most prompts describe only the happy path, so the model improvises on everything else. Every prompt should say what happens when the input is empty, out of scope, or malformed.

## Stage 5 — Self-critique

Score the draft against `rubric.md`. Any dimension scoring below 3 must be fixed and rescored before proceeding. State the scores honestly — a rubric you always pass is a rubric you are not using.

Run this pass explicitly, in writing. The failure mode to avoid is asserting "the draft satisfies the rubric" without walking each dimension; that produces confident, unimproved prompts.

## Stage 6 — Emit

Return three things, in this order:

1. **The prompt**, in a single copy-pasteable block with nothing else inside it.
2. **A traceability table** mapping each acceptance criterion from Stage 1 to the section of the prompt that enforces it. Any criterion without a row is a defect — go back to Stage 4.
3. **A rationale**: patterns selected and why, assumptions made, the ambiguity list, and what you would need from the requester to tighten the prompt further.

The rationale is not decoration. It is what lets a reviewer correct a wrong assumption instead of discovering it in production.

---

## Worked examples

`examples/` contains four requirements run end-to-end through the pipeline, one per major task type:

- `01-support-ticket-triage.md` — classificatory, closed-output, high volume
- `02-contract-clause-extraction.md` — extractive with a schema, grounded in a source document
- `03-release-notes-generation.md` — generative, house-style constrained
- `04-refund-agent.md` — agentic, multi-step, irreversible actions

Read at least one before your first conversion; the calibration is quicker to absorb from an example than from this document.

## Failure modes to watch for

- **Persona inflation.** "You are a world-class expert" adds tokens and rarely changes output. Add a role only when it changes vocabulary, audience assumptions, or defaults.
- **Criteria laundering.** Copying a vague acceptance criterion verbatim into `<constraints>` and calling it enforced.
- **Example leakage.** Few-shot examples that share a surface feature the real inputs won't have; the model learns the artefact rather than the task.
- **Rubric theatre.** Running Stage 5 and passing everything on the first try. If nothing changed, you did not critique.
- **Over-scaffolding open tasks.** Applying chain-of-thought and heavy constraints to a creative generative task, which flattens it.
