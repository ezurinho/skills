---
name: brain-interview
description: Use when the user wants to set up their company brain, onboard to these skills, or when any other skill reports that brain.md is missing. Interviews the user about their company and writes brain.md.
---

# Brain Interview

Build the user's `brain.md` — the company context file every other skill reads.

## Before starting

Check whether `brain.md` already exists in the working directory.

- **Exists:** show the current `## Company` section and ask whether to update it
  or start over. Never silently overwrite.
- **Absent:** proceed.

## The interview

Ask these eight questions **one at a time**. Wait for each answer. Never batch
them, and never present them as a numbered list up front — it reads as a form
and people abandon forms.

1. In one or two sentences, what does your company do and for whom?
2. What do you sell? Include names, what's included, and prices.
3. Who is your best customer? Company size, industry, and the job title you sell to.
4. Who is a bad fit — who do you turn down or wish you had?
5. Describe how your company sounds in three adjectives.
6. Paste two or three sentences of your own writing that sound right to you.
7. What tools do you use daily? CRM, email, billing, support, analytics.
8. What words, claims, or habits should never appear in your company's writing?

### Interview rules

- If an answer is thin, ask **one** follow-up, then move on. Do not interrogate.
- If the user says "skip", write `<!-- not provided -->` in that section and continue.
- Reflect answers back in your own words only when clarifying a genuine ambiguity.
- Write only what the user said. Do not enrich, infer, or smooth a thin answer
  into fuller prose. Every other skill treats this file as fact and will quote
  it to customers, so a detail you added to round out a sentence becomes a
  claim the user never made.

## Writing brain.md

Load `assets/brain-template.md` and fill every section from the answers.

Mapping: Q1 → `## Company`. Q2 → `## Offers & Pricing`. Q3 and Q4 → `## ICP`
(record bad fits under a `**Avoid:**` line). Q5 and Q6 → `## Voice & Tone`
(the adjectives, then the pasted sentences verbatim under `**Sounds like:**`).
Q7 → `## Stack`. Q8 → `## Do Not Say`.

For `## Do Not Say`, always append these defaults to whatever the user gave,
unless they contradict the user's own answer:

- No em-dash-heavy sentence construction
- Never open an email with "I hope this finds you well"
- No "revolutionary", "game-changing", "seamless", "unlock", "leverage" as a verb
- No exclamation marks in outbound copy

Write the file to `brain.md` in the working directory.

## After writing

Show the user the finished `## Company` and `## Voice & Tone` sections, then say:

> Your brain is ready. Every other skill reads it automatically. Try:
> "Draft a cold email to <their ICP>"

Keep it to two sentences. Do not summarise the whole file back to them.
