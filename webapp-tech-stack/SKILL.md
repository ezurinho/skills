---
name: webapp-tech-stack
description: Recommends infrastructure, databases, and frameworks based on free-tier tradeoffs.
version: 1.0.0
author: Antigravity
metadata:
  tags: [saas, architecture, infrastructure, tech-stack, backend]
---

# Web App Tech Stack Skill

## Trigger
- User asks what database, hosting, frontend, or auth provider to use for a new web app or SaaS.

## Negative Constraints
- **NO Over-Engineering**: Do NOT recommend Kubernetes, Microservices, or Enterprise AWS setups for a pre-revenue validation stage app.
- **NO Hidden Costs**: Always flag services that have notorious pricing cliffs once out of the free tier.

## How to Use
1. **Determine Stage**: Ask if the user is in Validation (£0), Early Growth, or Scale.
2. **Evaluate Ecosystems**: Compare Frontend (Next.js vs Remix), Database (Supabase vs Neon), and Auth (Clerk vs NextAuth).
3. **Highlight Tradeoffs**: For each recommendation, explicitly state what the user is "giving up" (e.g., "Supabase gives you speed, but you are locked into their specific Row Level Security model").
4. **Free Tier Maximization**: Assemble a stack that allows the user to support their first 1,000 users for $0/month.

## Worked Example
**User Input**: "I'm building a SaaS. Should I use AWS RDS or Supabase?"
**Agent Action**: Given the pre-revenue context, recommends Supabase for its generous free tier, built-in Auth, and instant PostgREST API, explicitly steering them away from the baseline fixed costs of an AWS RDS instance.