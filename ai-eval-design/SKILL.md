---
name: ai-eval-design
description: "Designs the complete evaluation system for an AI feature or model-powered product: golden datasets, grading methods (programmatic, rubric, LLM-judge with calibration), quality dimensions, regression gates, and online measurement — turning \"the AI seems good\" into numbers a team can ship against. Trigger when the user asks \"how do we evaluate/test our AI/LLM feature,\" \"design evals for,\" \"how do we know if the model is good enough,\" \"our prompt changes keep breaking things,\" \"build a golden set,\" \"LLM as judge,\" or needs quality measurement for anything AI-generated. Do NOT trigger for conventional software testing (unit/integration tests of deterministic code) or for model training itself."
---

# AI Eval Design

Teams ship AI features on vibes — someone tries five prompts, it "seems good," it ships, and three weeks later a prompt tweak silently breaks a use case nobody re-checked. Evals are the fix: a measurement system that makes quality a number, changes comparable, and "good enough to ship" a decision instead of a feeling. This skill designs that system end to end, sized to the team's actual stakes and capacity.

## Step 1 — Define what quality means HERE

Before any dataset: what are the 2–4 quality dimensions that matter for *this* feature? Pick from (and add to): factual accuracy, groundedness (claims traceable to provided context — the hallucination dimension), completeness, instruction-following/format compliance, tone/style fit, safety/policy compliance, usefulness of the action taken (for agents). Rank them — when dimensions conflict (complete vs. concise), the eval must know which wins. Cash each dimension out with one example of an output that passes and one that fails it. If the user can't articulate good vs. bad, run that conversation first; an eval for an undefined bar measures nothing.

## Step 2 — Build the golden set

- **Size:** start at 50–100 cases; grow toward 200–500 as failure modes surface. Fifty real cases beat five hundred synthetic ones.
- **Sourcing priority:** (1) real usage logs, (2) user-reported failures — every bug report becomes an eval case forever, (3) hand-written cases for known risks, (4) synthetic generation to fill distribution gaps (label these; they drift from reality).
- **Composition — deliberately include:** the head (common cases, ~50%), the tail (rare-but-real formats and topics, ~25%), the ugly (ambiguous, underspecified, contradictory inputs, ~15%), and the hostile (out-of-scope, adversarial, injection attempts, ~10%). An eval set of only clean inputs certifies a system for a world that doesn't exist.
- **Per case, record:** input (with any context/retrieval fixtures), expected output or acceptance criteria, dimension tags, and provenance. Version the set in git like code.
- Keep a **held-out slice** (~20%) that prompt-iteration never sees, or the prompt overfits the eval and the number goes up while the product gets worse.

## Step 3 — Choose grading per dimension

Match method to dimension; most systems need a mix:

- **Programmatic** (cheapest, use whenever possible): exact/fuzzy match, JSON-schema validation, regex for required elements, length bounds, banned-content checks, "does the cited doc ID exist in the provided context." Push every dimension that CAN be programmatic into code.
- **Rubric + human grading** (ground truth, expensive): a written rubric per dimension with anchored score levels (what a 1, 3, 5 looks like — with examples). Used for calibration sets and disputed cases.
- **LLM-as-judge** (scales human-like judgment — with discipline): a judge prompt that carries the rubric, grades ONE dimension at a time (multi-dimension single calls blur), sees clear pass/fail anchors, and — non-negotiable — is **calibrated against human grades** on 30–50 cases before being trusted (target ≥85–90% agreement; report the number). Use a different model than the one being evaluated where feasible; watch for judge biases (verbosity preference, position bias in A/B comparisons — randomize order).
- **Pairwise comparison** rather than absolute scoring when the question is "is v2 better than v1" — humans and judge models are both more reliable at "which is better" than "score this 1–10."

## Step 4 — Wire it into the workflow

An eval that isn't in the path of change is a report nobody reads:
- **The gate:** define ship bars per dimension ("groundedness ≥95%, zero safety fails, overall ≥90%") — a change that regresses below the bar does not merge.
- **The trigger:** evals run on every prompt change, model swap/version bump, retrieval change, and on a schedule (weekly) to catch upstream drift nobody announced.
- **The report:** per-run scorecard vs. previous run, diffs on regressed cases (the actual outputs side by side — aggregate numbers hide which case broke), cost/latency alongside quality.
- **The loop:** production failures → new eval cases, weekly. The set is a living asset; a frozen golden set decays into irrelevance in a quarter.

## Step 5 — Online measurement (evals meet reality)

Offline evals predict; production confirms. Design the online layer: implicit signals (edit-before-send distance, retry rate, abandonment, escalation-to-human rate), explicit signals (thumbs, reports), sampled human review of live traffic (even 20 outputs/week catches drift), and A/B testing for changes big enough to matter. Define the drift alerts: refusal-rate spikes, output-length shifts, feedback-rate drops.

## Deliverable

```
## Eval System Design: {feature}

### Quality dimensions & ranking
{each: definition, pass/fail example pair, priority}

### Golden set spec
{size, sourcing plan, composition targets, held-out policy, storage/versioning}

### Grading plan
{table: dimension → method → the actual rubric or check logic →
calibration plan where LLM-judge is used}

### Judge prompts
{drafted, one per judged dimension, with anchors — ready to calibrate}

### Gates & workflow integration
{ship bars, run triggers, report format, the failure→eval-case loop}

### Online measurement
{signals, sampling plan, drift alerts}

### Build order
{week-by-week: what a team of this size builds first — programmatic checks
and a 50-case set usually land in week one and catch 60% of the value}
```

Where the environment allows, offer to generate the artifacts, not just the design: seed golden-set cases from provided examples, the judge prompts, and a runnable harness script.

## Operating rules

- Size ceremony to stakes: an internal tool gets 50 cases and programmatic checks; a customer-facing agent gets the full apparatus. Say which tier you're designing for.
- Never recommend an uncalibrated LLM judge — an unvalidated judge is vibes with extra steps and worse, vibes with false authority.
- Aggregate scores hide regressions: always require per-case diffing on any drop, and per-slice reporting (by case type) once the set exceeds ~100.
- Perfect is the enemy of measured: a crude eval running on every change beats a beautiful one that's "coming next sprint." Design the week-one version explicitly.
- Pairs with: ai-prd (this builds out its section 4), poc-to-production (this is that plan's Gap 1 in depth), ai-metrics-tree (online metrics alignment).
