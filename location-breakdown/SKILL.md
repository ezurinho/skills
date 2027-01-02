---
name: location-breakdown
description: Builds the location breakdown from a screenplay - unique shooting locations resolved from slug lines, INT/EXT, time of day, scenes and page count per location, and company move grouping. Use when the user asks for a location list, location breakdown, shooting locations, sets versus practical locations, INT/EXT counts, slug line parsing, company moves, or how many pages happen at each location in a .fdx, .fountain, .pdf, or .txt screenplay. Part of the Wonder breakdown skill family.
---

# Location Breakdown

Produces the location list a location manager and a line producer
schedule against: how many distinct places the script needs, how much of
the script happens at each, and which slugs collapse into one shooting
day.

This skill is self-contained. It needs no other skill installed.

## Workflow

```
- [ ] 1. Parse the screenplay into breakdown/scenes.json
- [ ] 2. Group slugs into shooting locations
- [ ] 3. Find locations that never get a slug
- [ ] 4. Classify each location
- [ ] 5. Write the reports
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

### Step 2 — Group slugs into shooting locations

The parser has already split every slug into `int_ext`, `location`, and
`time_of_day`. Your job is the grouping the parser cannot do: deciding
which of those slugs are the same place.

The rule is what a production would move to. "INT. ARGOS - AIRLOCK",
"INT. ARGOS - MAIN CORRIDOR", and "INT. ARGOS - ENGINE BAY" are three
sub-locations of one shooting location, the ARGOS. A crew builds or
finds the ship once and shoots all three without a company move.

Split on the parent, group on the child:

| Slug | Location | Sub-location |
| --- | --- | --- |
| `INT. ARGOS - AIRLOCK` | ARGOS | Airlock |
| `INT. ARGOS - ENGINE BAY` | ARGOS | Engine bay |
| `EXT. LUNAR DRY DOCK` | Lunar dry dock | — |

An interior and its matching exterior are one location when they are the
same building — "INT. DINER" and "EXT. DINER" group together — and two
when the exterior is a different unit entirely.

### Step 3 — Locations without slugs

Some places exist only inside action lines. "Through the canopy: the
ARGOS tumbles" puts the ARGOS exterior on screen without a slug of its
own. These are real location elements with `scene_numbers` but no slugs.
Record them; a producer still has to supply them.

### Step 4 — Classify

Per location record whether it is INT, EXT, or both; every time of day it
plays; and whether it reads as a build, a practical location, or a
backlot or virtual environment. Say which and why in one clause — the
call is a judgement and a location manager will want to see your
reasoning, not just your conclusion.

[REFERENCE.md](REFERENCE.md) carries the slug rules, the category
definitions, and the id convention.

### Step 5 — Write the outputs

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

`locations.csv` columns, in order:

    id, category, name, description, int_ext, times_of_day, slugs,
    sub_locations, scene_count, scene_numbers, page_eighths, evidence

`category` is always `location`. `times_of_day`, `slugs`,
`sub_locations`, and `scene_numbers` are space-separated where they hold
a list; use `;` between slugs since slugs contain spaces.

`locations.md` leads with a table sorted by page count descending — the
biggest location is the one that drives the schedule — then one section
per location with its slugs, scenes, sub-locations, and the quote that
best describes what it looks like.

### Step 6 — Report

Give the reader the location count, the INT/EXT split by scene and by
page, the top five locations by page count, and the count of
single-scene locations. Single-scene locations are the expensive ones per
page shot, so a producer will want them named.

## What counts as one location

If the crew can shoot it without moving trucks, it is one location.
Everything else follows from that. When you are unsure, group them and
note the sub-locations rather than splitting — a producer can split a
grouped location in seconds, but reassembling a fragmented list means
re-reading the script.
