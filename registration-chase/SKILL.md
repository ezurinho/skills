---
name: registration-chase
description: Red Cloud Chicago — find families whose registration is incomplete and draft the follow-up. Use when asked "who hasn't registered", "who still owes a waiver", "chase the registrations", "who hasn't signed the agreement", "who's missing a payment method", "send the registration reminders", "run reminder one", "who's cleared for billing", or "registration isn't complete for [family]". Checks the three-step registration checklist (registration form, signed agreement, payment method on file), groups families by what's missing, and drafts each reminder using the studio's approved scripts. Always drafts for review — never sends.
---

# Registration Chase — Red Cloud Chicago

Find every family whose registration is incomplete, work out exactly what each one is
missing, and draft the follow-up using the studio's own approved scripts.

**This skill never sends. It drafts and stops.**

## The three-step checklist

From the Registration Confirmation and Response Tracking SOP. A family is complete only
when all three are true:

1. **Registration form** submitted
2. **Studio agreement** signed (Pike13 e-signature)
3. **Payment method** on file in Pike13

> **The standard check:** a student only moves to billing setup once all three are
> marked complete. This skill's real job is not sending reminders — it is protecting
> that gate. A family billed before the gate is the expensive error.

## Cadence

- **Reminder #1** — 48 hours after the confirmation email.
- **Reminder #2** — 24 hours after Reminder #1. Not one message: twice daily, three
  ways (call + voicemail, urgent text, email), morning before 11am and evening before
  5pm, until every step is done.

## How to run it

### 1. Read the current state

Source: **Red Cloud Registration Information 25-26**
(`1FCcn9XrGC8vf-udDoAtVnV_BNnVYO7dfwZW9tjfdWrI`), Enrollment Checklist tab.

Read fresh every run. Never carry status forward from a previous run or from memory.

Columns that matter: registration form submitted · agreement signed / eSignature status ·
payment method uploaded · summer opt-out (note it, do not act on it here) · date the
confirmation email went out.

### 2. Group by what's missing

Build this table before drafting anything:

| Family | Student(s) | Missing | Days since confirmation | Reminder stage |
|---|---|---|---|---|

Group by **missing item**, not by family name — same missing item means same script, and
reviewing them as a batch is far faster.

**Do not draft for these. Surface them instead:**

- Missing **payment method** — no approved script exists yet (`chase-scripts.md`).
- **No confirmation email on record** — they were never asked. The fix is sending the
  original, not chasing.
- **Past Reminder #2** — that's a phone call, not another email.
- Anything **ambiguous**. Say it's unclear and move on. Never guess a family's status.

### 3. Draft from the scripts

Use `references/chase-scripts.md` **verbatim**. Substitute the parent name and student
name; change nothing else. These are the studio's approved language, not a starting point.

Each family gets both an **email** and a **text** — the SOP runs both channels.

Then check every draft against `references/style-rules.md` and
`references/voice-personas.md`. Sign off as **Red Cloud Studio Team**, never an
individual name.

### 4. Present, don't send

```
READY TO REVIEW — 12 families
  Missing both form + agreement (5)
  Missing registration form only (4)
  Missing studio agreement only (3)

NEEDS A HUMAN — 4 families
  [family] — missing payment method, no approved script exists
  [family] — no confirmation email on record
  [family] — past Reminder #2, recommend phone call
  [family] — checklist columns conflict

CLEARED FOR BILLING — 31 families
  (all three steps complete; ready for Pike13 billing setup)
```

Then the drafts, grouped by missing item. Then stop.

Save as Gmail drafts if a mail connector is available. Otherwise present in chat.

## Hard rules

- **Never send.** Draft only.
- **Never chase a complete family.** Re-read before drafting — a false chase costs more
  trust than a missed one.
- **Never write a script that doesn't exist.** Missing payment method has no template.
  Surface it, don't invent it.
- **Never mention another family** in a message.
- **Never quote a dollar figure** not read from the rate card this run.
- **Never schedule anything parent-facing for a weekend.** Mon–Fri, 10am–6pm.
- **Nothing here writes to Pike13.** This skill reads and drafts, nothing else.
- If more than 25 families come back incomplete, **stop and report the number first**.
  That volume usually means a data problem, not a compliance problem.

## After the run

Note anything learned — a script that read wrong, a family type the checklist didn't
cover, a column that moved. Corrections belong in the `references/` files, not in a
chat that disappears. That's how this skill gets better instead of drifting.

## Sources

- `SOP - Registration Confirmation and Response Tracking` — molly@redcloudchicago.com
- `Parent Registration Follow Up` — frontdesk@redcloudchicago.com
- `Red Cloud Administrative Manual` — molly@redcloudchicago.com
