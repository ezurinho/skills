---
name: to-tax-pdf
description: |
  Converts a Markdown document (typically produced by to-tax-deduction or to-tax-minimal)
  into a print-ready, Orange-branded PDF. Renders Mermaid diagrams, tables, and code blocks,
  and applies Orange corporate branding (logo block, orange accents, Helvetica styling).
  Use when the user wants to generate, export, or produce a PDF from a tax-deduction
  or technical handoff markdown file.

---

# Purpose

Take a Markdown file and produce a professional PDF in the same format as the
Orange R&D tax-deduction reference document:

- Orange logo block at the top of page 1
- large document title, optional subtitle, bold meta line (authors | org | city | date | version)
- numbered H2 sections with a thin rule underneath
- orange square bullet markers
- bordered tables, monospace inline code
- Mermaid diagrams rendered as vector graphics (neutral theme)
- A4 pages, print-ready

# Requirements

- Node.js (uses `npx marked` on first run; cached afterwards)
- Chrome or Edge (auto-detected; override with `CHROME_PATH` env var)
- Network access on first run only (downloads `mermaid.min.js` into the skill's
  `assets/` folder and fetches `marked` via npx)

# Usage

Run from this skill's directory (`to-tax-pdf/scripts/`):

```bash
node md2pdf.mjs <input.md> [output.pdf]
```

- If `output.pdf` is omitted, the PDF is written next to the input file with
  the same base name.
- Never edit the source markdown; the script is read-only on input.

# Input Format

The script reads optional YAML front matter:

```markdown
---
title: DAS–MQTT Bridge for Fiber Sensing Detections
subtitle: Implementation Details
meta: Mikołaj Tkaczyk, Aleksandra Krzemień | OIP | Warsaw | 21.09.2026 | v.0.1.0
---
```

- `title` — document title. If missing, the first `# H1` in the body is used
  (and consumed; it will not be repeated in the PDF body).
- `subtitle` — defaults to `Implementation Details` if not given. Set to empty
  string to omit.
- `meta` — single bold line under the subtitle (authors, org, location, date,
  version). Omitted if not provided.

Everything after the front matter is rendered as standard Markdown (GFM):
headings, lists, tables, fenced code blocks, inline code, bold/italic.

# Mermaid Support

Fenced ` ```mermaid ` blocks are rendered as centered vector diagrams using
Mermaid v11 with the `neutral` theme (gray nodes, pale yellow subgraphs —
matches the reference document). Diagrams avoid page breaks where possible.

If the local `assets/mermaid.min.js` is missing, it is downloaded once
automatically; after that rendering works offline.

# Workflow

1. Confirm the input markdown path (and output path if the user specified one).
2. If the markdown lacks front matter, ask the user for title / meta line, or
   offer to add front matter to a copy of the file. Do not silently invent
   authors or dates.
3. Run the script.
4. Verify the PDF was created and report its path. Open it for the user if asked.

# Branding Spec (for manual HTML fallback)

If the script fails, build the HTML by hand and print it with:

```bash
"<chrome.exe>" --headless=new --no-pdf-header-footer --virtual-time-budget=30000 --print-to-pdf="out.pdf" "file:///path/to/doc.html"
```

Style rules:

- Logo: 88×88 px `#FF7900` square, white bold lowercase "orange" + ™ in the
  bottom-left corner
- Font stack: `"Helvetica Neue", Helvetica, Arial, sans-serif`
- Title 26 pt bold; subtitle 17 pt regular; meta line 9.5 pt bold
- H2 20 pt bold with `1px solid #ccc` bottom border; H3 13.5 pt bold
- List markers: `list-style-type: square` with `li::marker { color: #FF7900 }`
- Tables: full-width, collapsed 1 px black borders, bold header row
- Inline code: Consolas, `#f2f2f2` background
- Accent color: Orange `#FF7900`; body text black
- `@page { size: A4; margin: 22mm 20mm; }`

# Troubleshooting

- **`npx marked` fails (offline)** — run `npm i -g marked`, then edit the
  script to call `marked` directly.
- **Chrome/Edge not found** — set `CHROME_PATH` to the browser executable.
- **Blank diagram in PDF** — first run needed network; check that
  `assets/mermaid.min.js` exists, delete it and re-run to re-download.
- **Mermaid syntax error** — the script prints the diagram index; fix the
  corresponding ` ```mermaid ` block in the source markdown.

# Limitations

- No page numbers in the footer (Chrome print-to-pdf does not support CSS page
  counters; the reference doc's minimal numbering is dropped).
- Helvetica Neue falls back to Arial on Windows unless installed.
