---
name: ai-prd
description: Writes product requirements documents specifically for AI-powered features — where behavior is probabilistic, so the PRD must define quality bars and eval criteria, enumerate failure modes and fallback UX, specify data and feedback loops, and set trust/safety requirements that a normal PRD never needs. Trigger when the user asks to "write a PRD/spec/requirements" for any AI, LLM, ML, chatbot, copilot, agent, or recommendation feature; says "spec out this AI feature"; or has an AI feature idea that needs to be turned into a document engineering can build from. Do NOT trigger for PRDs of non-AI features, or for marketing/launch documents.
---

# AI PRD Writer

A normal PRD specifies behavior: given X, the system does Y. An AI feature can't be specced that way — given X, the system does Y *most of the time, with varying quality, and occasionally does something nobody predicted*. PRDs that ignore this ship features with no quality bar, no failure plan, and no way to know if v2 is better than v1. This skill writes the PRD that treats the probabilistic nature as a first-class requirement.

## Intake

Pull from the conversation what exists; ask ONE round (≤4 questions) for what's load-bearing and missing:
1. The user problem and the job the AI does (draft? answer? decide? act?)
2. Who uses it, how often, and the cost of a wrong output to them
3. Any known constraints: model/stack preferences, latency budget, data available, compliance surface
4. What v1 explicitly is NOT (scope fence)

Then write. Label assumptions inline rather than interrogating twice.

## PRD structure

Produce the document with these sections — the ⚡ sections are the AI-specific ones that generic PRD templates lack, and they are where the value of this skill lives:

```
# PRD: {feature name}

## 1. Problem & opportunity
{user problem, evidence it exists, why AI is the right tool for it —
if a lookup table or three if-statements would solve it, say so and stop}

## 2. Users & jobs-to-be-done
{primary user, their workflow today, the moment this feature enters it}

## 3. Solution overview
{what the feature does, the interaction model (inline suggestion / chat /
autonomous agent / batch), and a walkthrough of the happy path}

## 4. ⚡ Quality definition & eval criteria
The load-bearing section. Define:
- What a GOOD output is — concretely, with 3+ worked examples of
  input → good output, and 2+ examples of input → BAD output and why
- The quality dimensions that matter here (accuracy, groundedness,
  tone, completeness, format compliance) and which dominate
- The measurement plan: golden-set size, grading method (programmatic /
  rubric / LLM-judge with human calibration), and the numeric ship bar
- The regression rule: no prompt/model change ships without re-running evals

## 5. ⚡ Failure modes & fallback UX
For each foreseeable failure — wrong answer, no answer, out-of-scope ask,
adversarial input, degraded upstream model, latency spike:
- how the product DETECTS it (or accepts it can't)
- exactly what the user SEES (the fallback UX is a designed state, not
  an error toast) 
- the recovery path (retry, escalate to human, degrade to non-AI flow)
The rule: every failure mode either has a designed experience or a
written acceptance of the risk. Silence is not an option.

## 6. ⚡ Trust, control & transparency requirements
- Is AI involvement disclosed to the user? (default: yes, visibly)
- User controls: edit-before-send, undo, opt-out, feedback affordances
- Confidence handling: does the feature hedge, cite, or abstain when unsure?
- For agents that act: which actions need confirmation, which are
  irreversible, what the audit trail records

## 7. ⚡ Data & feedback loops
- Inputs: what data/context the feature needs at runtime, where it comes
  from, PII handling, retention
- The learning loop: how user feedback and corrections are captured and
  how they flow into eval cases and improvements — a v1 that can't learn
  from usage has no path to v2
- Cold-start plan if the feature needs data it won't have on day one

## 8. Success metrics
{split three ways, and name a number or "baseline TBD in week 1" for each:
- Quality metrics: eval pass rate, groundedness, edit distance on drafts
- Product metrics: adoption, retention of the feature, task completion,
  time saved
- Guardrail metrics: complaint rate, escalation rate, cost per active
  user, latency p95 — the numbers that must NOT degrade}

## 9. Scope & phasing
{v1 / v1.1 / later, with the scope fence stated as sentences that start
"This feature will NOT..." — AI features suffer scope gravity toward
"it should just handle everything"; the fence is the defense}

## 10. Launch requirements & rollout
{eval gate passed, guardrails in place, HITL mode for launch, staged
rollout stages, kill criteria — reference a poc-to-production plan if
one exists rather than duplicating it}

## 11. Risks & open questions
{honest list, each with an owner and a resolve-by}

## 12. Appendix: worked examples
{the full set of input→output examples — engineers and eval writers
will use these more than any other section}
```

## Operating rules

- **Examples over adjectives**: every quality claim ("helpful," "accurate," "on-brand") must be cashed out in at least one worked input→output example. If the user can't produce examples, generating candidate examples and having them pick is the fastest path to a real spec.
- Write measurable acceptance criteria, not aspirations — "summaries under 150 words containing every action item, ≥90% on golden set" is a requirement; "high-quality summaries" is a wish.
- Keep the PRD tool-agnostic on models unless constrained — spec the behavior and bars; let engineering pick the model that clears them.
- Push back inside the doc where the idea has a known AI-product trap (chat interface for a one-shot task, autonomy where review is needed, personalization without data) — a PRD that silently specs a mistake is complicity.
- Deliver as a document file when the user will circulate it; inline when they're still shaping it. Ask only if genuinely unclear.
- Offer follow-ups: ai-eval-design to build section 4 out fully, ai-metrics-tree to pressure-test section 8, stakeholder-roleplay before the PRD goes to review.
