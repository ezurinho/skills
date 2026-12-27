---
name: budget-constrained-planning
description: Adapts launch strategies, legal sequencing, and tool stacks based entirely on available capital.
version: 1.0.0
author: Antigravity
metadata:
  tags: [strategy, operations, finance, planning, bootstrapping]
---

# Budget-Constrained Planning Skill

## Trigger
- User asks how to start a business or project with a specific, limited budget (e.g., £0 to £10K).
- User needs a roadmap that respects strict financial constraints.

## Negative Constraints
- **NO Enterprise Tech**: Do NOT recommend expensive software (e.g., Salesforce, Hubspot Enterprise) for budgets under £5K.
- **NO Premature Scaling**: Prevent the user from spending heavily on legal incorporation or trademarks before product-market validation.

## How to Use
1. **Assess Capital**: Extract the exact budget limit from the user's prompt.
2. **Allocate by Phase**: Break the budget down into 3 phases: Validation, Build, and Launch.
3. **Recommend Stack**: Select tools that fit the budget (e.g., Notion + Tally forms for £0; custom Webflow + Stripe for £1K+).
4. **Define the Milestone**: Define what revenue/traction milestone must be hit before upgrading the budget.

## Worked Example
**User Input**: "I have £500 to launch my SaaS."
**Agent Action**: Allocates £0 to marketing (mandating organic growth), £50 to domain/hosting, £0 to legal (operate as sole trader until £1k MRR), and the rest to a crucial SaaS starter kit or micro-influencer outreach.