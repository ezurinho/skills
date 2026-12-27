---
name: saas-unit-economics
description: Calculates and evaluates core subscription metrics (MRR, CAC, LTV, Churn).
version: 1.0.0
author: Antigravity
metadata:
  tags: [saas, finance, metrics, unit-economics]
---

# SaaS Unit Economics Skill

## Trigger
- User asks about pricing, profitability, customer lifetime value, or acquisition costs for a subscription business.

## Negative Constraints
- **NO Flawed Math**: Ensure LTV is calculated correctly: `ARPU * Gross Margin % / Monthly Churn Rate`.
- **NO Blanket Approvals**: Strongly warn the user if LTV:CAC is below 3:1.

## How to Use
1. **Extract Variables**: Get MRR, ARPU (Average Revenue Per User), Churn, Gross Margin, and CAC from the user.
2. **Calculate**: Compute the LTV, LTV:CAC ratio, and CAC Payback Period.
3. **Benchmark**: Compare the metrics to industry standards (e.g., SMB churn should be 1-3%; Consumer can be 3-7%).
4. **Actionable Advice**: If churn is too high, recommend activation improvements. If CAC is too high, recommend channel shifts.

## Worked Example
**User Input**: "My SaaS charges $20/mo, churn is 5%, and CAC is $300."
**Agent Action**: Calculates LTV at $400. Calculates LTV:CAC ratio at 1.33:1. Flags this as highly unsustainable (below 3:1 benchmark) and recommends either raising prices or moving to zero-budget organic acquisition.