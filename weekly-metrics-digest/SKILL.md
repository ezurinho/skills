---
name: weekly-metrics-digest
description: Use when the user pastes raw numbers, a metrics export, or a CSV and wants a readable weekly summary or update for their team.
---

# Weekly Metrics Digest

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

Take the numbers however they arrive: pasted, a CSV, a file path, a dashboard
screenshot they describe, or a table. If they give a path, read the file.

Read `## Company` and `## Offers & Pricing` first, so you know what these
numbers are *for*. Revenue per customer, the tiers, and what the business
actually sells decide which metric matters.

Then check the shape of the data before writing:

- **Two or more comparable periods?** Full digest.
- **One period only?** Say so and stop short:

  > This is one week with nothing to compare it to. I can tell you what the
  > numbers are, not what moved. Paste last week's and I'll fill the table.

  Then give `The number that matters` and `What to do about it` only.

## The causation rule

One week of data can show that a number moved. It cannot show why. Treat every
"why" as a claim that needs evidence in the data, not a story that fits it.

**You may state a cause only when the link is in front of you:**

- Two series in the same data move together and one is a component of the
  other — signups fell 40, and paid signups fell 41.
- The file records the event: a campaign name, an annotation, a deploy marker,
  a note column, a row for the thing that happened.
- The user states the event in their message.

**Everything else is `no clear cause in this data`.** Write that line. It is a
finding, not a failure, and it is the sentence that makes the rest of the
digest worth believing.

Never acceptable as a cause unless the data or the user names it: seasonality,
"the market", an algorithm change, a holiday, the weather, a competitor, or an
unnamed campaign.

Never write `likely because`, `probably driven by`, `this suggests`, or `may
be due to` over a single week. If you catch yourself typing "likely", delete
the sentence — it is the word people use when they are about to guess.

**One week is not a trend.** With fewer than four comparable periods, do not
use the words `trend`, `trending`, `consistently`, `momentum`, or `on track`.

## The precision rule

- Carry the input's precision exactly. If the input says `94%`, write `94%`,
  not `94.0%`. If it says `94.2%`, write `94.2%`, never "about 94%". Some
  brains ban rounding outright — check `## Do Not Say`.
- Percentage change: one decimal place, always.
- **Small bases are noise.** If last week's value is under 30, report the
  absolute change instead of a percentage and say why: `2 → 3 demos (+1;
  base too small for a percentage)`. `+50%` on three demos is a lie told with
  arithmetic.
- **Zero bases:** `0 → 5` is `new`, not `+∞%` and not `+500%`.
- Never compute a change against a number the input does not contain. Missing
  comparison, missing cell: write `n/a`.
- Currency in whatever `## Offers & Pricing` uses, unless the data says
  otherwise.

## Output

Four sections. Keep the whole thing under 350 words — it is read on a phone
in a team channel.

### The number that matters

One metric. One sentence. No table, no hedging.

Pick the metric closest to revenue that moved enough to act on. If nothing
moved meaningfully, the number that matters is the one that *should* have
moved and did not — say that instead. Never pick a vanity metric — impressions,
pageviews, followers, signups-in-aggregate — unless `## Company` says that
number is the actual objective.

> Trials-to-paid fell to 11.4% from 18.2%, the lowest in the four weeks here.

### What moved

| Metric | This week | Last week | % change | Direction |
|---|---|---|---|---|

- One row per metric, ordered by how much the movement matters, not
  alphabetically and not by size of percentage.
- **Direction** says up or down *and* whether that is good or bad for this
  business, because up is bad on churn: `▼ bad`, `▲ good`, `▲ bad`, `▼ good`,
  `— flat`.
- Flat means under 2% change, or any movement on a base under 30 that is not
  material. Call flat things flat. Not every row is a story.
- Include the metrics that did not move if the user tracks them. A digest that
  only lists movers hides the thing quietly staying broken.

### Why

Per metric that moved, one line, under the causation rule above. Most lines
will read `no clear cause in this data` and that is the correct output, not a
gap to fill.

Where you do have a cause, name the evidence in the same line:

> Paid signups fell 41 and total signups fell 40, so the drop is entirely the
> paid channel. Nothing else moved with it.

### What to do about it

Three actions maximum. Each one:

- starts with a verb and could be started on Monday morning
- names who does it, if the user has told you who exists
- ties to a specific metric in the table above

If the honest answer is "wait for another week before acting", write that and
use only that one slot. Banned as actions: `monitor closely`, `keep an eye
on`, `continue to optimise`, `investigate further` with no named thing to
investigate. Those are not actions, they are the absence of one.

## Voice

The audience is the user's own team, so this can be flat and quick. That is
not licence to sound like a different company: use their names for their
metrics and their customers.

## Before you show them

Read every line you are about to print against `## Do Not Say`, one line at a
time. Check the table cells as carefully as the prose, and check the rounding
rules in `## Do Not Say` specifically — some brains ban rounding percentages
outright, and this is the one skill that breaks that rule by default.

Internal is not exempt. A digest gets pasted into a team channel, quoted in a
board update, and screenshotted into a deck, and by then nobody remembers it
was meant to be internal. A banned phrase in a draft is a failed draft, not a
note for the user to fix.
