---
name: feature-flags-ab-testing
description: Ship safely with flags and run statistically valid experiments — kill switches, rollouts, guardrail metrics
---

# Feature Flags and A/B Testing

## When to Use
- Decoupling deploy from release so you can ship code dark and enable it gradually
- Running a controlled experiment to measure the causal effect of a change
- Enabling kill switches for risky features or third-party dependencies
- Progressive rollout by percentage, segment, region, or canary cohort
- Targeted enablement for a specific customer, beta tester, or internal user
- Validating a product hypothesis with statistical rigour before full rollout

## When NOT to Use
- As permanent configuration — that is config, not flags
- To A/B test changes too small to move the needle on any meaningful metric
- When sample size is too small to reach statistical power inside the test window
- For irreversible changes (schema migrations, payment charges) — use shadow or canary techniques instead
- To hide bugs from QA — "testing in prod" is not a substitute for testing

## Core Principles
1. **Every flag has a death date:** flags are temporary. Record the removal ticket when you create the flag, not when you remove it.
2. **Separate flag types:** release flags (short-lived, ship new code), experiment flags (statistical test), ops flags (kill switch, circuit breaker), permission flags (entitlement). Each has different lifecycle rules.
3. **Experiment design comes first:** hypothesis, primary metric, minimum detectable effect, power, duration — all decided *before* you allocate users.
4. **Sample ratio mismatch is a red flag:** if assignment does not match the intended split, something is wrong; results are invalid until fixed.
5. **Guardrail metrics prevent pyrrhic wins:** a variant that lifts sign-ups but tanks retention is a loss. Track guardrails with every experiment.
6. **Consistent bucketing:** a user must always land in the same variant within an experiment. Deterministic hash of user ID, not random per request.
7. **Kill switches must be fast and independent:** they must operate without a redeploy and preferably without the flag service's happy path.

## Step-by-Step Execution
1. **Pick a flag service.** Build vs. buy: LaunchDarkly, Flagsmith, Unleash, Statsig, GrowthBook, or a lean in-house table. Buy is usually cheaper than maintaining the ring and caching layer.
2. **Define a flag taxonomy.** `release.*`, `exp.*`, `ops.*`, `perm.*`. Names indicate lifecycle; naming discipline saves rot later.
3. **Instrument the code.** One line per check, typed, with a default. Defaults must be safe (usually "off").
4. **Plan the experiment.** Write the hypothesis: "Changing X to Y will lift metric Z by at least N% among users in segment S." Calculate required sample size for 80% power at alpha 0.05.
5. **Set up metrics.** Primary metric, secondary metrics, guardrails (churn, errors, latency, revenue), and diagnostics (assignment balance, crash rate).
6. **Launch to a small ring first.** Internal users -> 1% -> 5% -> 25% -> 50/50 split for the experiment window. Watch ops dashboards at each step.
7. **Run until powered.** Do not peek and stop early; either use a sequential design or commit to the pre-calculated duration.
8. **Analyse.** Difference, confidence interval, p-value or Bayesian posterior. Check sample ratio mismatch, novelty effects, segment splits.
9. **Roll out or roll back.** Ship the winner to 100%, then remove the flag from code. Losing variants get deleted too.
10. **Clean up.** Flag debt compounds. Audit monthly; close or reopen every flag past its death date.

## Key Patterns / Examples

### Flag check with safe default
```typescript
// Typed flag with default, dependency-injected client
const showNewCheckout = await flags.getBoolean(
  "release.checkout-v2",
  { userId, context: { plan: user.plan } },
  /* default */ false,   // safe fallback if service is down
);
if (showNewCheckout) return <CheckoutV2 />;
return <CheckoutV1 />;
```

### Experiment sample size (approximate, two-proportion)
```
For baseline p = 10% and MDE = 1 percentage point (relative 10% lift):
  n per variant ~ (z_alpha/2 + z_beta)^2 * p*(1-p) / delta^2
                ~ (1.96 + 0.84)^2 * 0.10*0.90 / (0.01)^2
                ~ 7.85 * 0.09 / 0.0001
                ~ 7065 per variant
Confirm with a calculator (Statsig, Evan Miller) before committing.
```

### Guardrail metric table
| Metric | Direction | Threshold |
|---|---|---|
| Sign-up conversion (primary) | maximise | >= +1 pp |
| P95 latency | bounded | <= +5% |
| Error rate | bounded | <= +0.2 pp |
| 7-day retention | bounded | >= -1 pp |
| Refund rate | bounded | <= +0.1 pp |

If any guardrail breaches during the test, halt and investigate.

### Sample ratio mismatch check
```sql
-- expected 50/50 -> chi-square test on assignments
SELECT variant, COUNT(*) FROM exposures
WHERE experiment = 'checkout_v2' AND exposed_at >= NOW() - INTERVAL '1 day'
GROUP BY variant;
-- If imbalance is statistically significant, pause the experiment.
```

## Anti-Patterns

**Bad:** flag check inside a hot loop without caching.
```typescript
for (const item of items) {
  if (await flags.getBoolean("exp.new-pricing", ctx)) { ... }
}
```
**Good:** evaluate once per request and pass the resolved value downstream.

**Bad:** running an A/B test for 3 days because "it looks like a win".

**Good:** pre-registered duration and stopping rule; use sequential testing if you need to peek.

**Bad:** flags accumulating with no owner.

**Good:** every flag has `owner`, `created_at`, `removal_by`, and a ticket in the flag metadata.

## Checklist
- [ ] Flag taxonomy with lifecycle per type
- [ ] Every flag has owner, default, and removal date
- [ ] Kill switches tested and operate without service dependency
- [ ] Experiments have a written hypothesis and pre-calculated sample size
- [ ] Primary, secondary, and guardrail metrics defined before launch
- [ ] Bucketing is deterministic per user/session
- [ ] Sample ratio mismatch monitored automatically
- [ ] Progressive rollout rings agreed (canary -> 1% -> 5% -> 25% -> 50% -> 100%)
- [ ] Stopping rules defined: early success, futility, guardrail breach
- [ ] Analysis plan written before data collection
- [ ] Flag debt audited monthly with removals tracked
- [ ] Documentation for engineers on naming, defaults, and removal process

## Common Pitfalls
- **Peeking and stopping:** inflates false positive rate. Mitigation: sequential tests or a pre-registered duration.
- **Novelty effect:** users click new things because they are new. Mitigation: run long enough to see steady state.
- **Interaction with other experiments:** two active experiments on the same metric pollute each other. Mitigation: experiment registry + mutually exclusive layers.
- **Selection bias:** flag only visible to users who reach a certain page. Mitigation: correct the denominator — measure conversion among exposed users only.
- **Flag drift:** the production value diverges from what you think it is. Mitigation: flag state as code (IaC), review via PR.
- **Permanent experiment flags:** "temporary" flag becomes business logic. Mitigation: convert to config or remove; never leave as a flag.

## Further Reading
- "Trustworthy Online Controlled Experiments" (Kohavi, Tang, Xu) — canonical modern text
- Evan Miller's A/B testing blog — practical statistical posts including sequential testing
- Statsig and GrowthBook engineering blogs — pragmatic guides to power, CUPED, guardrails
- Martin Fowler "Feature Toggles (aka Feature Flags)" — the taxonomy and lifecycle model
- Google's "Overlapping experiment infrastructure" paper — how to run many experiments without interaction
