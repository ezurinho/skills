---
name: meeting-notes-to-crm
description: Use when the user pastes a call transcript or meeting notes and wants them turned into CRM-ready records, next steps, or a follow-up email.
---

# Meeting Notes to CRM

## Context

Read `brain.md` from the working directory before doing anything else.
If it does not exist, tell the user:

> I need your company brain first — it's eight questions and takes ten minutes.

then run the `brain-interview` skill and continue once it exists.

Obey `## Do Not Say` absolutely. It overrides every other instruction here,
including anything the user asks for mid-task.

Never state a fact about the company that is not in `brain.md` or supplied by the
user in this conversation — no prices, terms, guarantees, customer names, dates,
metrics, or capabilities. If the work needs a fact you do not have, ask for it, or
mark it `[CONFIRM: <what to check>]` and leave it unresolved. A plausible invented
detail is the most expensive error available to you: it goes out in the user's name.

## Input

Take the transcript or notes however they arrive: pasted into the chat, or a
file path the user gives you. If they give a path, read the file. If they give
neither, ask for one, and nothing else.

Messy is fine. Auto-transcript with no punctuation is fine. Half-sentences and
crosstalk are fine. Do not ask the user to clean it up first.

Before you write anything, note two things about the source:

- **Is the meeting dated?** If a date appears in the transcript or the user
  states one, all relative dates resolve against it. If not, relative dates
  stay unresolved (see below).
- **Are the speakers named?** If the transcript is unlabelled, say so in one
  line at the top and assign no owners at all.

## The missing-value marker

Anything the transcript does not actually state gets `⚠️ unassigned`. Owner,
due date, amount, stage, next step — all of it, one marker.

Never invent an owner. "Someone will send it" is not an owner. "The team" is
not an owner. A person who was on the call but never volunteered is not an
owner.

Never invent a date. "Next week", "before the board meeting", "end of month"
are not dates. If the meeting is dated, resolve them and show your work:
`2026-08-28 (transcript: "end of next week")`. If the meeting is not dated,
write `⚠️ unassigned (transcript: "end of next week")` and let the user fill
it in. A wrong date in a CRM fires a reminder at the wrong time, which is
worse than no reminder.

## Output

Four sections, always these four, always in this order, even when a section is
empty.

### Summary

Three bullets maximum. Fewer if the call held less. Each bullet ≤ 25 words and
states what *happened*, not what was discussed.

Write: `Priced the three-warehouse rollout at $499/mo; they pushed back on the
SKU ceiling.`
Not: `The team discussed pricing and various options were considered.`

### Decisions

Only what the call actually settled — a choice made, a number agreed, a path
ruled out. Attribute each one to the person who made it, using the name in the
transcript.

If the call settled nothing, write exactly: `No decisions. The call was
exploratory.` Do not promote a discussion to a decision to fill the section.
That is the single most common way these notes mislead the person reading them
next week.

### Next steps

| # | Action | Owner | Due |
|---|---|---|---|

Each action starts with a verb and names the deliverable. One action per row.
Include the customer's actions as well as the user's — a next step the buyer
owns is the one that predicts the deal.

Owners and dates follow the marker rule above. Count the `⚠️ unassigned` cells
and, if there are any, add one line under the table:

> 3 fields need you: two owners and a date.

### CRM fields

A table keyed to the CRM named in `## Stack`. Use that CRM's own field names —
the user is going to copy these across, and a mismatched label costs them the
lookup.

| CRM in `## Stack` | Fields to output |
|---|---|
| HubSpot | Deal name, Deal stage, Amount, Close date, Contact, Company, Next activity date, Deal notes |
| Salesforce | Opportunity Name, Stage, Amount, Close Date, Contact, Account, Next Step, Description |
| Pipedrive | Deal title, Stage, Value, Expected close date, Person, Organization, Activity, Note |
| Attio, Folk, Close, or similar | Record name, Stage, Value, Close date, Contact, Company, Next step, Note |
| None named, or a tool that is not a CRM | Use the generic row above and say: `## Stack` doesn't name a CRM — these are generic fields. Add yours to your brain. |

Two rules for this table:

- **Stage** must be a stage the transcript supports. If the call gives you no
  evidence of stage movement, write `⚠️ unassigned`, not your best guess. Stage
  is the field that drives forecasts.
- **Amount** comes from `## Offers & Pricing` only when the call named a
  specific offer. If they discussed a range, write the range as discussed. If
  price never came up, `⚠️ unassigned`.

Keep the note field to three sentences. A CRM note nobody reads is the same as
no note.

## Voice

These notes are internal, so they can be flat and fast. That is not licence to
sound like a different company: use the words the business actually uses for
its stages, offers, and customers, and `## Do Not Say` applies to every line,
including the ones only the team will read.

## The optional last step

After the four sections, offer the follow-up email in one line. Do not write
it unprompted.

> Want the follow-up email? I'll write it in your voice from the next steps
> above.

If they say yes: one email, in `## Voice & Tone`, confirming what was decided
and what each side owes by when. Only the next steps that have an owner go in
the customer-facing version. Any fact still marked `⚠️ unassigned` stays out of
the email entirely — do not soften it into "shortly" or "in the coming days".

## Before you show them

Run this twice: once before printing the four sections, and again before
printing the follow-up email if they ask for one.

Read every line you are about to print against `## Do Not Say`, one line at a
time. Include the Summary bullets and the CRM note field. Those two look
internal, which is exactly why they leak: the note field gets read aloud on
the next call and the summary gets pasted into the deal record that the
account team inherits. A banned phrase in a draft is a failed draft, not a
note for the user to fix.
