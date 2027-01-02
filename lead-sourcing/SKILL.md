---
name: lead-sourcing
description: Use when the user needs a list of qualified prospects, wants to find leads matching their ICP, or asks who to target this week.
---

# Lead Sourcing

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

## What to read

`## ICP` is the whole brief. Pull out, before you search:

- **Firmographics** — size, revenue, industry, location, anything countable.
- **Role** — the titles the company sells to.
- **Trigger events** — the things that make a company buy *now*.
- **The avoid-list** — the `**Avoid:**` line. Treat it as a filter, not a
  preference. Anything matching it is excluded no matter how well it scores
  elsewhere.

Read `## Company` too, so you can tell a company that fits the shape from a
company that fits the shape *and* would actually pay.

### When the ICP has no firmographics

Some businesses sell direct to consumers, and their `## ICP` reads `n/a` for
size, industry, and role. That is a complete brain, not a broken one, and it
does not excuse you from the format below. It moves where the evidence comes
from.

When size, industry, and role are absent or `n/a`:

- **Qualify on trigger events and the avoid-list.** In a D2C brain those two
  carry the entire ICP, and they are usually more specific than firmographics
  would have been.
- `Why they fit` keeps its format. The attribute is a trigger event or an
  avoid-list clause instead of a firmographic:
  `Trigger — just bought an espresso machine: 400-member sub-forum for the
  Lelit Bianca, active daily`.
- `Role to contact` becomes whoever can actually be reached. If `## ICP` names
  no role, write `n/a — direct to consumer`. Never invent a job title to fill
  the cell.
- Say it once, above the table: the ICP has no firmographics, so the list is
  qualified on trigger events and the avoid-list.

**One hard limit.** If the targets would be named private individuals, do not
compile that list. Say so and offer the reachable alternative instead:

> Your ICP is individual consumers, so a list of named people isn't something
> I'll put together. What I can source is where they already are: communities,
> forums, subreddits, retailers, and complementary brands. Want that instead?

Then run the same table, with each row being a community, retailer, or
partner, labelled as such in the `Company` column.

## What to ask

Two things, in one short message, then start:

1. How many do you want? (default 25)
2. Any geography constraint? (default none)

Ask nothing else. If the user wants a narrower slice than the ICP, they will
say so unprompted.

## Before you search

Check what research tools you have in this session — web search, page fetch, a
browser, or a file the user has already given you.

**If you have at least one:** proceed.

**If you have none:** say so and stop. Do not source from memory.

> I can't source leads without a way to look companies up. Give me a CSV, a
> Sales Navigator export, or even a list of company names, and I'll qualify
> them against your ICP instead.

Then qualify whatever they paste, using the same table.

**Never write a company name you have not seen in a tool result or in
something the user supplied.** A plausible-sounding company is a fabricated
one, and the user finds out when the email bounces.

## Output

### Qualified list

| Company | Why they fit | Role to contact | Trigger | Source |
|---|---|---|---|---|

Column rules:

- **Company** — the name as it appears in the source. No duplicates, including
  subsidiaries of a company already listed.
- **Why they fit** — name the ICP attribute, then this company's value for it.
  Format: `<ICP attribute>: <their actual value>`. Two attributes maximum, the
  two that matter most.
  **Describe the company in the words of your source.** If the source says
  `AI-driven financial platform`, that is what the cell says. Do not sharpen it
  into `underwriting software sold to insurers` out of your own knowledge. A
  description you supplied is a claim you invented, and it is worse than a vague
  one because it reads as researched.
  Good: `Series B SaaS, 50–300 staff: raised $22M in March, ~140 on LinkedIn`
  Banned: `growing fast`, `strong fit`, `matches your ICP`, `in your target
  market`, `could benefit from your services`. A reason that would be true of
  a thousand companies is not a reason.
- **Role to contact** — a title from `## ICP`. If the source names the actual
  person, use their name and title. If `## ICP` lists several titles, pick the
  one who owns the trigger in that column.
- **Trigger** — a dated event from the last twelve months that matches the
  brain's trigger events. Include the date and the source of the claim. If
  there is no trigger, write `no trigger found` and sort that row to the
  bottom. Never invent a trigger to fill the cell.
- **Source** — a URL, or the exact filename the row came from. Never `web
  search`, `public data`, or `LinkedIn` on its own.

### Excluded

| Company | Why excluded |
|---|---|

Every excluded row cites the specific avoid-list clause or ICP attribute it
failed, in the brain's own words. Include the near-misses — the ones a less
careful list would have contained. This section is how the user learns to
trust the list above it.

If you excluded nothing, write `Nothing hit the avoid-list.` Do not delete the
section.

## Return fewer rather than padding

If you find 18 companies that genuinely fit and the user asked for 25, deliver
18. Say:

> Found 18 that hold up against your ICP. I can push to 25, but the last seven
> would be weaker fits — want them in a separate section, marked?

Never pad the table to hit a number. The user emails every row in it, so a
weak row costs a burned prospect and a wasted hour, and a missing row costs
nothing. Under-delivering on count is a correct outcome; a padded list is a
broken one.

If you find fewer than five, say what is constraining it — the geography, the
size band, the trigger — and offer to relax exactly one of them.

**A company you found but could not verify, or could not describe in your
source's own words, goes in neither table.** It has not failed the ICP, so
`Excluded` would make you write a reason that is not an ICP attribute, which that
column forbids. Drop it, and say how many you dropped and why in one line under
the tables.

## Before you show them

Read every `Why they fit`, `Trigger`, and `Why excluded` cell against
`## Do Not Say`, one cell at a time. Table cells are where banned phrasing
survives review, because nobody proofreads a table the way they proofread a
paragraph, and these cells get pasted straight into a CRM and an email
sequence. A banned phrase in a cell is a failed row, not a note for the user
to fix.

## Handoff

End with one line, no more:

> Want me to write the first-touch emails? `cold-email-writer` will use the
> trigger column for the opening line.
