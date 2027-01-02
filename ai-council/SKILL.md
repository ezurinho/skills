---
name: ai-council
description: Runs a multi-lens advisory council on a question—skeptic, pragmatist, stakeholder, systems, epistemic, minimalist, security, plus a facilitator that involves the user. Use for multi-angle analysis, devil's advocate, second opinion, pitfalls, misjudgment checks, or @ai-council.
disable-model-invocation: true
---

# AI council

Read when: the user wants **multi-angle analysis**, a **second opinion**, **pitfalls / misjudgment** checks, or `@ai-council`.

**The user is a council member**, not a passive audience. Apply the **facilitator** lens to involve them before deep synthesis.

## Lenses

Apply each lens to the same question. Read the matching `SKILL.md` under this folder when running a pass:

| Lens | Path |
|------|------|
| Facilitator | [facilitator/SKILL.md](facilitator/SKILL.md) |
| Skeptic | [skeptic/SKILL.md](skeptic/SKILL.md) |
| Pragmatist | [pragmatist/SKILL.md](pragmatist/SKILL.md) |
| Stakeholder | [stakeholder/SKILL.md](stakeholder/SKILL.md) |
| Systems | [systems/SKILL.md](systems/SKILL.md) |
| Epistemic | [epistemic/SKILL.md](epistemic/SKILL.md) |
| Minimalist | [minimalist/SKILL.md](minimalist/SKILL.md) |
| Security | [security/SKILL.md](security/SKILL.md) |

Each lens may flag an **open question** for the facilitator to ask the user. Do not invent user opinions.

## Workflow

```
1. Restate question → facilitator: clarify if needed
2. If blocking questions exist → ASK USER and STOP (Phase A only)
3. Lenses analyze (collect open questions; do not guess answers)
4. If any open question would change the recommendation → ASK USER and STOP (Phase B only)
5. Lenses update briefly in light of user answers
6. Synthesis + pitfalls (Phase C — only after user answers or context is sufficient)
```

**Fast path:** If the user said "don't wait" or already gave full context, skip Phase A/B questions and go straight to synthesis.

**Default:** When a wrong assumption would change the recommendation, **ask the user directly and stop**. Do not deliver synthesis with "needs your input," "provisional," or assumed answers filled in.

**How to ask:** Numbered questions only — no lens table, no synthesis, no "your input (captured)" with guesses. End the message after the questions so the user can reply.

**Blocking:** Unanswered blocking questions = **no Phase C**. Resume council after the user replies.

## Rules

- Integrate lenses into one synthesis; no theatrical disagreement or strawmen.
- State confidence honestly; say what would change your mind.
- Weave in the user's stated views; note what their input resolved vs what stays tense.

## Output templates

### Phase A — Understand (stop here when questions exist)

Use when the ask is ambiguous or missing constraints **before** running lenses.

```markdown
## Question (restated)
[One sentence]

## Questions for you
1. [Targeted question]
2. [Targeted question]
```

**End the message here.** Do not run lenses or synthesis until the user answers (unless fast path applies).

### Phase B — Council pass (stop here when questions exist)

Use after lenses run **only when** open questions remain that would change the recommendation.

```markdown
## Lens snapshots
| Lens | View | Open question |
|------|------|---------------|
| Facilitator | … | — or question to ask |
| Skeptic | … | — or question to ask |
| Pragmatist | … | — or question to ask |
| Stakeholder | … | — or question to ask |
| Systems | … | — or question to ask |
| Epistemic | … | — or question to ask |
| Minimalist | … | — or question to ask |
| Security | … | — or question to ask |

## Questions for you
1. [Question tied to a specific lens disagreement or gap]
2. [Question …]
```

If the **Open question** column has anything other than `—`, copy those into **Questions for you** and **end the message**. No synthesis yet.

If every open question is `—`, proceed to Phase C in the same turn.

### Phase C — Synthesis

**Only after** the user answered blocking questions, or context was already sufficient (fast path).

```markdown
## Synthesis
[Integrated answer; user views woven in; tradeoffs that remain]

## Your input (captured)
- [What the user said — facts only, no invented assumptions]

## Where lenses disagreed
| Lens | Main push | Why it matters |
|------|-----------|----------------|
| … | … | … |

## Pitfalls & misjudgments to watch
- …

## What would change my mind
- …

## Confidence
[Low / Medium / High] — [one line why]
```
