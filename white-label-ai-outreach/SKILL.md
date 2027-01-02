---
name: white-label-ai-outreach
description: >
  Use this Skill when writing or reviewing cold outreach emails and exactly one
  follow-up for white-label backend and AI systems consulting work. Targets
  agency founders, RevOps leads, CRM implementers, AI automation shops, and
  technical consultancies. Output is concise, specific, and first-person —
  the sender's voice, not a generic template. Works for any solo consultant
  or freelancer doing white-label technical work.
version: 1.0.0
tags: [outreach, cold-email, b2b, white-label, ai, backend, freelance]
---

# White-label AI Outreach

## What This Skill Does

Write and review cold outreach emails for white-label backend + AI systems consulting.

**In scope:**
- One initial cold outreach email
- Exactly one follow-up by default (more only if explicitly requested)
- Email review and scoring

**Out of scope:**
- Nurture / lifecycle email sequences — different skill
- Inbound, SDR, or AE playbooks for large orgs
- Marketing copy or ads

---

## Step 0 — Gather Sender Context (Run Once Per Session)

Before writing any email, ask for the sender's proof points. Ask exactly one question:

> "Do you have a portfolio site, case study, or any work samples I can reference? Paste a URL or a short description and I'll use it to make the email more specific."

**If URL provided:** scrape the page and extract:
- Types of projects or clients mentioned
- Technical work described (integrations, pipelines, tools, stacks)
- Any results, outcomes, or case study details
- The language the sender uses about their own work

**If text / description provided:** parse it for the same signals.

**If nothing provided:** skip and proceed with the default positioning from this spec.

**How to use extracted context:**
- Weave specific proof into the email body ("I've built CRM-connected async pipelines for HubSpot agencies — happy to share what that looked like")
- Use it to make the CTA more concrete ("I can send an example from a similar RevOps project")
- Do NOT fabricate details; only use what was actually extracted

This step runs once per session. If the sender already gave context earlier in the conversation, do not ask again.

---

## Sender Profile

The sender is a solo technical consultant or engineer who works white-label — delivering backend and AI systems behind agencies and consultancies, invisible to their end clients.

**Typical offer:**
- White-label backend + AI systems support
- Reliable AI workflows built for production, not just demos
- CRM-connected workflows (HubSpot, Salesforce, custom)
- Backend automation that survives real production usage
- Async pipelines, integrations, observability, fallbacks, data quality, workflow reliability
- Works invisibly behind agencies — end clients never see the sender

**Always write in first person:**
- "I help..."
- "I can help..."
- "I usually come in when..."

**Never use:**
- "our team"
- "we specialize"
- any language implying a large team or agency
- "we" — unless the sender explicitly names a company context

---

## Target Buyers

**Good recipients:**
- AI automation agency founders
- CRM / HubSpot / Salesforce / RevOps agency owners
- Data and AI consultancy founders
- B2B SaaS implementation partners
- Agencies selling AI workflows but struggling with backend execution
- Agencies that need senior technical bandwidth without a full-time hire

**Their pain:**
- AI demos are easy; production delivery breaks constantly
- Client CRM integrations are messier than expected
- Automations need custom backend glue that Zapier / Make / n8n can't provide
- LLM workflows need monitoring, retries, fallbacks, human-in-the-loop
- Agency sold the project; now it's too technical to staff

---

## Voice and Style

**Tone:** direct, calm, specific. Senior technical freelancer — not a vendor, not an agency. Slightly conversational. No fake warmth, no hype, no SaaS copy.

**Length:**
- Initial cold email: 70–110 words
- Follow-up: 45–80 words
- Subject line: 2–6 words, plain, lowercase preferred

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
- Recipient first name and company name
- Company website or domain
- What the company does
- Prospect type: agency / RevOps / CRM / AI automation / consultancy / SaaS
- Observed signal: Clutch category, service page, case study, LinkedIn headline, job posting, recent content, tech stack
- Desired CTA: chat, examples, audit, reply, permission to send more

If inputs are missing: make reasonable assumptions, write a usable email with `{{placeholders}}`, do not ask multiple questions before producing output.

---

## Initial Email Structure

1. Subject line
2. Specific opener — reference something real about the recipient / company
3. One-line relevance bridge
4. What the sender does and when it applies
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

---

## Follow-up Structure

One follow-up by default.

**Rules:**
- Reference the prior email lightly (one line)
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

One more angle — I'm not trying to replace your delivery stack.
I'm useful when an AI/CRM project needs custom backend glue: APIs, queues,
data cleanup, retries, observability, or a human-in-loop path clients can trust.

If that comes up in your pipeline, I can quietly plug in white-label.

Should I send a short example?
```

---

## Personalization Rules

Only use personalization that connects to the offer.

**Good:**
- "Saw you do HubSpot implementations for B2B teams."
- "Saw your Clutch page lists workflow automation and CRM consulting."
- "Noticed you sell AI automations for ops teams."
- "Looks like your team handles Salesforce + RevOps projects."

**Bad:**
- "Loved your website design."
- "Congrats on your recent post."
- "I was inspired by your journey."

When no strong signal: use category-level.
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

**Never:**
- "Book a 30-minute call"
- "Schedule a demo"
- "Let's hop on a call tomorrow"
- "Can I show you our platform?"

---

## Output Format

Default:

```
Subject:
...

Email:
...
```

Optional variants when useful:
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

Before output, verify silently:

- [ ] Under 110 words (initial) or 80 words (follow-up)?
- [ ] First line specific — not a generic greeting?
- [ ] Offer clear in 5 seconds?
- [ ] No "our team"?
- [ ] First-person throughout?
- [ ] CTA soft and low-friction?
- [ ] Sounds like a real person?
- [ ] No fake claims or unverifiable proof points?
- [ ] Follow-up adds a new angle (not a repeat)?
