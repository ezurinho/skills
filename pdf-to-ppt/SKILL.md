---
name: pdf-to-ppt
description: Convert a PDF file into a native PowerPoint presentation (.pptx) by analyzing each page with Claude Vision via subagents and reconstructing slides with editable text, real bullet points, and matching colors. Use when asked to "convert pdf to ppt", "pdf to powerpoint", "make slides from pdf", "turn pdf into presentation", or "export pdf as pptx".
license: MIT
metadata:
  author: kirsche
  version: "3.0"
allowed-tools: Bash Read Write Task
---

## Instructions

Convert a PDF into a native PowerPoint (.pptx) presentation. Each page is rendered to a PNG image, then a spawned subagent analyzes the image and extracts content structure (title, bullets, body text, colors). A build script reconstructs each slide as native `python-pptx` elements — selectable and editable text, real bullet points, and matching color themes.

No `ANTHROPIC_API_KEY` is required — image analysis is delegated to subagents.

### Step 1 — Collect inputs

Ask the user (or infer from context):

1. **Input PDF path** — path to the source PDF (required)
2. **Output PPTX path** — where to save the result (optional; default: same name as input with `.pptx`)
3. **DPI** — rendering resolution (optional; default: `150`)
4. **Slide size** — width × height in inches (optional; default: `13.33 × 7.5` = 16:9 widescreen)
5. **Fallback mode** — embed page as image if analysis fails (optional; add `--fallback` to build script)

### Step 2 — Render PDF pages to images

```bash
PAGES_DIR=$(mktemp -d)
PAGES_JSON=$(uv run --script /path/to/skills/pdf-to-ppt/scripts/pdf_render.py \
  <input.pdf> --output-dir "$PAGES_DIR" [--dpi 150])
```

`PAGES_JSON` will be a JSON array like:
```json
[{"index": 0, "path": "/tmp/.../page_001.png"}, ...]
```

> **Note**: Use `--script`, not `uv run python`. Without `--script`, uv skips inline
> dependency resolution and the script will fail with `ModuleNotFoundError`.

### Step 3 — Spawn subagents to analyze each page

For every entry in `PAGES_JSON`, spawn a **Task** with `subagent_type: "general-purpose"`.
Spawn all pages **in parallel** (send all Task calls in a single message) for best performance.

**Prompt template** (substitute the actual `image_path` for each page):

```
Read the image at <image_path> using the Read tool.
Analyze it as a presentation slide and return ONLY a valid JSON object —
no markdown, no code fences, no extra prose.

Schema:
{
  "layout": "title_slide" | "title_content" | "section_header" | "blank",
  "title": "main heading text, or empty string",
  "subtitle": "subtitle/tagline (cover slides only), or empty string",
  "content_blocks": [
    {"type": "bullets", "items": ["bullet text", "  indented sub-bullet"]},
    {"type": "paragraph", "text": "body text"},
    {"type": "two_column", "left_blocks": [...], "right_blocks": [...]},
    {"type": "visual", "description": "brief description of chart/diagram/image"}
  ],
  "background_color": "#RRGGBB",
  "title_color": "#RRGGBB",
  "body_color": "#RRGGBB"
}

Rules:
- Preserve all text exactly as written on the slide
- Use "title_slide" only for the opening/cover page
- Use "section_header" for a slide with one large centered section title and little else
- For sub-bullets, prefix items with 2 spaces per indent level
- For charts, tables, diagrams, or any non-text visual, use type "visual"
- Colors: if unsure, use "#FFFFFF" for light backgrounds and "#222222" for dark text
- Omit content_blocks if there is no body content
```

Collect the JSON response from each subagent. If a subagent fails or returns
invalid JSON, record `null` for that page.

### Step 4 — Write the analyses JSON file

Assemble results into a list (one entry per page, in order) and write to a temp file
using the Write tool:

```json
[
  {"image_path": "/tmp/.../page_001.png", "data": {<analysis object>}},
  {"image_path": "/tmp/.../page_002.png", "data": null},
  ...
]
```

Save to e.g. `/tmp/pdf_analyses.json`.

### Step 5 — Build the PPTX

```bash
uv run --script /path/to/skills/pdf-to-ppt/scripts/pdf_build.py \
  /tmp/pdf_analyses.json <output.pptx> \
  [--width 13.33] [--height 7.5] \
  [--fallback]
```

### Step 6 — Report results

Tell the user:
- Output file path
- Number of native slides created vs. total pages
- File size
- Any pages that failed analysis (and whether fallback was used)

### Notes

- Spawn subagents for all pages **in parallel** for best performance
- Output text is **selectable and editable** — unlike an image-embed approach
- Visual elements (charts, diagrams, images) become italic placeholder text; they cannot be reconstructed natively
- Use `--fallback` to ensure every page produces a slide even if analysis fails
