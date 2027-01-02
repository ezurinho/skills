---
name: ai-evaluation-testing
description: Use when evaluating LLM systems — golden sets, LLM-as-judge, regression, A/B, offline vs online
---

# AI Evaluation and Testing

## When to Use
- Shipping an LLM feature and needing objective quality signals before and after release
- Changing prompts, models, or retrieval pipelines and guarding against regressions
- Comparing two candidate models or prompts on the same workload
- Moving from "looks good on five examples" to a statistical claim about quality
- Diagnosing why quality dropped after a deploy
- Setting up guardrails against hallucination, toxicity, or policy violations

## When NOT to Use
- Deterministic code paths — use unit tests, not eval harnesses
- Tasks where "correctness" is meaningless (pure creative generation with no success criteria) — use human review
- Prototype throwaway scripts with no production impact

## Core Principles
1. **Evaluation is a product:** build it as carefully as the feature it measures.
2. **Offline first, online second:** a robust offline golden set is the minimum; online metrics validate real-world impact.
3. **Measure what the user cares about:** task success, not BLEU scores or embedding similarity, unless those correlate.
4. **Use LLM-as-judge with care:** judges have biases; calibrate them against human labels.
5. **Statistical significance matters:** 10 examples is a vibe, 200 is a signal, 1000+ is a claim.
6. **Separate capability from regression tests:** capability eval probes limits; regression eval catches drift.
7. **Version everything:** prompt, model, retrieval config, dataset, judge — all pinned.

## Step-by-Step Execution
1. Define success metrics: exact match, structured field accuracy, rubric score, user-facing outcome.
2. Build a golden set: start with 50 curated examples (mix easy, hard, adversarial) with expected outputs or rubrics.
3. Implement an offline runner that takes a prompt/model/config and produces a score per example.
4. For subjective tasks, build an LLM-as-judge with a rubric; calibrate by comparing against 30 human-labelled examples.
5. Wire the runner into CI: fail the build if top-line metric drops more than a set threshold.
6. Track eval results per commit in a dashboard so regressions are visible across time.
7. For production, log inputs and outputs (with consent/redaction) and sample them into an online eval queue.
8. Run online metrics: thumbs up/down, task completion, edit distance on user corrections, abandonment rate.
9. Run A/B tests when changing prompts or models; use sequential testing to stop early on clear winners or losers.
10. Post-mortem failures: cluster by type, add representative cases to the golden set, and close the loop.

## Key Patterns / Examples

```python
# Golden set entry
@dataclass
class EvalCase:
    id: str
    input: dict
    expected: dict | None       # for exact-match tasks
    rubric: str | None          # for subjective tasks
    tags: list[str]             # e.g. ["adversarial", "long-input", "edge-case"]

# Offline runner
def run_eval(suite: list[EvalCase], prompt_version: str, model: str) -> EvalResult:
    rows = []
    for case in suite:
        output = run_feature(case.input, prompt_version, model)
        score = score_case(case, output)
        rows.append({"id": case.id, "score": score, "output": output})
    return EvalResult(prompt_version, model, rows, aggregate(rows))

# LLM-as-judge rubric
JUDGE_PROMPT = """
You are a strict evaluator. Score the candidate answer from 1-5 on:
- factual accuracy vs the reference
- completeness
- format compliance

Return JSON: {"accuracy": int, "completeness": int, "format": int, "reasoning": string}

<question>{question}</question>
<reference>{reference}</reference>
<candidate>{candidate}</candidate>
"""

# CI gate
def ci_gate(current: EvalResult, baseline: EvalResult) -> None:
    if current.pass_rate < baseline.pass_rate - 0.02:
        raise SystemExit(f"eval regression: {baseline.pass_rate:.2%} -> {current.pass_rate:.2%}")
```

## Anti-Patterns

**Bad:**
```python
# "I tested it on three examples and it looked good"
assert "paris" in answer.lower()
```

**Good:**
```python
# Structured runner with a sized golden set and CI threshold
result = run_eval(load_suite("v3"), prompt_version="2025-04", model="m")
assert result.pass_rate >= 0.85
```

**Bad:** Using an unreviewed LLM judge as ground truth.
**Good:** Calibrating the judge against human labels, reporting agreement, and flagging disagreements.

## Checklist
- [ ] Golden set of at least 50 labelled cases, covering edge and adversarial inputs
- [ ] Offline runner produces reproducible scores with pinned versions
- [ ] LLM-as-judge calibrated against human labels
- [ ] CI gate fails on regression beyond a defined threshold
- [ ] Per-commit eval history dashboard
- [ ] Online metrics instrumented (thumbs, completion, edits)
- [ ] A/B framework with significance testing
- [ ] Redaction and consent policy for logging user inputs
- [ ] Failure clustering workflow and feedback loop into the golden set
- [ ] Separate capability vs regression suites
- [ ] Latency, cost, and quality tracked together
- [ ] Ownership: one team owns the eval pipeline

## Common Pitfalls
- **Golden set drift** — the set no longer reflects production; refresh quarterly.
- **Judge bias** — LLM judges prefer longer or their-own-family outputs; compare multiple judges.
- **Metric gaming** — optimising a proxy until it loses correlation with real outcomes; watch both.
- **Ignoring cost and latency** — a better model that is 5x the price may not ship.
- **No baseline** — without a recorded baseline, you cannot claim improvement.
- **Small sample claims** — 20 examples cannot prove a 2% improvement; compute confidence intervals.

## Further Reading
- Hamel Husain's blog — practical LLM evaluation for product teams
- OpenAI Evals and Anthropic evaluation documentation — reference frameworks
- "Who Validates the Validators?" and papers on LLM-as-judge calibration
- Eugene Yan's writing on evaluation and online metrics
- Braintrust, Langfuse, and LangSmith documentation — hosted eval tooling reference architectures
