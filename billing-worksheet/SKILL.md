---
name: billing-worksheet
description: Red Cloud Chicago — work out exactly what a student's Pike13 billing plan should be, and produce a checklist a human executes. Use when asked "set up billing for [student]", "what plan should [family] be on", "how many payments does [student] have left", "they're pausing — what happens to their billing", "check the billing for [family]", "who's ready for billing setup", or "build the billing worksheet". Computes plan type, subtype and rate, required number of payments, and plan end date from the studio's SOP. Produces a worksheet only — it never touches Pike13 and never charges anyone.
---

# Billing Worksheet — Red Cloud Chicago

Work out what a student's billing plan **should** be, show the reasoning, and hand a
human a checklist to execute in Pike13.

> **This skill does not touch Pike13. It computes and explains; a person clicks.**
>
> That split is the whole design. The clicking was never the hard part — the hard part
> is knowing the right number of payments and remembering the end date, and that is
> where last year's overbilling came from.

## Never proceed unless the gate is clear

From the Registration SOP: **a student only moves to billing once the registration
form, signed agreement, and payment method are all marked complete.**

Check that first, every time. If any of the three is incomplete, stop and say so.
Do not produce a worksheet for a family that hasn't cleared registration.

## The rate card — 2026-2027

| Plan | Price |
|---|---|
| **Plan A — Monthly Recurring** | $260 / month |
| **Plan B — Full Payment** | $2,340 |

**Subtypes**

| Subtype | Rate |
|---|---|
| Regular | $260 / month |
| Sibling (2nd family member) | 20% off → **$208 / month** |
| Grandfathered | **$248 / month** |
| Grandfathered Sibling | 20% off the sibling's plan → **$198.40 / month** |

🔴 **Two ambiguities in the source SOP — flag, never guess:**

1. Grandfathered Sibling is written as "20% discount from sibling's plan." $198.40 is
   the literal reading. If the studio intends a round $198 or something else, that is a
   question for Molly, not a decision for this skill.
2. **No sibling or grandfathered rate is defined for Plan B (Full Payment).** If a
   sibling wants to pay in full, stop and ask.

Always confirm the subtype against the family's registration info. Never infer "sibling"
from a shared last name.

## The three numbers that matter

**1. Plan and rate** — from the table above, matched to the registration record.

**2. Required number of payments**
- Full academic year starting September: **9** (September through May).
- Joining mid-year: **count remaining months only.** Show the count.
- Returning from a pause: count the months left, and check the registration record for
  whether the family is on a **May 31** or **July 31** session — the two give different
  answers.

**3. Plan End Date — May 31**

This is the step that gets missed. Per the SOP: *"This does not happen automatically and
is easy to miss, even if the template has a default. The plan is not correctly
configured until this is confirmed on the individual client's plan."*

Every worksheet this skill produces ends with that line as its own checklist item. It is
never folded into another step.

## Enrollment pauses

The pause path is a different, more dangerous sequence:

1. **Cancel the current plan — before the next automatic payment processes.** This is
   the time-critical step. Say the date of the next scheduled charge explicitly.
2. Create a new plan:
   - Starts the **1st of the returning month**
   - First payment on that day
   - Next payment the 1st of the following month
   - Payments remaining = months left (check May 31 vs July 31 session)
3. After checkout, set the **End Date**.

**If the family prepaid for the studio year: no billing action at all.** No refund, no
credit. Say this plainly rather than producing an empty worksheet.

Billing decisions on pauses are **Molly's call**, not the admin's. Route them to her.

## Output format

```
BILLING WORKSHEET — [Student Name]
Registration gate:  ✅ form  ✅ agreement  ✅ payment method   → cleared

  Plan:            2026-2027 Monthly Recurring
  Subtype:         Sibling (2nd family member — [sibling name], confirmed from
                   registration record)
  Rate:            $208.00 / month
  Start date:      [date]
  First payment:   [date] — due immediately as deposit
  Second payment:  [1st of following month]
  Payments:        9   (September–May, full academic year)
  Location:        Red Cloud Logan Square
  Auto-pay:        ON
  Email receipt:   ON → [email]

  ⚠️  AFTER CHECKOUT: set Plan End Date = May 31, 2027
      This does not happen automatically. The plan is not complete until confirmed.

FLAGGED
  - [anything ambiguous, with the question to ask]
```

## Hard rules

- **Never touch Pike13.** No writes, no purchases, no plan edits. Worksheet only.
- **Never produce a worksheet for a family that hasn't cleared registration.**
- **Never guess a subtype.** Confirm from the registration record or flag it.
- **Never guess a rate that isn't on the card.** Two are genuinely undefined.
- **Never omit the May 31 end-date line.** Even when it looks obvious.
- **Never decide a pause.** Molly decides; this skill prepares the decision.
- If asked to do a batch, produce one worksheet per student and a summary count.
  Do not merge families into a single table — the per-student detail is the safeguard.

## Once a year: the plan template

Part One of the SOP is a once-per-school-year job (create the templates before anyone
can be sold a plan). See `references/plan-template-checklist.md`. It is a human task;
this skill only produces the checklist and verifies nothing was skipped.

## Sources

- `SOP - Setting Up Billing Plans in Pike13` — molly@redcloudchicago.com
- `Schedule Change for Current Student SOP 25-26` — frontdesk@redcloudchicago.com
- `SOP - Registration Confirmation and Response Tracking` — molly@redcloudchicago.com
