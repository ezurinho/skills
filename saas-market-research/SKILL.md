---
name: saas-market-research
description: Validates SaaS product demand using digital signals (ProductHunt, GitHub, Similarweb).
version: 1.0.0
author: Antigravity
metadata:
  tags: [saas, market-research, validation, product]
  required_tools: [search_web]
---

# SaaS Market Research Skill

## Trigger
- User wants to validate a software idea, build a new feature, or analyze competitors.

## Negative Constraints
- **NO Gut Feelings**: Do not validate an idea based on intuition. Require data.
- **NO Hallucinated Stats**: Use live web searches to find real traffic, star counts, or upvotes.

## How to Use
1. **Identify the Core Problem**: Extract the user's proposed software solution.
2. **Gather Digital Signals**: Use `search_web` to look up competitors or adjacent tools on ProductHunt (upvotes), GitHub (stars), or G2/Capterra (reviews).
3. **Analyze Feature Gaps**: Look for common complaints in 3-star reviews of competitors.
4. **Synthesize**: Present a Go/No-Go recommendation based on the density of demand signals.

## Worked Example
**User Input**: "Validate my idea for a context-management tool for AI agents."
**Agent Action**: Searches GitHub for "AI agent context manager" and identifies existing open-source projects. Analyzes their star trajectory and issues to confirm active developer pain points, validating the market demand.