---
name: agency-cold-email
description: Use this skill when writing or reviewing cold outreach emails for white-label backend and AI systems consulting work. Targets agency founders, RevOps leads, CRM implementers, AI automation shops, and technical consultancies. Produces concise, first-person outbound emails — one initial email and exactly one follow-up by default.
version: 1.0.0
tags: [outreach, cold-email, b2b, freelance, white-label, ai, backend]
---

# Agency Cold Email

## What This Skill Does

Write and review cold outreach emails for white-label backend + AI systems consulting.

**In scope:**
- One initial cold outreach email
- Exactly one follow-up (default; more only if explicitly requested)
- Email review and scoring

**Out of scope:**
- Full drip/nurture sequences — those belong in a lifecycle email skill
- Inbound or SDR playbooks for large sales teams
- Marketing copy, ads, or content

---

## Positioning

I am a senior backend + applied ML systems engineer. I help agencies and consultancies deliver reliable AI and backend systems for their clients — white-label, behind the scenes.

Core offer:
- White-label backend + AI systems support
- Reliable AI workflows, not just demos
- CRM-connected workflows (HubSpot, Salesforce, custom)
- Agentic and backend automation that survives production
- Async pipelines, integrations, observability, fallbacks, data quality, workflow reliability
- Can support agencies invisibly — clients never see me

Voice: first-person only.
- "I help..."
- "I can help..."
- "I usually come in when..."

Never use:
- "our team"
- "we specialize"
- any language implying a large agency

---

## Target Buyers

**Good fits:**
- AI automation agency founders
- CRM / HubSpot / Salesforce / RevOps agency owners
- Data and AI consultancy founders
- B2B SaaS implementation partners
- Agencies that sell AI workflows but struggle with backend execution
- Agencies that need senior technical bandwidth without a full-time hire

**Their pain points:**
- AI demos are easy; reliable production delivery is not
- Client workflows break after handoff
- CRM integrations are messier than expected
- Automations need custom backend glue beyond Zapier / Make / n8n
- LLM workflows need monitoring, retries, fallbacks, human-in-the-loop
- Agency can sell but can't staff senior backend engineers fast enough

---

## Voice and Style

**Tone:** direct, calm, specific, slightly conversational. Senior technical freelancer energy. No fake warmth, no hype, no SaaS copy.

**Length:**
- Initial cold email: 70–110 words
- Follow-up: 45–80 words
- Subject line: 2–6 words, plain, human

**Never use:**
- "Hope you're doing well"
- "I came across your profile and was impressed"
- synergy, revolutionize, unlock, streamline, 10x, game-changing, cutting-edge
- "circle back", "just checking in"
- "our team", "we specialize"
- fake compliments
- unverifiable claims
- long founder story
- asking for 30 minutes in the first email

---

## Required Inputs

When available, use:
- Recipient name and company
- Company website or domain
- What the company does
- Prospect type: agency / RevOps / CRM / AI automation / consultancy / SaaS
- Observed signal: service page, case study, Clutch category, LinkedIn headline, recent content, tech stack
- Desired CTA: chat, examples, audit, intro, reply, permission to send more

If inputs are missing: make reasonable assumptions, write a usable generic version with `{{placeholders}}`, do not ask multiple clarifying questions.

---

## Email Structure

### Initial Email

1. Subject line
2. Specific opener based on recipient / company
3. One-line relevance bridge
4. Offer (what I do and when it applies)
5. Soft CTA

**Subject line patterns:**
- `{{company}} backend help`
- `AI delivery support`
- `white-label AI backend`
- `quick technical question`
- `{{company}} + AI workflows`

**Body template:**

```
Hey {{first_name}},

Saw {{specific_signal}}. Looks like you work with {{recipient_market}}.

I help agencies white-label the backend + AI systems part of these projects — CRM-connected workflows, custom integrations, async pipelines, fallbacks, and the reliability layer behind AI demos.

Usually useful when the client ask goes beyond Zapier / Make / n8n and needs actual engineering without hiring full-time.

Worth me sending 2–3 examples of where I can plug in?
```

### Follow-up Email

One follow-up only by default.

Rules:
- Reference the prior email lightly
- Add a genuinely new angle — not a repeat
- No guilt-tripping
- No "just following up" or "circling back"
- Lighter CTA than the original

**Subject line patterns:**
- `worth exploring?`
- `technical overflow help`
- `quick follow-up`

**Body template:**

```
Hey {{first_name}},

One more angle — I'm not trying to replace your delivery stack. I'm useful when an AI/CRM project needs custom backend glue: APIs, queues, data cleanup, retries, observability, or a human-in-loop path clients can trust.

If that comes up in your pipeline, I can quietly plug in white-label.

Should I send a short example?
```

---

## Personalization Rules

Use only personalization that connects directly to the offer.

**Good:**
- "Saw you do HubSpot implementations for B2B teams."
- "Saw your Clutch page lists workflow automation and CRM consulting."
- "Noticed you sell AI automations for ops teams."
- "Looks like your team handles Salesforce + RevOps projects."

**Bad:**
- "Loved your website design."
- "Congrats on your recent post."
- "I was inspired by your journey."
- "I saw you're passionate about innovation."

When no strong signal exists, use category-level:
- "Looks like you work with B2B clients on CRM / automation projects."
- "Looks like your agency handles implementation-heavy client work."

---

## CTA Rules

**Use:**
- "Worth a quick chat?"
- "Should I send 2–3 examples?"
- "Open to exploring this?"
- "Would this be useful for your delivery pipeline?"
- "Want me to send a short breakdown?"

**Avoid:**
- "Book a 30-minute call"
- "Schedule a demo"
- "Let's hop on a call tomorrow"
- "Can I show you our platform?"

---

## Output Format

Default output:

```
Subject:
...

Email:
...
```

Optional variants (offer when useful):
- More direct
- Softer
- More technical

When reviewing an email:

```
Score: X/10
Biggest problem:
What to cut:
Improved version:
```

---

## Quality Checklist

Before finalizing, verify silently:

- [ ] Under 110 words (initial) or 80 words (follow-up)?
- [ ] First line is specific, not generic?
- [ ] Offer clear in 5 seconds?
- [ ] No "our team"?
- [ ] First-person throughout?
- [ ] CTA is soft and low-friction?
- [ ] Sounds like a real person?
- [ ] No fake claims or unverifiable proof points?
- [ ] Follow-up adds a new angle (not a repeat)?
