---
name: uworld-flowchart-render
description: Render a UWorld-style flowchart/algorithm PNG from a structured JSON specification produced by the uworld-flowchart-logic skill. Trigger this skill after uworld-flowchart-logic has written a spec.json, or whenever the user hands you a flowchart spec and asks for a PNG. Also trigger when the user says "render this flowchart", "make the PNG", "draw the algorithm", or wants to regenerate an existing spec. Produces a PNG image matching the UWorld visual aesthetic: Arial typography, rounded white/colored boxes, thin black arrows, decision labels, ⊖ inhibitor glyphs, abbreviation footer, and the "Made with Claude (Omar Ahmad)" watermark. Emits a soft warning to stderr if the spec.sources array is empty or any node lacks a source field.
---

# UWorld Flowchart Render Skill

Renders a JSON spec into a PNG matching the UWorld aesthetic. Always runs AFTER `uworld-flowchart-logic`.

## Usage

```bash
SKILL_DIR="$HOME/Library/Application Support/Claude/local-agent-mode-sessions/skills-plugin/6a927da6-e027-4711-a478-5518c501fa97/4fd1d762-7dca-49ca-a112-6acafb5c3ad5/skills/uworld-flowchart-render"
python3 "$SKILL_DIR/scripts/render.py" path/to/spec.json --out path/to/output.png
```

Flags: `--svg-only`, `--width 1300`, `--engine graphviz`, `--no-watermark`, `--strict` (fail if `sources` empty).

## Dependencies

```bash
pip install cairosvg --break-system-packages
```

## Visual Style Constants

- Font: Arial / Helvetica; Title 19px bold; Node text 13px
- Box: rounded rect 7px radius, 1px black stroke
- Arrow: 1.5px black, filled triangle; dashed = indirect; inhibitor = red ⊖
- Watermark: "Made with Claude (Omar Ahmad)" 10px gray bottom-right
- Fills: white / blue #DCE7EE / salmon #F8DDD7 / yellow #FAF4D6 / green #E0EBD9 / gray #E8E8E8

## Source-Sanity Check

After loading the spec, the renderer:
1. Warns to stderr if `spec.sources` is empty or missing
2. Warns to stderr listing each node missing a `source` field
3. Adds a small "⚠ unsourced" badge to the bottom-left of the PNG if either check fails (suppress with `--no-source-badge`)
4. Aborts only with `--strict`

## After Rendering

1. Save the PNG to outputs folder.
2. Copy to `/Users/omarahmad/` so the user can open via `computer://` link.
3. Surface any source warnings to the user.
4. Reply with link + one-line summary.
