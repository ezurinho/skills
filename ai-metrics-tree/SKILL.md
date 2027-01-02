---
name: ai-metrics-tree
description: "Designs the measurement framework for an AI product or feature: a north-star metric decomposed into a driver tree, paired with the AI-specific layers — quality metrics, trust/adoption dynamics, cost-to-serve, and guardrail metrics that must never degrade — plus instrumentation and review cadence. Trigger when the user asks \"what metrics should we track for our AI feature/product,\" \"how do we measure success of the copilot/chatbot/agent,\" \"define a north star for,\" \"KPIs for our AI product,\" \"is our AI feature actually working,\" or has shipped an AI feature and can't tell if it's succeeding. Do NOT trigger for offline model evaluation design (that's eval design) or for general business dashboards unrelated to an AI product."
---

# AI Metrics Tree

AI features get measured by their vanity defaults — "10,000 conversations!" — which is how a chatbot with massive usage and furious users looks like a success for two quarters. AI products need a different measurement shape: usage can be high because the feature is failing (retries), quality and cost are per-interaction variables, and trust — once burned by confident wrong answers — quietly caps adoption forever. This skill builds the tree that catches all of it.

## Step 1 — Anchor the north star

One metric that captures *value delivered*, not activity. Derive it from the feature's job:

- Assistive/drafting features → **successful task completions** (e.g., AI drafts *accepted or lightly edited and sent*), never "drafts generated"
- Answer/support features → **questions resolved without escalation, validated** (by explicit feedback or absence of re-ask/re-contact), never "conversations started"
- Agentic features → **tasks completed end-to-end without human rescue**
- Recommendation features → downstream action taken on the recommendation

Test the candidate: *if this number doubles while everything else holds, is the business genuinely better off?* "Messages sent" fails this test (retries double it); "resolutions confirmed" passes. Also test it against gaming: what's the cheapest way to inflate it, and does the tree below catch that?

## Step 2 — Grow the driver tree

Decompose the north star into its multiplicative drivers, then keep splitting until each leaf is something a team can directly move:

```
North star = Eligible users × Adoption × Engagement × Success rate × Retention of the habit
```

Each branch gets its AI flavor:
- **Adoption:** discovery rate, first-try rate, and — AI-specific — *first-experience quality* (the outcome of a user's first 3 interactions predicts their permanent usage; instrument it separately)
- **Success rate:** decomposes into *AI quality* (did the output deserve acceptance — links to offline eval scores) × *UX fit* (could the user apply it easily)
- **Retention:** repeat usage per user per week, and the *recovery* metric — do users who hit one bad output come back? (This is the trust dynamic made measurable.)

## Step 3 — The four AI-specific layers

Around the tree, four layers that non-AI products don't need:

**Quality-in-production:** acceptance rate, edit distance on accepted drafts, explicit feedback rate and ratio, escalation/handoff rate, re-ask rate (the user rephrasing the same question is a failure signal disguised as engagement). Tie each to its offline eval counterpart so offline↔online divergence gets noticed — divergence means the golden set no longer matches reality.

**Trust dynamics:** trust is the AI product's compounding asset and it's measurable by proxy — verification behavior (do users double-check outputs less over time?), autonomy acceptance (opting into higher-automation modes), the post-failure return rate, and share/recommend actions. A product whose usage grows while trust proxies fall is borrowing from a bank that will foreclose.

**Cost-to-serve:** cost per interaction and per *successful* interaction (the ratio between those two is the waste metric), cost per active user per month vs. their revenue/value, latency p50/p95, and margin trajectory as usage scales. AI features are the rare software with real marginal cost — a feature succeeding its way into negative margin is a specific, common, and fully preventable surprise.

**Guardrails (the do-not-degrade set):** safety-incident rate, complaint rate, hallucination reports, latency p95, cost/day ceiling, and — often forgotten — the health of the *non-AI path* (did the AI feature cannibalize a flow that worked?). Guardrails get thresholds and alerts, not dashboards nobody opens: each one has a number, an owner, and a defined response when breached.

## Step 4 — Instrument and operationalize

- **Event spec:** the minimal events that feed the tree (shown, engaged, output delivered, accepted/edited/rejected, feedback, escalation, error), each with model+prompt version attached so metric shifts are attributable to changes.
- **Segmentation plan:** every metric cut by user cohort, use-case type, and *input difficulty* where classifiable — aggregates hide the segment where the feature is silently failing.
- **Baselines & targets:** honest "measure for 2 weeks, then set targets" beats invented targets; but set guardrail thresholds on day one.
- **Cadence:** weekly — north star + top drivers + guardrail status; monthly — full tree review + offline/online divergence check + cost trajectory; per-launch — pre-registered expected metric movement (write down which branch the change should move, *before* shipping, so post-hoc storytelling can't launder a flat result).

## Deliverable

```
## Metrics Framework: {feature/product}

### North star
{the metric, its exact definition and formula, why it passes the
value-and-gaming tests, current baseline or measurement plan}

### Driver tree
{the decomposition, rendered as an indented tree or diagram, each leaf
tagged with the team/lever that moves it}

### Quality-in-production metrics
{each: definition, its offline-eval counterpart, healthy range}

### Trust dynamics
{the 2–3 proxies chosen for this product and how they're computed}

### Cost-to-serve
{unit economics: formula, current/estimated values, the margin alarm level}

### Guardrails
{table: metric × threshold × alert channel × owner × response playbook}

### Instrumentation spec
{the event list with properties — buildable by engineering as-is}

### Review cadence
{who looks at what, when, and the pre-registration rule for launches}
```

## Operating rules

- Maximum ~12 primary metrics across the whole framework — a tree nobody can hold in their head governs nothing. Depth lives in segmentation, not metric count.
- Every metric needs a named mover: if no team's roadmap could change a number, it's a weather report, not a metric — cut it.
- Refuse vanity anchors explicitly: when the user proposes "conversations" or "queries" as the north star, show the failure case (retries, confusion loops) and offer the value-anchored alternative.
- Counter-metric discipline: every efficiency metric gets a quality guardrail paired with it, or the org will optimize the number and destroy the product.
- Pairs with: ai-eval-design (the offline half of the quality layer), ai-prd (this expands its section 8), poc-to-production (guardrails feed its kill criteria).
