---
name: character-breakdown
description: Builds the cast breakdown from a screenplay - speaking characters versus background extras, canonical names, first and last appearance, scene counts, and a Day out of Days grid. Use when the user asks for a cast list, character breakdown, who is in a script, speaking roles, background performers or extras, day out of days, character scene counts, or how big a part is in a .fdx, .fountain, .pdf, or .txt screenplay. Part of the Wonder breakdown skill family.
---

# Character Breakdown

Produces the cast list a casting director and a 1st AD work from: who
speaks, who is background, how often each appears, and which days each
one is needed.

This skill is self-contained. It needs no other skill installed.

## Workflow

```
- [ ] 1. Parse the screenplay into breakdown/scenes.json
- [ ] 2. Take the speaking cues as ground truth
- [ ] 3. Find the non-speaking roles the cues miss
- [ ] 4. Resolve aliases to canonical names
- [ ] 5. Classify and rank
- [ ] 6. Write the reports and the Day out of Days grid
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

### Step 2 — Speaking cues are ground truth

`scenes.json` carries a `speaking_characters` list per scene and a
project-wide roll-up, both derived from actual character cues with
`(V.O.)`, `(O.S.)`, and `(CONT'D)` already stripped. Anyone in that list
has dialogue and is therefore `char`. Do not re-derive this and do not
overrule it.

### Step 3 — Find the silent roles

The cue list only finds people who speak. Read the action lines to find
everyone else: the BARTENDER who only polishes a glass, the TWO DOCK
HANDS wrestling a crate, the CROWD OF MINERS. These are `extras`.

A role that never speaks anywhere in the script is `extras` even if the
script names it. A role that speaks anywhere is `char` everywhere, even
in the scenes where it is silent.

### Step 4 — Resolve aliases

Scripts introduce people before they name them. "A WOMAN (30s)" in scene
1 who becomes KORA in scene 3 is one character, `char-kora`, appearing in
both. Fold the alias in and record it in the report so a reader can check
the call.

Watch for the reverse trap: two characters sharing a descriptor are not
one character. Two different GUARDS in two different scenes stay separate
unless the script connects them.

### Step 5 — Classify and rank

Assign each character a role: `protagonist`, `antagonist`, `supporting`,
`minor`, or `background`. Base it on function in the story, not scene
count — an antagonist with six scenes still outranks a sidekick with
thirty. See [REFERENCE.md](REFERENCE.md) for how to make that call and
for the full category and id rules.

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

`characters.csv` columns, in order:

    id, category, name, description, speaking, role, first_scene,
    last_scene, scene_count, scene_numbers, evidence

`category` is `char` or `extras`. `description` is one sentence: what
they want and what is in their way. `evidence` is the verbatim phrase
that introduces them.

`day-out-of-days.csv` is the availability grid — see
[REFERENCE.md](REFERENCE.md) for the format and the status codes.

`characters.md` leads with a cast table sorted by role then scene count,
then one section per character with their description, arc in a sentence,
scene list, and introducing quote.

### Step 7 — Report

Give the reader the speaking-role count, the background-role count, the
top five by scene count, and any alias merges you made. Alias merges are
the most likely thing to be wrong, so surface them rather than burying
them in the file.

## The one rule that matters most

Speaking decides cast versus background, and it decides it across the
whole script rather than scene by scene. Getting this wrong changes what
a production pays a performer, so when a role sits on the line, check
every scene it appears in before you classify it.
