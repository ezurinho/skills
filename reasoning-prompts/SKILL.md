---
name: reasoning-prompts
description: >
  Apply step-by-step reasoning and "show your work" techniques to produce clear,
  educational, and transparent responses. Use this skill whenever the user asks
  Claude to explain something step-by-step, think through a problem out loud,
  teach a concept to a specific audience level (e.g., "explain like I'm a junior
  dev"), solve a problem without skipping reasoning, walk through code or an
  algorithm, or asks for a breakdown of how something works. Also trigger for
  phrases like "show your work", "walk me through", "explain your thinking",
  "don't skip steps", or any request that implies the user wants to learn the
  reasoning, not just the answer. This skill significantly improves output quality
  for educational, debugging, and analytical tasks — use it liberally.
---

# Reasoning Prompts Skill

This skill covers "Think Step-by-Step / Show Your Work" prompts — one of the most
effective techniques in prompt engineering for improving clarity, teaching reasoning,
and producing trustworthy answers.

---

## When to Use This Pattern

Apply step-by-step reasoning when:

- The user asks to **understand** something, not just get an answer
- The task involves **multi-step logic** (algorithms, math, debugging, planning)
- The user specifies an **audience level** ("explain like I'm a junior dev")
- The answer could be **wrong or incomplete** without showing reasoning
- The user says: "walk me through", "show your work", "don't skip steps", "explain your thinking"

---

## Core Technique: Structured Reasoning Output

### Step 1 — Anchor the audience level

Before reasoning, calibrate to who you're explaining to:

| Audience | Style |
|---|---|
| Junior developer / beginner | Plain language, analogies, avoid jargon, define terms |
| Mid-level engineer | Assume basics, focus on the "why", mention trade-offs |
| Senior / expert | Dense, precise, skip foundations, highlight edge cases |
| Non-technical stakeholder | Business impact framing, minimal code, visual metaphors |
| Student / learner | Socratic where appropriate, explain each sub-concept |

### Step 2 — Structure the reasoning chain

For any step-by-step response, use this structure:

```
1. Restate the problem / goal in your own words
2. Identify what you know and what you need to find out
3. Break the solution into numbered steps
4. At each step: state what you're doing AND why
5. Show intermediate results / state changes
6. Arrive at the conclusion
7. Sanity-check: does this answer make sense?
```

### Step 3 — Format by task type

**Algorithm / Code Explanation:**
- Start with the "big picture" in one sentence
- Walk through each logical block (not each line)
- Use inline comments for non-obvious parts
- End with time/space complexity if relevant

**Debugging / Problem Solving:**
- State what the expected behavior is
- State what the actual behavior is
- Hypothesize root cause
- Walk through each hypothesis and eliminate
- Show the fix and explain why it works

**Concept Explanation:**
- Start with a real-world analogy
- Introduce technical definition
- Show a minimal concrete example
- Then generalize
- Address common misconceptions

**Math / Logic Problems:**
- State knowns and unknowns
- Write out each transformation step
- Never jump steps — show the intermediate algebra / logic
- Circle back to verify the answer satisfies the original constraint

---

## Output Standards

- **Number every step** — makes it easy to reference ("wait, in step 3...")
- **Explain the "why" at each step**, not just the "what"
- **Use plain-English headers** before code blocks (e.g., "First, we set up the accumulator:")
- **Highlight the key insight** — what's the one thing they must understand?
- **Offer to go deeper** at the end: "Want me to break down step 3 further?"

---

## Example Prompt Templates (for GitHub README)

```
Explain [ALGORITHM / CONCEPT / TECHNOLOGY] step-by-step.
Assume I'm a [junior developer / student / non-technical manager].
Don't skip reasoning — show your work at each step.
```

```
Solve [PROBLEM] step-by-step.
Think out loud — I want to see every reasoning step, not just the answer.
If you make an assumption, state it explicitly.
```

```
Walk me through this code step-by-step:
[PASTE CODE]
Explain what each section does and why it's written that way.
Audience: [junior engineer / someone learning Python / etc.]
```

```
Debug this issue step-by-step:
Expected: [WHAT SHOULD HAPPEN]
Actual: [WHAT IS HAPPENING]
[PASTE CODE / ERROR]
Show your diagnostic reasoning before jumping to a fix.
```

---

## Quick Reference Card

| Use Case | Prompt Starter |
|---|---|
| Algorithm explanation | "Explain [algorithm] step-by-step like I'm a [level]" |
| Code walkthrough | "Walk me through this code; explain the why, not just the what" |
| Problem solving | "Solve this step-by-step; don't skip reasoning: [problem]" |
| Debugging | "Debug this step-by-step — show your diagnostic thinking" |
| Concept teaching | "Explain [concept] step-by-step starting from first principles" |
| Math / logic | "Work through this problem step-by-step, showing every step" |
| Architecture | "Walk me through your reasoning for this design decision" |
