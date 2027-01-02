---
name: animal-breakdown
description: Builds the animal breakdown from a screenplay - every creature production must wrangle, source, or build, with species, live versus digital recommendation, wrangler and handler requirements, and American Humane compliance notes. Use when the user asks for an animal breakdown, livestock or picture animals, creatures in a script, whether a creature should be real or digital, animal wrangler or handler needs, or AHA requirements for a .fdx, .fountain, .pdf, or .txt screenplay. Part of the Wonder breakdown skill family.
---

# Animal Breakdown

Produces the animal list a production coordinator needs before they call
a wrangler: what creatures the script asks for, what each one has to do,
whether it should be live or digital, and what compliance the work
triggers.

Animals get their own breakdown because they cost more than their scene
count suggests. A dog in two scenes brings a handler, a welfare officer,
insurance, and limits on shooting hours.

This skill is self-contained. It needs no other skill installed.

## Workflow

```
- [ ] 1. Parse the screenplay into breakdown/scenes.json
- [ ] 2. Find every creature in the script
- [ ] 3. Apply the anthropomorphisation boundary
- [ ] 4. Describe the required action
- [ ] 5. Recommend live, digital, or hybrid
- [ ] 6. Note wrangler and compliance requirements
- [ ] 7. Write the reports
```

### Step 1 — Parse the screenplay

<!-- shared:parse -->
This skill works on its own. It does not require any other skill to be
installed, and it never reads files outside its own folder.

**If `breakdown/scenes.json` already exists** and its `schema_version` is
`1`, reuse it. Another skill in this family may have written it, or you
may have written it on an earlier run. Do not re-parse.

If the file exists but `schema_version` is anything other than `1`, it
was written by a different version of these skills. Re-parse and
overwrite it.

**Otherwise, parse the screenplay.** Locate the script — `.fdx`,
`.fountain`, `.txt`, or `.pdf` — then run the bundled parser:

```bash
python3 scripts/parse_script.py path/to/script.fdx
```

It writes `breakdown/scenes.json` and prints a one-line summary. Python 3
standard library only, no install step.

For a `.pdf` the parser uses `pdfplumber` if it happens to be installed.
If it is not, do not install anything globally — read the PDF yourself,
save the text to a `.txt` file next to it, and parse that instead:

```bash
python3 scripts/parse_script.py path/to/script.txt
```

When you write that `.txt`, the one thing that matters is a **blank line
between every block** — between a dialogue block and the action that
follows it, and between consecutive action paragraphs. Indentation is
optional and long lines can stay wrapped or not; the parser rejoins them.
But without the blank lines it cannot tell where a dialogue block ends,
and every action paragraph after the first cue is read as more dialogue.
Drop the title page, page numbers, and `(CONTINUED)` while you are there.

**Then read `breakdown/scenes.json`.** Each scene carries `number`,
`printed_number`, `page`, `slug`, `int_ext`, `location`, `time_of_day`,
`year`, `page_eighths`, `speaking_characters`, and `lines` (each line an
`idx`, a `kind` of slug/action/character/parenthetical/dialogue/transition,
and its `text`).

The parser is deterministic and handles structure only. Everything that
requires judgement — what counts as an element, which category it belongs
to, whether it matters to production — is yours.

On a long script, work through the scenes in order and in batches rather
than trying to hold the whole file in view at once. Accuracy per scene
beats speed.
<!-- /shared:parse -->

### Step 2 — Find the creatures

Sweep the action lines. Animals appear as named individuals
(BUTTERSCOTCH), as species (a horse, three dogs), as groups (a swarm of
bees, a flock of crows), and offscreen (a dog barks somewhere).

Offscreen animals count. A bark from behind a door is still either a
trained dog on the day or a sound effect, and that is a decision someone
has to make.

Insects, birds, fish, and reptiles are animals. So are fictional
creatures — a dragon, an alien beast — when they are not characters. See
the boundary below.

### Step 3 — The anthropomorphisation boundary

The rule that decides whether a creature belongs in this list at all:

An animal that speaks, or that the script writes as a character with
intent and dialogue, is a **character** and does not belong here. An
animal production has to wrangle, source, or build is an **animal** and
does. Named non-speaking animals are animals — a horse called
BUTTERSCOTCH is an animal. A dragon that negotiates is a character.

When a creature sits on the line — an animal with a point of view but no
dialogue — put it in this list and say so in the notes. A wrangler still
has to supply it either way.

### Step 4 — Describe the action

What the animal actually has to do is the whole cost driver. "A cat sits
on a console" and "a cat leaps between moving vehicles" are the same
species and different productions.

Record the required action in one concrete sentence per animal, and note
the hardest single beat separately. The hardest beat sets the budget.

### Step 5 — Recommend live, digital, or hybrid

Give a recommendation with a reason:

- **live** — behaviour a trained animal performs safely and repeatably
- **digital** — impossible, unsafe, fictional, or too numerous to wrangle
- **hybrid** — a live animal for contact and proximity, digital for the
  stunt beat

Safety and welfare drive this more than realism. Anything that would put
an animal at risk is digital, regardless of whether it could technically
be shot. [REFERENCE.md](REFERENCE.md) has the decision criteria.

This is a recommendation, not a bid. Do not estimate cost, days, or
complexity tiers.

### Step 6 — Wrangler and compliance

Per animal, record whether a wrangler is required, the handler-to-animal
ratio the work implies, and any welfare constraint the script creates —
water, fire, heights, firearms, vehicles, extremes of temperature,
extended hours.

Note where American Humane oversight applies. Any production using live
animals that wants the "No Animals Were Harmed" certification needs AHA
notified in pre-production and present on set. Say when the script
triggers that, and be plain that certification requirements are set by
AHA rather than by this list.

### Step 7 — Write the outputs

<!-- shared:output -->
All output goes in a `breakdown/` directory beside the screenplay. Each
skill writes only its own files and never edits another's, so running one
skill or all six produces the same layout.

| Skill | Writes |
| --- | --- |
| any | `breakdown/scenes.json` (shared cache, first one to need it) |
| scene-breakdown | `breakdown/scenes.md`, `breakdown/scenes.csv` |
| character-breakdown | `breakdown/characters.md`, `breakdown/characters.csv`, `breakdown/day-out-of-days.csv` |
| location-breakdown | `breakdown/locations.md`, `breakdown/locations.csv` |
| prop-breakdown | `breakdown/props.md`, `breakdown/props.csv` |
| animal-breakdown | `breakdown/animals.md`, `breakdown/animals.csv` |
| script-breakdown | all of the above plus `breakdown/README.md` |

Write CSVs with the bundled helper rather than by hand — it handles
quoting, embedded commas, and newlines correctly:

```bash
python3 scripts/to_csv.py rows.json breakdown/locations.csv \
  --columns id,name,int_ext,scene_count,scene_numbers
```

`rows.json` is a JSON array of objects you write first. `--columns` fixes
the column order; without it the helper uses the union of keys in first-
seen order. Delete the temporary `rows.json` when you are done.

Every CSV starts with the same four columns — `id`, `category`, `name`,
`description` — then adds whatever its category needs. `scene_numbers` is
always a space-separated list so it survives a CSV round-trip, and
`scene_count` is always an integer.

Markdown reports lead with a short summary table, then one section per
element with its evidence quote and the scenes it appears in. Write for
a line producer skimming on a phone, not for a machine.
<!-- /shared:output -->

`animals.csv` columns, in order:

    id, category, name, description, species, count, named, action,
    hardest_beat, recommendation, wrangler_required, handler_notes,
    aha_notes, scene_count, scene_numbers, evidence

`category` is always `animal`. `named` and `wrangler_required` are
yes/no. `recommendation` is `live`, `digital`, or `hybrid`.

`animals.md` leads with a summary table, then one section per animal with
its action, the recommendation and its reasoning, welfare constraints,
and the quote that put it in the list.

### Step 8 — Report

Give the reader the animal count, the species list, which are recommended
live versus digital, and every welfare constraint. Lead with anything
that needs a specialist — livestock, raptors, primates, big cats, water
work, or animals near fire, firearms, or vehicles. Those change a
schedule, not just a budget.

## When the list is empty

Most scripts have no animals. Saying so in one line is the correct
output. Do not stretch a metaphor into an element — "he moves like a cat"
is not a cat.
