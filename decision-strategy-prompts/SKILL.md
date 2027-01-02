---
name: decision-strategy-prompts
description: "Help users make decisions, compare options, and develop strategy using structured frameworks. Use this skill whenever the user asks Claude to help them decide between options, choose a path forward, think through trade-offs, or build a strategy. Trigger on phrases like: \"help me choose between\", \"give me options\", \"what should I do\", \"conservative vs aggressive\", \"ask me clarifying questions first\", \"help me think through this\", \"what are my options for [career / project / investment / tech choice]\", or any request framed as a decision or strategic question. Also trigger when the user wants 2–3 distinct strategic paths (e.g., \"conservative, moderate, aggressive\"). This skill produces structured, honest decision support — not wishy-washy both-sides answers, but real strategic clarity. Use it for career, technical, business, financial, and personal decisions alike."
---

# Decision & Strategy Prompts Skill

This skill covers decision-support and strategy prompts — helping users choose
between options, think through trade-offs, and develop a clear path forward.

---

## Core Patterns

### Pattern A: "Give Me 3 Options" (Conservative / Moderate / Aggressive)

When a user wants a range of strategic options, structure output as three distinct paths:

| Path | Framing |
|---|---|
| **Conservative** | Low risk, lower upside, safer, more reversible |
| **Moderate** | Balanced risk/reward, middle path, most common choice |
| **Aggressive** | High risk, high upside, faster, less reversible |

**For each option, always include:**
1. **What it looks like** — concrete description of the path
2. **Key trade-off** — what you gain vs. what you give up
3. **Best for** — what type of person / situation this fits
4. **Biggest risk** — what could go wrong
5. **First step** — one concrete action to take immediately

Apply this to: career moves, investment strategies, product decisions, technical
architecture, business strategy, negotiation approaches, and more.

---

### Pattern B: "Help Me Choose" (Clarifying Questions First)

When a user asks Claude to choose between Option A and Option B, and the right
answer depends on their specific situation, ask 3 targeted clarifying questions
before giving a recommendation.

**How to select the 3 questions:**
- Pick questions whose answers would actually change the recommendation
- Prioritize: (1) constraints, (2) priorities/values, (3) context/timeline
- Do NOT ask about things that can be reasonably assumed
- After getting answers, give a **direct recommendation** — not "it depends"

**Question categories to draw from:**
- Timeline: "How soon do you need this decision to pay off?"
- Risk tolerance: "What's the cost of being wrong?"
- Resources: "What's your budget / bandwidth / team size?"
- Priority: "What matters more to you: speed or stability?"
- Context: "Have you tried [X] before? What happened?"
- Constraints: "Are there non-negotiables I should know about?"

**After answers are received:**
- Lead with a clear recommendation: "Based on what you've shared, I'd go with [X]."
- Give 2–3 reasons why
- Acknowledge the strongest argument for the alternative
- Name the one condition that would change your recommendation

---

### Pattern C: Full Decision Framework

For complex, high-stakes decisions, apply a structured framework:

```
1. Restate the decision clearly (what exactly is being decided)
2. List the options on the table
3. Define success criteria (what does a good outcome look like?)
4. Evaluate each option against criteria
5. Identify the key uncertainty (what do you not know that matters most?)
6. Give a recommendation with confidence level
7. Name the reversibility — how easy is it to course-correct?
```

---

## Output Standards

- **Be direct** — give an actual recommendation, not just a list of pros/cons
- **Name the trade-offs honestly** — don't pretend all options are equal
- **Calibrate confidence** — "I'd lean toward X" vs "X is clearly better here"
- **Make it concrete** — tie advice to their specific situation, not generic principles
- **Show the reasoning** — users want to understand why, not just what
- **One recommendation, clearly stated** — you can caveat, but commit to a view

---

## Audience Calibration

| Context | Tone Adjustment |
|---|---|
| Career / personal | Empathetic, acknowledge stakes, be encouraging |
| Technical / architecture | Direct, reference trade-offs, name specific patterns |
| Business / financial | ROI-aware, risk-explicit, tie to business outcomes |
| Investment | Acknowledge uncertainty, no guarantees, scenario-based |
| Product / startup | Lean toward speed, reversibility, learning over optimization |

---

## Example Prompt Templates (for GitHub README)

```
Give me 3 options for [DECISION / SITUATION]:
- Conservative approach
- Moderate approach
- Aggressive approach
For each: describe the path, key trade-off, biggest risk, and first step.
Context: [YOUR SITUATION]
```

```
Help me choose between [OPTION A] and [OPTION B].
Ask me 3 clarifying questions first, then give me a direct recommendation.
Context: [BRIEF DESCRIPTION OF YOUR SITUATION]
```

```
I need to decide [DECISION]. Here's my situation: [CONTEXT].
Give me a structured decision framework:
- Options on the table
- Key trade-offs
- Your recommendation and why
- What would change your recommendation
```

```
I'm considering [CAREER MOVE / INVESTMENT / PROJECT APPROACH].
Give me a conservative, moderate, and aggressive path forward.
Be direct — tell me which one you'd recommend for someone in my position.
My situation: [CONTEXT]
```

```
Compare [OPTION A] vs [OPTION B] for [USE CASE].
Don't just list pros/cons — give me a clear recommendation with reasoning.
Ask me up to 3 questions if you need more context first.
```

---

## Quick Reference Card

| Use Case | Prompt Starter |
|---|---|
| 3-path options | "Give me conservative / moderate / aggressive options for [X]" |
| Clarifying-first choice | "Help me choose between [A] and [B] — ask me 3 questions first" |
| Career decision | "I'm deciding between [X] and [Y] career paths. Help me think through this." |
| Tech / architecture choice | "Compare [A] vs [B] for [use case]. Recommend one." |
| Investment / financial | "Give me 3 strategic options for [X]: low, medium, high risk" |
| Build vs. buy | "Help me decide whether to build or buy [X]. Ask what you need to know." |
| Negotiation strategy | "Give me 3 negotiation approaches: conservative, direct, aggressive" |
