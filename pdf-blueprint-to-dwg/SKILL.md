---
name: pdf-blueprint-to-dwg
description: >-
  Convert architectural and structural PDF blueprints (vector CAD PDFs or scanned
  engineering drawings) into 1:1 mm native AutoCAD (.dwg) files with distinct GB/T
  layer systems (A-* vs S-*), ISO lineweights (LWDISPLAY=1), Chinese TrueType fonts,
  and native dimensions/text/arcs. Use when converting PDF/image floor plans,
  structural framing plans, or legacy blueprints into DWG files, separating
  architecture and structure disciplines, or applying CAD layer and lineweight
  standards.
---

# PDF Blueprint to Native AutoCAD DWG

Convert single- or multi-page architectural and structural PDF blueprints into clean,
editable, `1:1 mm` native AutoCAD (`.dwg`) drawings using Python (`fitz`, `win32com`).

## Workflow

Follow these 6 steps in order. Never dump raw unlayered strokes onto layer `0`, and
never write into AutoCAD before inspecting an offline visual preview.

### 1. Probe PDF & Extract Inspection Tiles
Run [scripts/inspect_pdf.py](./scripts/inspect_pdf.py) on the target PDF:

```powershell
python "<skill_dir>\scripts\inspect_pdf.py" "<input.pdf>" "<scratch_dir>"
```

Inspect the output to determine each page's **pipeline type** and **discipline**:
- **Vector PDF** (`drawings > 100`, e.g., CAD exported to Word/PDF): extract exact
  vector coordinates via `fitz`, calibrate `pt -> mm` against known column centers or
  axis spacings, classify primitives into semantic layers, and replace stroked text,
  axes, columns, and dimensions with native AutoCAD entities.
- **Scanned Raster PDF** (`drawings == 0`): inspect the auto-sliced high-res crops
  (`01_axes_bottom`, `02_axes_right`, quadrants, details, title block) via `read_file`
  to transcribe every axis spacing, beam ID, slab rebar callout, elevation, detail
  section, and note before building parametric geometry.
- **Discipline**: separate **Architectural (`建筑平面图`)** vs **Structural
  (`结构平面图`)** per page. Produce **one `.dwg` per page** when converting
  multi-page sets, sharing a **single `(0, 0)` grid origin** across all pages so arch
  and struct plans overlay directly in AutoCAD/XREF/YJK.

### 2. Apply Discipline Standards & Lineweights
Read [references/layers-and-lineweights.md](./references/layers-and-lineweights.md)
for the exact `A-*` vs `S-*` layer tables, ACI colors, linetypes (`CENTER`, `DASHED`),
and GB/T 50001 / 50105 ISO lineweights (`0.13 mm`–`0.50 mm`).
- Always enable `LWDISPLAY = 1` so lineweights display immediately in AutoCAD.
- Preserve elevated PDF stroke widths (`width >= 0.075 pt` or heavy filled dashes like
  structural `圈梁`) via thicker layer lineweights (`0.40–0.50 mm`) and polyline width.

### 3. Build Drawing Using Bundled Emitter
Import `DrawingRecorder`, `ARCH_LAYERS`, `STRUCT_LAYERS`, `render_preview`,
`connect_autocad`, and `emit_to_autocad` from
[scripts/cad_emitter.py](./scripts/cad_emitter.py).
See [references/conversion-patterns.md](./references/conversion-patterns.md) for
vector-classification rules, text-masking tolerances, bent axis leaders, waffle-beam
trims, rotated columns, and `1:20` cross-section details.

### 4. Offline Visual Preview First (`--preview`)
Always run `render_preview()` first and inspect the generated PNG with `read_file`:
- Verify zero overlapping axis bubbles (bend leaders for close axes like `300 mm` apart).
- Verify zero leftover stroked text fragments and zero clipped windows/door arcs.
- Verify chamfered corners, diagonal beams, canopies, and detail spacing.

### 5. Emit Native `.dwg` via `win32com` AutoCAD COM
Run `connect_autocad()` + `emit_to_autocad()` (outside sandbox if COM requires desktop
session access). For multi-page sets, pass `close_after_save=True` so no `.dwl`/`.dwl2`
lock files remain; for a single drawing in a user-opened AutoCAD window, pass
`close_after_save=False` so it stays open and zoomed (`ZoomExtents`).

### 6. Verify Before Reporting
Confirm on disk and from AutoCAD readback:
- Every `.dwg` exists with non-zero size and zero stray `.dwl` locks (if closed).
- Actual ModelSpace entity count per layer matches planned counts (`0` `<err>` items).
- Layer lineweights read back non-negative (`13`–`50`) and `LWDISPLAY = 1` is active.

## Bundled Resources
- [scripts/inspect_pdf.py](./scripts/inspect_pdf.py) — PDF vector/raster probe + high-res cropper
- [scripts/cad_emitter.py](./scripts/cad_emitter.py) — Reusable `DrawingRecorder`, `ARCH_LAYERS`/`STRUCT_LAYERS`, offline previewer, and `win32com` AutoCAD emitter
- [references/layers-and-lineweights.md](./references/layers-and-lineweights.md) — GB/T `A-*` / `S-*` layer & ISO lineweight reference + COM pitfalls
- [references/conversion-patterns.md](./references/conversion-patterns.md) — Vector classification, text masking, parametric reconstruction & detail patterns
