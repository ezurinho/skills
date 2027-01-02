---
name: prop-breakdown
description: Builds the props, vehicles, wardrobe, and special effects breakdown from a screenplay - the physical items production must source, build, or rig, split into hero and background, with continuity risk flagged. Use when the user asks for a prop list, props breakdown, picture vehicles, costume or wardrobe breakdown, set dressing, practical or special effects, weapons, or what the art department has to supply for a .fdx, .fountain, .pdf, or .txt screenplay. Part of the Wonder breakdown skill family.
---

# Prop Breakdown

Produces the list of physical things production has to put in front of
the camera: props, picture vehicles, distinctive wardrobe, and on-set
special effects. Four categories in one pass, because they are one
conversation between the art, costume, and effects departments.

This skill is self-contained. It needs no other skill installed.

## Workflow

```
- [ ] 1. Parse the screenplay into breakdown/scenes.json
- [ ] 2. Sweep the action lines for physical items
- [ ] 3. Apply the significance test
- [ ] 4. Split hero from background and assign departments
- [ ] 5. Flag continuity risk
- [ ] 6. Write the reports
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

### Step 2 — Sweep the action lines

Props live in action, almost never in dialogue. Read every line of kind
`action` and note the physical objects. Dialogue matters only when it
establishes an object that action does not — a character describing the
locket they are wearing.

Four categories, one each:

- `prop` — objects a performer handles or the plot requires
- `vehicle` — anything driven, flown, or piloted
- `wardrobe` — costume the script calls out specifically
- `sfx` — on-set effects: squibs, fire, atmospherics, weather, breakaways

Full definitions and the boundaries between them are in
[REFERENCE.md](REFERENCE.md).

### Step 3 — The significance test

This is the step that decides whether the list is useful or unusable.

Skip generic background nouns — "a chair", "the wind", "a door" — unless
they are plot-relevant or production-significant. The test is whether a
department has to do something specific about it. If the art department
must source, build, or track the object, it is an element. If it is set
dressing any warehouse pull covers, leave it out.

"Bunks undone" is dressing. "A child's drawing of a ship tacked to the
bulkhead" is a prop — someone has to make that drawing.

Under-tagging is the safer error. A missed piece of dressing costs
nothing; a list padded with every chair and mug is one a producer stops
reading.

### Step 4 — Hero versus background, and department

**Hero** props are handled, featured in a close-up, or load-bearing for
the plot. They need duplicates, they need continuity photographs, and
they get built rather than bought. **Background** props are present and
seen but never featured.

Assign each item an owning department: props, set dressing, picture
vehicles, costume, armoury, or special effects. See
[REFERENCE.md](REFERENCE.md) for where the lines fall — the prop versus
set dressing boundary in particular is a real budget line.

### Step 5 — Flag continuity risk

An object whose state changes across scenes is a continuity risk: a
cigarette case that is full then empty, a coat that is clean then torn, a
weapon that is loaded then fired. Flag those, cite the scenes that
disagree, and describe the change.

Be conservative. If you cannot cite two specific scenes that conflict, do
not raise a flag. An empty risk list is a valid and common result.

### Step 6 — Write the outputs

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

`props.csv` columns, in order:

    id, category, name, description, hero, department, quantity,
    continuity_risk, scene_count, scene_numbers, evidence

`category` is `prop`, `vehicle`, `wardrobe`, or `sfx`. `hero` is yes/no.
`continuity_risk` is a short phrase or empty.

`props.md` splits into four sections by category, each with a table
sorted hero first then by scene count, followed by a continuity section
listing every flag with its conflicting scenes.

### Step 7 — Report

Give the reader the count per category, the hero count, and every
continuity flag. Call out anything that reads expensive — armoury,
picture vehicles, breakaway builds, repeated hero duplicates — because
those are budget conversations rather than sourcing ones.
