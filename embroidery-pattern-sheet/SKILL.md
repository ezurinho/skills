---
name: embroidery-pattern-sheet
description: Make a printable hand-embroidery pattern for a given hoop size: an A4 transfer sheet at 1:1 plus an A4 stitch guide with a colour rendering and a DMC thread table.
---

# Embroidery pattern sheet

Makes a two-page A4 pattern for surface embroidery in a round hoop:

1. **Transfer sheet**: black line art at actual size, for tracing onto fabric.
2. **Stitch guide**: a small colour rendering and a table of what to stitch, with which stitch, thread and strand count.

Both pages are artboards on one canvas made from the **Design** artifact type, side by side: `Transfer.dc.html` (x 0) and `Guide.dc.html` (x 874), each `{"w":794,"h":1123,"paper":"a4"}`. Follow the Design type's own instructions for files and publishing. If no Design type is listed, build the same two pages as one self-contained HTML page with an A4 page break between them.

## Inputs to settle first

- **Hoop diameter** (cm). Required. Ask if not given.
- **Motif**: text, picture, or both. When working from a photo of someone else's pattern, draw an original in the same style; never trace or copy its artwork. A short quote is fine to set.
- **Colours**: the user's wishes, else a small natural palette (4–7 threads).
- **Fabric colour**, if not white or natural linen.

## Units and geometry (fixed)

- 96 px per inch. 1 mm = 3.7795 px. 1 cm = 37.795 px.
- A4 = 794 × 1123 px, portrait, always.
- Hoop circle radius in px = hoop_cm × 37.795 / 2. Draw it as a dashed grey circle (`stroke="#8A8A8A" stroke-width="1.2" stroke-dasharray="6 6"`), plus a small light-grey centre cross.
- The transfer SVG uses a viewBox in px with width and height equal to the viewBox, so 1 unit = 1 px = actual size. Never scale the transfer SVG.
- Keep all design elements at least **10 mm (38 px) inside the hoop circle**, so nothing sits under the hoop ring.
- Largest hoop that fits on A4 with margins: **20 cm** (756 px). For a bigger hoop, say so and offer to tile the transfer across two A4 sheets with overlap marks. Don't shrink it.

## Page 1: transfer sheet

Top to bottom, inside `padding: 44px 38px 40px`:

- **Header**: the title in 22 px semibold, then one line: "Print at 100% (actual size, not "fit to page"). The dashed circle is the hoop edge."
- **The transfer SVG**, centred, at 1:1.
  - All lines `#2B2B2B`, `stroke-width 1.6`, round caps and joins, `fill="none"`.
  - Where shapes overlap (petals over a vine, for example), give the shape in front `fill="#FFFFFF"` so lines behind it are hidden. Only lines that will actually be stitched should show.
  - Dots for French knots: small filled circles, r ≈ 1.7–3 px.
  - Running stitch: dashed line.
  - Lettering is filled SVG `<text>` in a thin monoline face (Josefin Sans 300 via Google Fonts), so each stroke traces as one centre line.
- **Footer**: a row with
  - left, 2–4 short lines of instructions: how to transfer (tape to a window or lightbox, centre the fabric on the cross, water-soluble or heat-erasable pen), plus one line naming the stitch for each kind of line.
  - right, the **5 cm scale check**: a 189 px wide bracket (bottom and side borders only, 10 px high) labelled "Scale check: 5 cm".

The quote and art stay inside the safe area. Check the lettering's widest line against the wreath's inner edge at that height.

## Page 2: stitch guide

- **Top row**: title, hoop size, fabric and needle on the left; a **small colour rendering in the top-right corner**, about 300 × 300 px. Use the same SVG paths as the transfer, scaled with `viewBox`, coloured with the DMC hexes from the thread database, strokes about 1.2× heavier so the colours read. Keep the dashed hoop circle, on a plain white background: never fill the hoop with the fabric colour, even when the fabric isn't white.
- **Thread table**, full width, one row per target. Columns:

  | Target | Stitch | DMC | Strands |
  |---|---|---|---|
  | e.g. Lettering | Backstitch | swatch + "3799 Pewter Gray - Very Dark" | 4 |

  Use a real `<table>` with a header row and ≥1 px rules. The swatch is a 14 px circle filled with the thread's hex, with a thin grey ring for very light threads.
- **Below the table**: stitch order (background and stems first, flowers and fine details later, lettering whenever suits; light colours before dark ones next to them), plus any notes.
- Body text 14–16 px, nothing under 12 px.

## Default stitches and strand counts

These come from stitching a 19 cm hoop with lettering about 1 cm tall. Use them as the starting point and scale them with the design:

| Target | Stitch | Strands |
|---|---|---|
| Vine and plant stems | Stem stitch | 2 |
| Outlines (leaves, petals, shapes) | Backstitch | 2 |
| Fine details inside petals and leaves | Backstitch | 1 |
| Lettering (~1 cm capitals) | Backstitch | 4 |

The following are not tested yet; refine them with the user:

| Target | Stitch | Strands |
|---|---|---|
| Flower centres, berries, stars | French knot (1–2 wraps) | 2 |
| Small solid fills (tears, buds) | Satin stitch | 2 |
| Mist, dashed lines | Running stitch | 1–2 |

For much smaller lettering (under ~6 mm), use 2–3 strands; for larger lettering, consider split stitch or a double row.

## Drawing the art

- Generate the SVG with a short Python script rather than writing coordinates by hand: place elements in polar coordinates around the hoop centre and build each shape with a function. Useful parts are vines along a gently waving arc, almond leaves with a midrib on short stalks, alternating sides; five-petal blossoms with notched petals, vein lines and a centre with stamens; star lilies; closed buds with sepals; berry sprigs; leafy side sprigs.
- A wreath for a quote reads best open at the top: two branches rising from the bottom and ending in tapered tips, with a larger flower near the bottom centre.
- Keep a single shape list and generate both renderings from it: black on page 1, DMC colours on page 2.
- Before publishing, render the SVG to PNG locally (`cairosvg`) and look at it. Check density, balance, and that nothing collides with the lettering or crosses the safe area. Iterate on the drawing, not just the geometry.

## Choosing colours

- Pick threads only from the thread database (see "Thread database" below), and use their hex values for both the swatches and the colour rendering, so they always match.
- The hexes are approximate screen colours. Tell the user to check them against real skeins.
- Name each thread as "DMC <number> <name>".

## Delivering

Give the canvas link and one or two lines on what was made and any assumptions (hoop size, fabric, colours chosen). Mention that the printer must print at 100%, and that the 5 cm bar confirms it.

## Thread database

The DMC colours live in a separate file, so they don't fill the context. Never read the whole file; search it.

- `dmc-threads.csv` in this skill's folder: 454 DMC six-strand floss colours, columns `dmc,name,hex,r,g,b`, listed by colour family. Names follow the pattern "Family - Shade", e.g. "Dusty Rose - Very Dark".
- `scripts/dmc.py` searches it (Python standard library only):
  - `python3 scripts/dmc.py 3731 433 B5200`: look up by number.
  - `python3 scripts/dmc.py --name "pine green"`: every thread whose name contains the text.
  - `python3 scripts/dmc.py --near "#D9A0B0" -n 5`: the closest threads to a colour, by CIEDE2000 ΔE.
- `grep -i "dusty rose" dmc-threads.csv` works too for quick lookups.

If the files are not next to this SKILL.md (for example in a copy saved without them), download them first:

```bash
mkdir -p dmc && cd dmc
curl -fsSLO https://raw.githubusercontent.com/JeppeKlitgaard/skills/master/embroidery-pattern-sheet/dmc-threads.csv
mkdir -p scripts && curl -fsSL -o scripts/dmc.py https://raw.githubusercontent.com/JeppeKlitgaard/skills/master/embroidery-pattern-sheet/scripts/dmc.py
```

If neither works, say so and ask the user to attach `dmc-threads.csv`; don't pick colours from memory.

The data is from the MIT-licensed `dmc` dataset by Sharla Gelfand (github.com/sharlagelfand/dmc, originally compiled in adrianj/CrossStitchCreator), with that project's hex corrections applied. The hexes are approximate screen colours.
