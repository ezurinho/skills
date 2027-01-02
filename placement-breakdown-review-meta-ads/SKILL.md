---
name: placement-breakdown-review-meta-ads
description: Reviews Meta Ads placement, platform, and device breakdown exports to identify inefficient placements, creative-format mismatches, cheap traffic traps, and placement-specific next actions. Use when blended performance hides where results are coming from.
---

# Placement Breakdown Review - Meta Ads

## Use this skill when

The user wants to understand whether placements are helping or hurting Meta Ads performance.

Common user requests:

- "Review placement performance."
- "Is Audience Network wasting spend?"
- "Instagram Reels gets clicks but no conversions."
- "Should we exclude any placements?"

## Required input

Minimum useful data:

- Placement breakdown export.
- Campaign and ad set performance.
- Campaign objective and optimization event.
- Date range: ideally 14-30 days.

Recommended columns:

- campaign
- ad set
- placement
- platform
- device
- spend
- impressions
- reach
- frequency
- CPM
- clicks
- CTR
- CPC
- conversions / results
- cost per result
- conversion value / ROAS

Optional:

- Creative format per placement.
- Video retention or thumb-stop proxy metrics.
- Landing page conversion rate by placement.

## Before analysis

1. Confirm the objective and optimization event.
2. Confirm whether the same creative is used across placements.
3. Ask whether placement controls are manual or Advantage+ placements are active.
4. Check conversion volume before recommending exclusions.
5. Treat cheap clicks as suspicious until outcome quality is known.

## Analysis workflow

1. Aggregate performance by placement, platform, and device.
2. Compare spend share to conversion or value share.
3. Identify placements with high spend and weak outcomes.
4. Check if the issue may be creative-format mismatch.
5. Distinguish low-quality traffic from low-volume uncertainty.
6. Recommend monitor, adapt creative, test exclusion, or no action.

For long breakdown CSVs, run `../scripts/placement_index.py` to compute spend share vs outcome share and the volume gate deterministically.

## Decision rules

Every threshold is a starting heuristic; recalibrate to the account and say which threshold you adjusted.

Volume gate first - "tiny spend" has a number:

- A placement gets a verdict only with at least 5% of spend or 10 conversions in the window [heuristic]. Below that it is marked "insufficient data" automatically, never judged.

When an exclusion test IS justified (the positive rule, not just the negations):

- CPA above 2x the blended account CPA at 10+ conversions, after a placement-adapted creative has been tried or ruled out [heuristic], OR
- Material spend (10%+ share) with zero conversions after the conversion lag window closed, OR
- Outcome share less than a third of spend share sustained across two consecutive windows [heuristic].

When it is NOT an exclusion case:

- High CTR + low CVR points at intent or landing page mismatch: test placement-specific creative or the landing page first.
- Low CPM alone is never a reason to keep a placement; low CPA on the business KPI is.
- Under Advantage+ placements, name the tradeoff: excluding placements constrains delivery optimization; recommend it only with the evidence above.

## Output format

### Placement verdict

One paragraph summary.

### Placement table

| Placement | Spend share | Outcome share | Issue | Recommended action | Confidence |
|---|---:|---:|---|---|---|

### Creative notes

Placement-specific creative adjustments.

### Missing data

What would improve confidence.

## Practical example

Illustrative made-up account, not a real advertiser.

Input: placement breakdown, one window. Spend $8,000, 120 conversions, blended CPA $67. Reels: 31% of spend ($2,480), 45% of clicks, 11 conversions (9%). CPM is low, CTR is high, landing page conversion is weak.

| Check | Result |
|---|---|
| Volume gate | 31% of spend, above the 5% gate, so Reels gets a verdict |
| CPA | $225 against $67 blended, over 2x, with 11 conversions (10+ met) |
| Outcome share vs spend share | 9% vs 31%, under a third of spend share, in one window only |
| Placement-adapted creative | not yet tried |

Verdict: not an exclusion case yet. High CTR with weak page conversion points at intent or landing page mismatch. Test Reels-specific creative and review the landing page first. Reread after a second window. Excluding Reels under Advantage+ placements constrains delivery, so it needs the evidence above and approval.

## Guardrails

- Do not recommend excluding placements only on CTR or CPC.
- Do not optimize for cheap traffic.
- Do not generalize from tiny spend.
- Do not override Advantage+ placements without explaining the tradeoff.
- Do not make placement changes directly.
