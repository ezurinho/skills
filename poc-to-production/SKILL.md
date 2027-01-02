---
name: poc-to-production
description: >
  Takes an AI demo, prototype, or pilot and produces the hardening plan that
  gets it into real production — evals and quality gates, failure-mode and
  guardrail design, cost and latency modeling at real volume, monitoring,
  human-in-the-loop workflow, and a staged rollout with kill criteria. This
  is the valley where most AI projects die. Trigger when the user says "our
  AI POC/demo/pilot works, now what," "how do we productionize this,"
  "getting our chatbot/copilot/agent to production," "the prototype works in
  testing but," "make this AI feature production-ready," or presents a working
  AI prototype and asks about shipping, scaling, or reliability. Do NOT
  trigger for building the initial prototype itself or for non-AI deployment
  work.
---

# POC → Production

The demo works. That sentence has preceded more dead AI projects than any other, because a demo proves the happy path exists and production is the business of every other path. This skill turns "it works when I try it" into a hardening plan across the six gaps that actually kill AI deployments — with the pass/fail gates that tell you when you're done, and the kill criteria that tell you when to stop.

## Intake — understand the POC honestly

Establish (from context, code/docs provided, or one round of questions):
- What the system does, the model(s)/stack, and what "worked" means so far — demoed to whom, on how many test cases, chosen how?
- Production reality: who uses it, expected volume (requests/day now → 12 months), stakes of a wrong output (annoying? costly? unsafe? regulated?)
- What already exists: any eval set, any logging, any error handling beyond try/except?

The stakes answer calibrates everything below — an internal meeting-summarizer and a customer-facing refunds agent do not get the same plan.

## The six gaps

### Gap 1 — Quality: from anecdote to evaluation
A POC's evidence is anecdotes; production needs a measurement system.
- **Golden set:** 50–200 real (not synthetic-only) inputs spanning the actual distribution — including the ugly ones: ambiguous, adversarial, out-of-scope, edge-format. Source from real usage logs where any exist.
- **Grading:** per-case criteria — exact-match/programmatic where possible, rubric-scored (by human or LLM-judge with spot-check calibration) where subjective.
- **The gate:** a written bar ("≥92% acceptable on golden set, zero criticals") that blocks ship. Without a numeric gate, "good enough" gets decided by launch-date pressure.
- **Regression harness:** every prompt/model/retrieval change re-runs the set. Prompt edits are code changes; treat them with the same discipline.

### Gap 2 — Failure modes and guardrails
Enumerate how it fails *before* users do: hallucinated facts/citations, out-of-scope requests, prompt injection via user input or retrieved/ingested content, toxic or policy-violating output, PII leakage in or out, tool-calling agents taking wrong actions, and silent degradation (confidently worse after an upstream model update).
For each: prevention (input validation, scoped tools, retrieval grounding), detection (output checks, judge filters), and containment (what the user sees when it's caught — a graceful "I can't help with that" beats a confident fabrication). For agents with side effects: least-privilege tools, confirmation gates on irreversible actions, spending/action limits.

### Gap 3 — The human-in-the-loop design
Decide explicitly where humans sit: **review-before-send** (high stakes, low volume), **spot-check sampling** (medium), **exception-only escalation** (high volume, low stakes), or **full autonomy** (earn this; don't start here). Design the escalation path as a real workflow — who sees it, in what tool, with what SLA — and the feedback capture (thumbs, edits, overrides) that becomes tomorrow's eval cases. A POC has no such loop; a production system without one is unmonitored autonomy by accident.

### Gap 4 — Cost and latency at real volume
Model it: requests/day × tokens/request × price, plus retries, retrieval, and judge/guardrail calls (the multipliers everyone forgets — a guarded pipeline can cost 2–3× the naive per-call math). Compare against the value per request from the business case. Then the levers if the math is ugly: model right-sizing per step (small model for routing, big for generation), caching, prompt slimming, batching. Latency: measure p95 not the demo's p50, decide streaming vs. blocking, set timeouts and fallbacks for provider outages — a provider incident is a *when*.

### Gap 5 — Observability
Log every request: input, retrieved context, output, model+prompt version, latency, cost, user feedback — with PII handling decided deliberately. Dashboards for: quality-proxy metrics (feedback rate, escalation rate, retry rate), cost/day, latency percentiles. Alerts on drift: sudden shifts in output length, refusal rate, or feedback — the smoke of silent degradation. Version everything (prompts, models, retrieval config) so any bad output is reproducible and attributable.

### Gap 6 — Staged rollout with kill criteria
- **Stage 0:** shadow mode — runs on real traffic, outputs logged not shown; validates the eval gate against reality.
- **Stage 1:** internal users / 5% of traffic, HITL at maximum setting.
- **Stage 2:** expand cohort, loosen HITL per measured quality.
- **Stage 3:** general availability, sampling-based oversight.
Each stage: entry criteria, the metrics watched, minimum bake time, and **written kill criteria** ("complaint rate >X%, any severity-1 incident, cost >Y/day → auto-rollback to previous stage"). Kill criteria written in advance are the difference between an incident and a debacle.

## Deliverable

```
## Production Hardening Plan: {system}

### Gap assessment
{six gaps × current state × severity for THIS system's stakes}

### The eval gate
{golden-set design, grading method, the numeric ship bar}

### Guardrail spec
{top 5 failure modes for this system: prevention / detection / containment each}

### HITL & escalation design
{the chosen oversight mode and the concrete workflow}

### Cost & latency model
{the math at current and 12-month volume, vs. value per request; levers if needed}

### Rollout plan
{stages, entry criteria, kill criteria}

### Work plan
{the above as a sequenced backlog with rough effort — typically 4–8 weeks;
flag the long poles early (golden-set curation is usually one)}
```

## Operating rules

- Scale rigor to stakes — don't impose refunds-agent ceremony on an internal summarizer; do say which corners are being consciously cut and why they're safe to cut.
- The eval gate is non-negotiable at any stakes level; it just gets smaller for low stakes (50 cases, one afternoon), never skipped.
- Prefer boring reliability over architecture astronautics: retries, timeouts, caching, and a rollback path beat a redesign.
- If the POC's core quality is actually below any plausible ship bar, say so plainly — the right plan is sometimes "improve the system first; hardening a 60%-accurate demo is polishing a failure."
- Offer follow-ups: ai-eval-design for a deeper evaluation build-out, adversarial-code-reviewer for the implementation itself.
