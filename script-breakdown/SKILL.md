---
name: script-breakdown
description: Produces a complete film production breakdown from a screenplay - scenes, characters, locations, props, vehicles, wardrobe, special effects, and animals - as markdown breakdown sheets and CSV exports. Use when the user asks to break down a script, wants a production breakdown or breakdown sheets, needs an element list or scene list from a screenplay, or points at a .fdx, .fountain, .pdf, or .txt screenplay and asks what is in it. Part of the Wonder breakdown skill family.
---

# Script Breakdown

Turns a screenplay into the document set a line producer needs to schedule
and budget it: a scene list, a cast list, a location list, a props list,
and an animal list, each as a readable markdown report and a
spreadsheet-ready CSV.

This skill runs the whole breakdown end to end on its own. Five sibling
skills go deeper on one category each — `scene-breakdown`,
`character-breakdown`, `location-breakdown`, `prop-breakdown`,
`animal-breakdown` — but none of them need to be installed for this one
to work, and this skill never reads their files.

## Workflow

Copy this checklist and work through it:

```
- [ ] 1. Parse the screenplay into breakdown/scenes.json
- [ ] 2. Confirm scope with the reader
- [ ] 3. Tag elements scene by scene
- [ ] 4. Merge into the project element table
- [ ] 5. Write the five reports and CSVs
- [ ] 6. Write breakdown/README.md and report the totals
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

### Step 2 — Confirm scope

Before tagging a feature-length script, tell the reader what you found —
scene count, page count, speaking cues — and confirm they want the full
breakdown. A 120-page script is roughly 150 scenes and the tagging pass is
the expensive part. If they only want one category, say so and point them
at the relevant sibling skill, or just do that one pass.

Skip this step for anything under about 20 scenes; just run it.

### Step 3 — Tag elements scene by scene

Read [TAXONOMY.md](TAXONOMY.md) before you start. It carries the eight
categories, the boundary rules that decide the hard calls, the stable id
convention, and the evidence rules.

Work in batches of five to ten scenes. For each scene, list every
production element it contains, with its category, canonical name, stable
id, and the verbatim phrase that justifies it. Keep a running element
table as you go so ids stay consistent — the second time KORA appears she
must still be `char-kora`.

Do not tag a scene you have not read. Do not extrapolate from a scene
you have read to one you have not.

### Step 4 — Merge

Fold the per-scene tags into one project table keyed by element id. For
each element record every scene number it appears in, its first and last
appearance, and its total scene count. Merge on exact id only — never on
name similarity. Where two ids look like the same real thing, keep both
and note the suspected duplicate in the report.

### Step 5 — Write the reports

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

`scenes.md` and `scenes.csv` carry one row per scene: number, printed
number, page, INT/EXT, location, time of day, page eighths, a one-line
synopsis you write, and the element ids present.

`characters.csv`, `locations.csv`, `props.csv`, and `animals.csv` carry
one row per element in that category, plus a `day-out-of-days.csv` for
cast. Column sets are listed in [TAXONOMY.md](TAXONOMY.md).

### Step 6 — Summarize

Write `breakdown/README.md` listing what was generated, the headline
counts, the script it came from, and any judgement calls worth a second
opinion — suspected duplicate elements, roles that were hard to classify
as cast or background, objects you left out as set dressing.

Then tell the reader the totals in chat: scenes, pages, speaking roles,
background roles, locations, props, animals. Flag anything that will cost
real money — animals, picture vehicles, heavy effects — because those are
what a producer wants to know first.

## Reporting judgement calls

The breakdown is a draft for a human, not a verdict. When a call could
reasonably go either way, make the call, then record it. A producer who
disagrees with one classification can fix it in a minute; one who cannot
tell which classifications were uncertain has to re-read the script.
