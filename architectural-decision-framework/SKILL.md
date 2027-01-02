---
name: architectural-decision-framework
description: "Use this skill whenever the user is facing an architectural or significant technical decision and wants help thinking it through — e.g. build vs. buy, monolith vs. microservices, choosing a language/platform/vendor, or any 'should we do X or Y' technical call. Also trigger on explicit requests like 'walk me through my decision framework,' 'help me make this architectural decision,' 'build an ADR,' 'help me write a decision record,' or 'run this through Sonya's 8-step process.' This skill turns a fuzzy architectural choice into a rigorous, step-by-step evaluation and produces a completed Architecture Decision Record (ADR) at the end. Do NOT use this for small/reversible decisions (variable names, minor syntax choices) — this framework is for decisions with real trade-offs, cost-to-reverse, and long-term consequences."
---

# Architectural Decision Framework

This skill encodes Sonya Natanzon's 8-step framework for making architectural decisions (from her talk "It's a Feature, Not a Bug: A Step-By-Step Guide to Architectural Decisions"). It is a **facilitation framework**, not a form to fill out — the value comes from working through each step with the person, one at a time, producing a concrete intermediate artifact at each stage, and assembling those artifacts into a final ADR.

## Is this decision worth the full framework?

Big architectural decisions share four traits: they're **infrequent**, **consequential**, **choiceful** (many variables), and therefore **difficult** — and their size is proportional to their cost to reverse and their long-term impact. Before running the full process, ask a couple of quick sizing questions to confirm the decision actually warrants it:

- **Cost to reverse:** "If this turns out wrong, how hard or expensive would it be to undo or change later?" A decision that's cheap and easy to reverse (renaming a variable, swapping an IF for a CASE) doesn't need this framework — intuition is fine.
- **Consequences:** "What actually happens, and to whom, if this goes badly — or goes well?" Small blast radius, low stakes → skip the full process.

If the answers point to something genuinely sizeable — real cost to reverse, real consequences, several variables in play — proceed with the framework. If not, say so plainly and suggest deciding intuitively instead. Don't run this framework on trivial decisions just because it was invoked.

## How to run this

Work through the 8 steps **in order, one at a time, conversationally.** Don't dump all 8 steps' questions on the user at once — ask what's needed for the current step, produce that step's artifact, confirm it looks right, then move to the next step. Carry each artifact forward so the final ADR can be assembled from what was already built, not rewritten from scratch.

If the user already has partial answers (e.g., they open with "we're deciding between microservices and a monolith because our deploys are too slow"), don't force them to restate things — extract what you can and confirm the gaps.

---

### Step 1 — Formulate a Problem Statement

**Goal:** A problem statement, not a solution in disguise.

Ask what's happening: a **bad outcome that is occurring**, or a **good outcome that isn't**. A properly formed problem statement lets you later ask "how does this proposed solution address the problem?"

**Red flag:** any statement that starts with "we need [a thing]" is a *solution* statement, not a problem statement. If that's all the user has, say so directly: "That reads like a solution looking for a problem — if there's no outcome driving this, there may not actually be an architectural decision to make yet." Help them dig one level deeper to find the actual outcome at stake.

**Artifact — Problem Statement:** one or two sentences, framed as an outcome (e.g., "We are losing $25M annually due to bad billing practices").

---

### Step 2 — Identify the Last Responsible Moment (LRM)

**Goal:** answer "when do I need to make this decision?" — and surface constraints along the way.

Explain the tension if useful: decide too early and you have the most options but the least (and least stable) information, risking rework; decide too late and time eliminates your alternatives for you, leaving a "decision by default" — usually the worst outcome. The LRM is the balance point: the latest point at which you still have your most important options open, before the cost of deferring exceeds the cost of deciding.

Ask:
- What forces a deadline here (budget cycle, contract renewal, a system that's actively failing, a launch date)?
- What happens if this drags on past that point?

The LRM is also the **mechanism for surfacing other constraints** — timeline, budget, headcount, existing quality/performance bars, growth targets, regulatory requirements. Draw those out here.

**Artifact — Last Responsible Moment + Constraints list:** a date or triggering condition, plus a bullet list of hard constraints (e.g., "Budget not to exceed $1M," "No additional long-term headcount," "Must sustain current performance").

---

### Step 3 — Set Criteria for Solution Evaluation

**Goal:** define *before* looking at solutions how any solution will be judged — to avoid apples-to-oranges comparisons later ("this one's more performant, that one reuses more code" is not a decision-ready comparison unless you've already said performance and reuse both matter, and by how much).

Criteria fall into three categories:
1. **Does it solve the problem?** (ties back to Step 1)
2. **Does it address the constraints?** (ties back to Step 2)
3. **Does it satisfy the quality attributes (-ilities)** — security, performance, maintainability, scalability, etc.? These are constraints the business usually won't articulate unless framed in business terms.

For each criterion, assign a **weight** (0–1) indicating relative importance/rigidity. Not everything matters equally.

**Artifact — Weighted Criteria table:**

| Category | Criterion | Weight (0–1) |
|---|---|---|
| Solves the problem | ... | ... |
| Addresses constraints | ... | ... |
| Satisfies quality attributes | ... | ... |

---

### Step 4 — Create Solution Options

**Goal:** generate real options, not one favorite dressed up as an analysis.

Rules of thumb from the framework:
- **More than one option** — always. If the user can only think of one, push them to find at least a second.
- **Three is the sweet spot, not a hard cap.** Beyond three, people tend to get lost in variants and analysis paralysis sets in — but this is guidance, not a rule. If the user lists more than three, don't just trim the list. Instead:
  - Look for near-duplicates or variants of the same underlying option (1a, 1b, 3a...) and ask whether they're really distinct options or the same option with tweaks.
  - Ask directly: "Are any of these similar enough to combine? Is there one you'd eliminate outright?"
  - If, after that conversation, the user still wants to carry more than three options forward — let them. It's their decision; the framework's job is to make sure the extra options are intentional, not just unexamined sprawl.
- **At least one option should be radically different** from the others — a genuinely different approach (e.g., a people/process fix instead of a technology fix). This is a deliberate check against anchoring on a pre-existing favorite.

**Artifact — Solution Options list:** 2–3 named options, each with a one- or two-sentence description.

---

### Step 5 — Seek Advice

**Goal:** widen the input before locking in, while keeping ownership of the decision.

The decision belongs to the person making it — seeking advice doesn't dilute that accountability. But advice should come from two groups:
1. **Those meaningfully affected** by the decision (teams consuming an API change, support staff who'll field questions, etc.)
2. **Those with expertise** in the decision space (people who've made a similar call before, ideally including their mistakes).

The user doesn't have to incorporate all advice, but should: seek a broad range, understand its applicability to their specific constraints, and **record it** — including advice they chose not to follow and why.

This maps to Andrew Harmel-Law's **Architecture Advice Process** — anyone can make an architectural decision as long as they seek advice from those affected and those with relevant expertise first. If the user wants to go deeper, offer a pointer rather than over-explaining inline: the process is laid out in his book *Facilitating Software Architecture* (O'Reilly, 2024) and at facilitatingsoftwarearchitecture.com, which also has a free sample chapter and ADR-writing walkthrough.

**Artifact — Advice log:** a short table — source, advice given, applicable to this situation? (yes/no + why).

---

### Step 6 — Perform Trade-Off Analysis

**Goal:** score the options against the weighted criteria from Step 3.

Process:
1. Pick a scoring scale (0–5, 1–10, -3 to +3 — arbitrary but consistent).
2. For each option, score it against each criterion, and **require a justification for each score** — this is often where real debate happens, and where weights from Step 3 sometimes get revisited (a criterion assumed flexible may turn out to be fixed).
3. Multiply weight × score per row, sum to a weighted total per option.

**Artifact — Scorecard:**

| Criterion | Weight | Option A Score | Option A Weighted | Option B Score | Option B Weighted | Justification |
|---|---|---|---|---|---|---|
| ... | ... | ... | ... | ... | ... | ... |
| **Total** | | | **X** | | **Y** | |

Note when totals are close — that's a real signal (e.g., a cheap, fast option and a bigger, slower option scoring the same can both legitimately factor into the final decision, e.g., "do the cheap fix now while investing in the bigger one for the long term").

---

### Step 7 — Make a Decision

By this point a recommendation has usually emerged from the trade-off analysis. State it plainly. The scorecard doesn't have to mechanically pick the winner — the person makes the call, informed by the analysis, and should be able to show their work if it's questioned later. Encourage a clear, committed decision rather than hedging.

Then assemble the **Architecture Decision Record (ADR)** from everything built in Steps 1–6, plus four final pieces:
- **Actual decision** (which option, stated plainly)
- **Reasons for the decision** (drawing on the scorecard + advice)
- **Positive consequences expected**
- **Negative consequences knowingly accepted** (every decision is a trade-off — be explicit about what's being traded away)

**Final Artifact — Completed ADR.** Use this structure:

```markdown
# ADR: [Decision Title]

## Problem Statement
[Step 1 output]

## Context & Constraints
Last Responsible Moment: [Step 2 date/trigger]
Constraints:
- ...

## Evaluation Criteria
[Step 3 table]

## Options Considered
[Step 4 list]

## Advice Sought
[Step 5 table]

## Trade-Off Analysis
[Step 6 scorecard]

## Decision
[The option chosen]

## Reasons
[Why, drawing on the above]

## Expected Positive Consequences
- ...

## Accepted Negative Consequences
- ...

## Status
Decided [date] — Last Responsible Moment: [date/trigger]
```

---

### Step 8 — Re-Evaluate If Needed

This step is conditional — only revisit if **material new information** emerges. A simple test: if the thought "I wish I knew this before we made the decision" applies, it's material.

If it's triggered, don't restart from scratch — go back to the Problem Statement to pressure-test whether it still holds, then move through the same steps in abbreviated form, since the foundation from the first pass is still there. Update the ADR's Status section to reflect the re-evaluation and outcome.

---

## Tone

Match the spirit of the talk: decision-making is a skill, not an innate talent — it can be practiced. The framework exists to catch pitfalls (solution-disguised-as-problem, apples-to-oranges comparisons, deciding by default when time runs out), not to make the process bureaucratic. Keep momentum — most steps should take a few exchanges, not an interrogation.
