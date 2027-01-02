---
name: ai-feature-prioritizer
description: "Ranks a backlog of AI feature ideas using a scoring model built for AI's realities — value and reach like classic RICE, but with AI-specific axes: technical feasibility with current models, data availability, error tolerance of the use case, and eval-ability — separating what to build now, what to prototype, and what's a demo-well-ship-never trap. Trigger when the user asks to \"prioritize AI features/ideas/backlog,\" \"which AI feature should we build first,\" \"rank these AI use cases,\" \"roadmap for our AI features,\" or presents multiple candidate AI features and needs an order. Do NOT trigger for prioritizing non-AI backlogs (plain RICE serves those) or for deciding how to build a single already-chosen feature."
---

# AI Feature Prioritizer

Classic prioritization frameworks assume that if you build it, it works. AI features break that assumption three ways: the model might not be able to do it reliably, the data to make it work might not exist, and — the silent killer — the use case might not tolerate the error rate you'll actually get. This skill ranks AI backlogs on a model that prices those realities in, and it exists mainly to catch the **demo-well-ship-never** features before they eat two quarters.

## Intake

Collect the candidate list (typically 4–15 ideas). Per idea, establish or estimate: the user problem, who's affected and how often, what data it needs, and what happens when the AI gets it wrong. If the user provides bare feature names ("AI search," "smart replies"), expand each into one testable sentence first and confirm — ranking ambiguous ideas produces ambiguous rankings.

## The scoring model

Score each idea 1–5 per axis, one line of justification each. Two families:

### Value axes (would it matter?)
- **Reach (R):** users touched × frequency. 5 = daily, most users; 1 = rare, few.
- **Impact (I):** how much the job improves per use — time saved, quality gained, revenue mechanism. Attach a rough number where possible.
- **Strategic fit (S):** advances the product's actual strategy vs. AI-for-the-press-release. 5 = strengthens the core loop or moat; 1 = disconnected shiny object.

### AI-reality axes (could you actually ship it?)
- **Feasibility (F):** can current models do this reliably? 5 = proven pattern (summarize, classify, extract, draft); 3 = achievable with strong RAG/engineering and evals; 1 = frontier-hard (long-horizon autonomy, precise numeric reasoning over messy data, guaranteed correctness). Where a capability claim is load-bearing and uncertain, verify with a quick search or flag for a spike — don't score from stale memory.
- **Data availability (D):** the context/examples/ground truth the feature needs. 5 = exists, clean, legally usable; 1 = doesn't exist or can't be used. Many great ideas die here; scoring it explicitly is half this skill's value.
- **Error tolerance (E):** what a mistake costs and whether the UX can absorb it. 5 = errors cheap and visible, human naturally reviews (draft suggestions); 3 = errors annoying, recoverable; 1 = errors costly/invisible/irreversible or trust-destroying (auto-actions on money, medical, legal). **This axis is the demo-trap detector**: demos hide error rates; production exposes them.
- **Eval-ability (V):** can "good" be defined and measured? 5 = programmatically checkable; 3 = rubric-able; 1 = pure taste, unmeasurable. Unevaluable features can't be improved, only argued about.

### The score
**Priority = (R + I + S) × F × D × E × V** — value axes sum (they trade off against each other), reality axes multiply (any one near-zero should kill the ranking, exactly as it will kill the project). Max = 15 × 625.

Also compute an **effort estimate** (T-shirt: S/M/L/XL, counting eval-building and data work, not just the prompt) and present value-per-effort alongside raw score.

## Classification

Sort scored ideas into four buckets — the buckets are the deliverable more than the numbers:

- **BUILD NOW** — high value, all reality axes ≥3, effort ≤M. Ship these to earn trust and build eval muscle.
- **PROTOTYPE FIRST** — high value, exactly one uncertain reality axis. The next action is a time-boxed spike that tests *that axis specifically* ("2 weeks: can retrieval hit 90% on our docs?"), not a commitment.
- **FIX DATA FIRST** — high value, D ≤2. The feature enters the roadmap as its data prerequisite, honestly labeled.
- **TRAPS** — high R×I, seductive in a demo, but E ≤2 or F ≤2. Name each trap explicitly and what it would cost to discover the hard way. This bucket, argued well, saves more money than the BUILD bucket earns.

## Deliverable

```
## AI Feature Prioritization: {product}

### The ranking
{table: idea × R I S F D E V × score × effort × bucket}

### Build now
{per idea: why it wins, the 1-line success metric, first step}

### Prototype first
{per idea: the ONE uncertain axis, the spike that resolves it, spike
success criteria, timebox}

### Fix data first
{per idea: the data gap and the smallest fix that unlocks it}

### Traps (build resistance here)
{per idea: why it demos well, why it ships badly, the number that
would change the verdict}

### Sequencing logic
{recommended order with dependencies — early wins should build the
data, evals, and user trust the later bets need}

### Score sensitivity
{which rankings flip if a key assumption is wrong — so the user knows
which scores to challenge first}
```

## Operating rules

- Scores are conversation starters with justifications, not oracle output — show every judgment so the team can dispute specific cells, and offer to re-rank live as they correct assumptions.
- Resist score inflation on F: "a model can sort of do it in a demo" is a 2, not a 4. The gap between demo-capable and production-reliable is the whole reason this skill exists.
- If everything scores mediocre, say so — sometimes the honest reading of an AI backlog is "the data work is the roadmap," and that's a rank-one insight, not a failure.
- Effort must include eval and data curation time; "it's just a prompt" estimates are how M features become XL.
- Pairs with: ai-prd for the winner, ai-eval-design before building, ai-opportunity-audit when the backlog itself seems to be missing the real opportunities.
