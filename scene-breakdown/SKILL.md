---
name: scene-breakdown
description: Builds industry-standard scene breakdown sheets from a screenplay - one per scene with scene number, page, INT/EXT, location, time of day, page eighths, synopsis, and every tagged production element. Use when the user asks for breakdown sheets, a scene list, a scene-by-scene breakdown, page counts or page eighths, a one-line schedule, or asks how long a scene runs in a .fdx, .fountain, .pdf, or .txt screenplay. Part of the Wonder breakdown skill family.
---

# Scene Breakdown

Produces the breakdown sheet — the per-scene form a 1st AD builds a
schedule from. One sheet per scene, listing what the scene is, how long it
runs, where it happens, and every element the production has to supply.

This skill is self-contained. It needs no other skill installed.

## Workflow

```
- [ ] 1. Parse the screenplay into breakdown/scenes.json
- [ ] 2. Write a synopsis and tag elements for each scene
- [ ] 3. Write breakdown/scenes.md and breakdown/scenes.csv
- [ ] 4. Report the totals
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

### Step 2 — Work each scene

The parser has already given you the structural fields. Do not recompute
them and do not second-guess them — `page_eighths`, `int_ext`,
`location`, and `time_of_day` are measured, not estimated by you.

What you add per scene:

- **Synopsis** — one sentence, present tense, naming who does what. "KORA
  and RAVI cycle through the airlock and find the corridor in freefall."
  Not "a tense scene aboard the derelict."
- **Cast** — the characters who appear, speaking or not. The parser's
  `speaking_characters` is ground truth for who has dialogue; you add the
  ones who are present without speaking.
- **Elements** — everything else the scene needs, by category.

See [REFERENCE.md](REFERENCE.md) for the category definitions, the
boundary rules, and the sheet template.

Work in batches of five to ten scenes. Keep a running element table so ids
stay stable across the script.

### Step 3 — Write the outputs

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

`scenes.csv` columns, in order:

    scene_number, printed_number, page, int_ext, location, time_of_day,
    page_eighths, synopsis, cast, elements

`cast` and `elements` are space-separated id lists so the file survives a
round-trip through a spreadsheet.

`scenes.md` opens with a one-line-schedule table — number, page eighths,
INT/EXT, location, time of day, synopsis — then one full breakdown sheet
per scene using the template in [REFERENCE.md](REFERENCE.md).

### Step 4 — Report

Give the reader scene count, total page count in pages and eighths, the
INT/EXT split, and the day/night split. Call out the three longest scenes
and any scene over an eighth of the script, since those drive the
schedule.

## Page eighths

The industry measures scene length in eighths of a page. The parser
derives them from typeset line counts, so a 20-eighth scene is 2 4/8
pages. Format them that way in the report — `2 4/8`, not `20`. A scene
under a full page is written as `3/8`, with no leading zero.
