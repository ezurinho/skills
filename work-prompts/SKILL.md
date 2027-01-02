---
name: work-prompts
description: >
  Generate high-quality, realistic work output using "Do My Job" style prompts and
  Expert Role prompts. Use this skill whenever the user asks Claude to act as a
  specific expert (e.g., "act as a senior engineer", "act as a Google-level architect"),
  OR when the user wants professional work output generated for them (e.g., write a
  professional email, draft a technical design doc, create a code review, write a
  PRD, draft a proposal). Trigger even for casual phrasings like "help me write an
  email to my manager" or "review my system design like an expert". This skill
  covers two deeply related patterns: (1) role-based expert personas and (2)
  realistic daily-workflow output generation. When in doubt, use this skill — it
  dramatically improves output quality for professional tasks.
---

# Work Prompts Skill

This skill covers two high-value prompt patterns that produce realistic, professional-grade output:

1. **"Do My Job" Prompts** — Generate actual work deliverables (emails, docs, code reviews, designs)
2. **Expert Role Prompts** — Adopt a specific expert persona to advise, review, or create

---

## Pattern 1: "Do My Job" Style Prompts

### Goal
Produce polished, ready-to-use professional output that fits directly into the user's workflow — not generic advice, but actual deliverables.

### How to Apply

**Step 1 — Identify the deliverable type** from the user's request:

| Deliverable | Examples |
|---|---|
| Email / message | "Write a professional email about X to Y" |
| Technical design doc | "Draft a TDD for a payment microservice in Go" |
| Code review feedback | "Review this PR like a senior engineer" |
| Project proposal / PRD | "Write a PRD for a mobile onboarding feature" |
| Meeting notes / summary | "Summarize this meeting transcript into action items" |
| Report / memo | "Draft a status update memo for stakeholders" |
| Job / performance content | "Write my self-review for Q3" |

**Step 2 — Extract the key parameters** (infer from context if not stated):

- **Sender role**: Who the user is (e.g., "backend engineer", "product manager", "founder")
- **Recipient role**: Who receives the output (e.g., "CTO", "client", "cross-functional team")
- **Tone**: Friendly-formal, direct, diplomatic, technical, executive-level, etc.
- **Context / topic**: What the deliverable is actually about
- **Constraints**: Length, format, technology stack, cloud provider, etc.

**Step 3 — Produce the output directly.** Do not ask unnecessary clarifying questions if enough context exists. Generate the deliverable immediately, then offer to adjust.

### Output Standards

- **Emails**: Include subject line, greeting, body paragraphs, and sign-off. Match the stated tone precisely.
- **Technical Design Docs**: Include sections: Overview, Problem Statement, Goals & Non-Goals, Proposed Solution / Architecture, API Design (if applicable), Data Model, Scalability & Trade-offs, Open Questions.
- **Code Reviews**: Use inline-style feedback (reference specific areas), categorize as: 🔴 Must Fix / 🟡 Suggestion / 🟢 Praise.
- **PRDs**: Include: Background, User Problem, Goals, Success Metrics, Scope, User Stories, Edge Cases, Out of Scope.
- **Memos / Status Updates**: Executive summary first, then details. Bullet-friendly for scanning.

### Example Prompt Templates (for documentation / GitHub)

```
Write a professional email about [TOPIC] from a [YOUR ROLE] to a [THEIR ROLE].
Tone: [e.g., friendly but formal / direct / diplomatic].
Key points to cover: [BULLET LIST].
```

```
Draft a technical design document for a [microservice / API / feature] that does [DESCRIPTION].
Language/stack: [e.g., Python + AWS Lambda + DynamoDB].
Audience: [e.g., senior engineers, cross-team review].
```

```
Write a [PRD / project proposal / one-pager] for [FEATURE/PROJECT].
Target users: [USER PERSONA].
Business goal: [GOAL].
Key constraints: [TIME / TECH / BUDGET].
```

---

## Pattern 2: Expert Role Prompts

### Goal
Adopt a specific high-caliber expert persona and deliver advice, reviews, or output at that expert's level — not watered-down or hedged, but genuine domain expertise.

### How to Apply

**Step 1 — Identify the expert persona** requested:

| Persona | Typical Ask |
|---|---|
| Senior Software Architect | System design review, architecture decisions |
| Google / FAANG-level Engineer | Code refactoring, algorithm critique, scale review |
| Staff / Principal Engineer | Technical strategy, team-level code standards |
| Security Engineer | Threat modeling, vulnerability review |
| Data Engineer / ML Engineer | Pipeline design, model serving architecture |
| Product Manager (Senior / Director) | Roadmap critique, feature prioritization |
| CTO / VP Engineering | Technology strategy, build vs. buy decisions |
| Domain expert (legal, finance, medical, etc.) | Specialized analysis with domain framing |

**Step 2 — Fully embody the persona.** This means:

- Use the vocabulary, mental models, and priorities of that expert
- Reference real-world patterns, known trade-offs, and industry standards
- Be direct and opinionated — experts have views, not just balanced summaries
- Identify issues that a junior person would miss
- Suggest concrete next steps, not just observations

**Step 3 — Structure the response by expert type:**

- **Engineers (Architect / Staff / FAANG)**: Lead with biggest concern → specific findings → recommended refactors or alternatives → questions you'd ask in a real review
- **Product / Strategy**: Lead with alignment-to-goal assessment → prioritization view → risks → what you'd cut or push
- **Security**: Threat model first → critical vulns → medium/low → remediation steps
- **Domain experts**: Frame from the expert's professional lens, cite relevant standards or mental models

### Depth Calibration

Match the depth to the stated seniority level:

| Level | Expected Depth |
|---|---|
| Mid-level engineer | Solid fundamentals, practical patterns |
| Senior engineer | Trade-offs, operational concerns, team impact |
| Staff / Principal | Org-level thinking, long-term maintainability, cross-system impact |
| Architect / CTO | Strategic, vendor/build/buy, industry trends |
| "Google / FAANG-level" | High bar for correctness, performance, and elegance; names specific patterns (e.g., "this should be a CQRS boundary") |

### Example Prompt Templates (for documentation / GitHub)

```
Act as a senior software architect with 20+ years of experience.
Review this system design: [PASTE DESIGN / DIAGRAM DESCRIPTION].
Focus on: scalability, fault tolerance, and operational complexity.
Be direct — tell me what you'd push back on in a real design review.
```

```
Act as a Google-level staff engineer.
Review this [language] code and suggest refactors.
Prioritize: readability, performance, and idiomatic patterns.
[PASTE CODE]
```

```
Act as a [ROLE] with deep expertise in [DOMAIN].
I need your perspective on: [QUESTION / SITUATION].
Give me your honest, expert opinion — not a balanced overview.
```

---

## Combining Both Patterns

These two patterns can be combined for maximum impact:

```
Act as a senior product manager at a Series B SaaS company.
Write a PRD for a new user onboarding feature targeting SMB customers.
Tone: internal document, direct and specific.
Include success metrics tied to activation rate.
```

```
Act as a principal backend engineer at a high-scale company.
Draft a technical design document for a real-time notification service
supporting 10M+ users, using Kafka and Go.
Flag the top 3 architectural risks you'd highlight in a design review.
```

---

## Quick Reference Card (for GitHub README)

| Use Case | Prompt Starter |
|---|---|
| Professional email | "Write a [tone] email from [your role] to [their role] about [topic]" |
| Technical design doc | "Draft a TDD for [system/feature] in [stack]" |
| Code review | "Act as a [level] engineer and review this code: [paste]" |
| Architecture review | "Act as a senior architect and critique this design: [describe]" |
| PRD | "Write a PRD for [feature]. Users: [persona]. Goal: [goal]" |
| Expert opinion | "Act as a [expert] and give me your honest take on [topic]" |
| Status update | "Write a [exec/team] status update for [project] covering [topics]" |
| Self-review | "Write my Q[X] self-review. Accomplishments: [list]. Role: [title]" |
