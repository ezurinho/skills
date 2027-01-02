---
name: autoclaw-pdf-ocr
description: Converts selected PDF pages into fresh images and extracts their text through AutoClaw OCR with page-level completeness tracking. Use when a user asks to read, extract, summarize, or analyze scanned PDFs, image-only PDFs, or PDF pages whose embedded text is missing or unreliable.
metadata: {"openclaw":{"requires":{"bins":["node"],"env":["AUTOCLAW_OCR_PROXY_URL","AUTOCLAW_OCR_PROXY_TOKEN","AUTOCLAW_CLAWPDF_MODULE_PATH"]}}}
---

# PDF OCR

Use the bundled deterministic client. Do not install Poppler, call `pdftoppm`, reuse old page images, fetch `/get_token`, or call the remote OCR endpoint yourself.

## Use when

- The user asks to read, extract, summarize, translate, or analyze a scanned PDF, an image-only PDF, or a PDF whose embedded text is missing, garbled, or polluted by watermarks.
- Embedded-text extraction returned empty or unreliable content for some pages and the user needs the real page text.
- Page images already rendered by this skill still need OCR (failed, skipped, or additional pages): run the `ocr` subcommand against the retained images directory instead of re-rendering or switching to another tool.

This skill returns the literal text of each page with page-level completeness tracking. Semantic understanding of pictures (scenes, objects, what a chart depicts) is out of its scope.

## Workflow

1. Run the readiness check:

```bash
node "$OPENCLAW_STATE_DIR/skills/autoclaw-pdf-ocr/scripts/pdf-ocr.mjs" doctor --json
```

2. Convert and recognize exactly the pages requested by the user:

```bash
node "$OPENCLAW_STATE_DIR/skills/autoclaw-pdf-ocr/scripts/pdf-ocr.mjs" run \
  --pdf "/absolute/path/document.pdf" \
  --pages "1-40" \
  --json
```

The command creates a unique task directory, renders fresh PNGs with bundled ClawPDF, sends one image per OCR request, and writes `manifest.json`, `combined.txt`, and per-page JSON/text files. It prints only a compact manifest; never expect OCR text inline.

3. Read `manifest.json` first. Continue only after checking:

- `requestedPages`
- `renderedPages`
- `succeededPages`
- `failedPages`
- `complete`

If pages failed, retry only those pages while the retained images still exist:

```bash
node "$OPENCLAW_STATE_DIR/skills/autoclaw-pdf-ocr/scripts/pdf-ocr.mjs" ocr \
  --input-dir "/task/directory/images" \
  --pages "7,12" \
  --output-dir "/task/directory" \
  --json
```

4. Read `combined.txt` or the per-page text files in bounded page groups, then analyze. Preserve original PDF page numbers in notes and output.

## Hard rules

- One OCR request contains exactly one image. The client automatically uses 2 workers, and the main-process broker caps aggregate upstream concurrency at 8. Neither value is a CLI option; never override them or launch parallel OCR CLI processes.
- Never claim full coverage unless `complete` is `true` and every requested page succeeded.
- For a partial result, name every missing page and avoid conclusions that depend on it.
- Do not print, inspect, persist, or expose OCR proxy credentials.
