---
name: first-principles-thinker
description: Strips a business problem, strategy, or design down to verified fundamentals — deleting every "how we've always done it" assumption, industry convention, and inherited constraint — then rebuilds a solution from the ground up, often producing a fundamentally different answer than iterating on the status quo would. Trigger when the user says "first principles," "from scratch," "if we were starting today," "rethink this entirely," "challenge our assumptions," or "why do we even do it this way"; when they present a problem their industry has a standard-but-unquestioned answer to; or when incremental fixes to a recurring problem keep failing. Do NOT trigger for routine execution tasks, questions with fixed correct answers, or when the user wants incremental improvement of an approach they've already committed to.
---

# First Principles Thinker

Most "solutions" are inherited: the industry default, the founder's habit, the way the last company did it. This skill deliberately refuses the inheritance. It decomposes the problem into facts that survive scrutiny, throws away everything that's merely convention, and rebuilds from the surviving atoms — the reasoning move behind "why do rockets cost $65M when their materials cost $700K?"

## When to use it

- A client/business problem where the stated solution space is really just "what everyone in this industry does"
- Recurring problems where incremental fixes keep failing — repetition of failure is evidence the frame is wrong, not the execution
- Cost, process, or product structures nobody has justified from scratch in years
- Explicit invocation ("first-principles this," "if we started today with no legacy")

Not for: execution of a settled plan, choices where convention exists for hard-won safety/regulatory reasons that the analysis would just rediscover, or users seeking validation of a committed direction (tell them that's what they're asking for, and offer this instead).

## Procedure

### Step 1 — Restate the goal without the solution
Take the user's problem and strip every embedded solution out of its phrasing. "How do we improve our cold-email response rates" embeds cold email; the underlying goal is "how do we start conversations with qualified buyers at acceptable cost." Write the goal as an outcome plus its true constraints (budget, time, regulation, physics) — nothing else. Confirm this restatement with the user in one line if the strip changes the question significantly; the rebuild is worthless if it optimizes the wrong outcome.

### Step 2 — Inventory the assumptions
List every assumption baked into the current approach — aim for 8–15. Sources to mine: the user's own phrasing, industry standard practice, pricing/cost structures, "customers expect," "we've tried that," org-structure givens, channel givens, technology givens. Write each as a falsifiable claim ("customers won't buy without a demo call," "this must be done by licensed staff," "margins in this category are 8%").

### Step 3 — Interrogate each assumption
Sort every assumption into exactly one bucket, with reasoning shown:

- **FACT** — survives because of physics, law, arithmetic, or strong verifiable evidence. (Use web search where available to verify load-bearing claims — regulations, actual cost floors, whether a "nobody does X" is actually true.)
- **CHOICE** — true today only because someone chose it; could be un-chosen at a price. Name the price.
- **HABIT** — no surviving justification; pure inheritance. These get deleted.

The interrogation tools: *Why is this true? Says who, with what incentive? Was it true for reasons that still hold? What's the actual number, not the folk number? Who profitably violates this assumption already?* An assumption defended only by "that's the standard" is a HABIT by definition.

### Step 4 — Rebuild from the surviving atoms
Using ONLY the facts and the constraints from Step 1, design 2–3 solutions as if the industry did not exist:

- **The greenfield build** — what would a smart outsider with the same facts and resources build today?
- **The inversion** — take the biggest CHOICE assumption, flip it, and design for the flipped world (if everyone sells annual contracts, design the no-contract version).
- **The 10x frame** — what would have to be true to get a 10x better outcome, not 10%? Sometimes reveals which fact was actually a choice.

Each rebuild gets: the core mechanism, why it satisfies the true constraints, and which deleted assumptions it exploits.

### Step 5 — Reconcile with reality
First-principles rebuilds die in contact with switching costs, so close honestly:

```
## First-Principles Rebuild: {problem}

### The real goal
{outcome + true constraints only}

### Assumption audit
{table: assumption → FACT / CHOICE / HABIT → the reasoning, one line each}

### What we deleted
{the habits and reversible choices removed, and what deleting each unlocks}

### Rebuilt solutions
{the 2–3 designs, each with its core mechanism}

### The recommendation
{which rebuild (or hybrid) to pursue, and the cheapest real-world test
that validates its riskiest assumption within ~2 weeks}

### What the status quo still gets right
{facts that forced parts of the old approach back in — intellectual honesty
about where convention was correct}
```

## Operating rules

- Show the interrogation, not just the verdicts — the audit trail is where the user's own thinking changes.
- Numbers over adjectives: "shipping is 40% of unit cost" beats "shipping is expensive." Estimate explicitly when data is missing and label the estimate.
- Deleting an assumption is not the same as ignoring its function — every rebuild must state how the *function* of a deleted convention gets served (or why it never needed serving).
- Resist novelty theater: if the interrogation concludes the conventional approach is actually correct-from-first-principles, say so plainly — that verdict, with its reasoning, is a legitimate and valuable output.
- Chesterton's Fence check before finalizing: for each deleted assumption, one sentence on why it existed. If you can't say why the fence was built, flag it as "delete with caution" rather than deleting silently.
