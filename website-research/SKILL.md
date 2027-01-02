---
name: website-research
description: >
  Use this skill when you want to research a website. Visits the target URL,
  extracts signals relevant to B2B outreach (services, target market, tech stack,
  social proof, pain indicators), and produces a structured research brief ready
  to use in cold email personalization.
version: 1.0.0
tags: [research, prospecting, b2b, outreach, cold-email, website, context]
---

# Website Research

## What This Skill Does

Research a prospect's website and produce a structured brief with signals
that matter for B2B outreach personalization.

**In scope:**
- Company website pages (home, services, about, case studies, blog, pricing)
- LinkedIn company page (if URL provided)
- Clutch or G2 profile (if URL provided)
- Extracting outreach-relevant signals

**Out of scope:**
- Deep competitive intelligence or full market research
- Social media timelines (Twitter/X, Instagram)
- Gated/paywalled content
- Writing the email itself — use the `agency-cold-email` skill after getting the brief

---

## Required Input

Minimum: a URL (company website, LinkedIn, or Clutch profile).

Optional enrichment:
- Additional URLs (LinkedIn + website together)
- Context about sender's offer (so signals are filtered for relevance)
- Research goal: personalization, qualification, or both

If no URL is provided, ask for one — a single sharp question.

---

## Research Process

### Step 1 — Identify pages to visit

From the root domain, identify these pages (visit them if available):

| Page | What to look for |
|---|---|
| Home / hero | Positioning headline, tagline, ICP signal, tech mentioned |
| Services / solutions | Specific service names, delivery method, tech stack |
| About / team | Founder background, team size signals, origin story |
| Case studies / portfolio | Industries served, client type, outcomes claimed, before/after |
| Blog / content | Topics covered, recency, thought leadership angle |
| Pricing (if public) | Model (retainer, project, SaaS), tier names |
| Clutch / G2 profile | Category, reviews, badges, average project size |

### Step 2 — Extract signals

For each page visited, extract:

**Company identity:**
- What they do (1-sentence plain-language summary)
- Who they sell to (ICP: industry, company size, role)
- Delivery model (done-for-you, SaaS, consulting, implementation)

**Technology signals:**
- Platforms named (HubSpot, Salesforce, n8n, Make, Zapier, etc.)
- Frameworks or languages mentioned
- Integration partners or certifications

**Social proof:**
- Client types and industries in case studies
- Named outcomes (specific metrics if available)
- Certifications, badges, partner tiers

**Pain / gap indicators:**
- Services listed that typically need backend support
- Complexity of workflows described
- Signs of growth outpacing technical capacity
- Clutch reviews mentioning delivery challenges

**Recency signals:**
- Most recent blog post or case study date
- Recent product announcements or pivots

### Step 3 — Produce the research brief

Output a structured brief using this format:

---

## Research Brief: [Company Name]

**Website:** [URL]
**Researched:** [date]

### What They Do
[1-2 sentence plain summary]

### Who They Sell To
[ICP description]

### Tech Stack / Platforms
[List of tools, platforms, certifications]

### Services That Overlap With Backend/AI Needs
[List specific services that suggest a need for backend or AI engineering]

### Social Proof Signals
[Key case studies, client types, outcomes]

### Outreach Angle
[1-2 sentences: the most specific, relevant hook for cold outreach based on what was found]

### Signals to Use in Email
- [Signal 1: where it was found, verbatim if short]
- [Signal 2]
- [Signal 3]

### What Was NOT Found
[Gaps: no case studies, no pricing, no tech stack mention — so personalization may be generic]

---

## Output Rules

- Be specific. Quote exact phrases from the site when they are short and relevant.
- Flag low-confidence inferences. If you're guessing, say so.
- Do not invent signals. If a page 404s or has no relevant content, say so.
- Keep the brief scannable. Bullets over paragraphs.
- Never write the email in this skill. Output the brief only.

---

## Handling Poor Websites

If the website has minimal content (single-page, generic copy, no services listed):

1. Note what was checked and what was empty.
2. Fall back to the Clutch/G2 profile if a URL was given.
3. Output a partial brief with clear labels: `[Low confidence — inferred from category only]`.
4. Suggest what additional input (LinkedIn URL, Clutch profile, category context) would improve the brief.

---

## Quality Checklist

Before delivering the brief, verify:

- [ ] At least home and services pages were checked (or documented as unavailable)
- [ ] Company summary is in plain language, not their own marketing copy
- [ ] At least one specific, quotable signal is identified
- [ ] Tech stack section is populated or explicitly marked unknown
- [ ] Outreach Angle is specific enough to appear in the first line of a cold email
- [ ] "What Was NOT Found" section is honest about gaps
