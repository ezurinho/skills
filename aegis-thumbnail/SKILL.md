---
name: aegis-thumbnail
description: "Use when creating YouTube/video thumbnails, covers, or thumbnail alternatives for a video: propose clickable hook angles, compose a 1280x720 high-contrast mascot/brand thumbnail locally with Pillow (outlined 2-4 word hook, accent word, optional mascot/logos/background), or generate artwork prompts for an image model. Triggers: thumbnail, cover image, youtube cover, kapak resmi, kucuk resim, thumbnail A/B, mascot thumbnail, high CTR cover."
version: 1.0.0
author: aegis
triggers:
  - "thumbnail"
  - "youtube thumbnail"
  - "cover image"
  - "kapak resmi"
  - "kucuk resim"
  - "mascot thumbnail"
  - "high ctr cover"
  - "thumbnail ab"
---

# aegis-thumbnail

Produce scroll-stopping thumbnails with a repeatable formula, not random decoration. Follow the project's media policy (`~/.agents/MEDIA-PRODUCTION.md` if installed); default deliverable is **1280×720 PNG/JPG, 16:9** (YouTube), readable at sidebar size.

Local composer: `scripts/thumbnail.py` (Pillow required; stdlib otherwise). Resolve the script from this skill directory; never hardcode absolute paths in a project.

## The formula: 4 ingredients, nothing more

1. **One subject / mascot** — on-model, expressive pose matching the video's emotion; if the channel is anonymous, the mascot *is* the identity (never a real name/handle/likeness).
2. **One 2–4 word hook** — huge bold CAPS, white + **one accent word**, thick black outline. Never just repeat the video title; open a curiosity gap the video closes.
3. **Relevant tool/brand logo(s)** — make the topic legible in one glance (optional, bottom-left).
4. **High-contrast background** — dark base + one strong accent color; bright, clean, one focal point.

Blink test: it must read in ~0.25 s at sidebar size. If not, remove an element.

Design levers: curiosity gap · risk/negativity · contrast (before/after, X→Y) · concrete number/timeframe · authority · one focal point · keep the **lower-right corner clear** (platform duration badge) · text left + mascot right reads best. Hook patterns: `references/hook-patterns.md`. Mascot contract & anonymity/safety: `references/character-and-safety.md`. Artwork prompts: `references/prompt-template.md`.

## Workflow

1. **Read the video brief:** title, description/topic, target emotion, existing brand/mascot assets. Identify the single most clickable angle.
2. **Propose 2–3 concepts** (unless told "just fire"): hook words, accent word, composition (mascot pose + background + logo), pattern used. Let the user pick, or produce alternatives.
3. **Obtain artwork without wasting money:** reuse existing mascot/background/logo assets when available. For new AI artwork (mascot pose/background), use the host's image-generation tool only when the user asked/approved paid generation; generate **text-free art** (models mangle text) and always compose the hook locally. Never download Chromium or run external APIs without approval.
4. **Compose locally:**

```bash
python "<skill-dir>/scripts/thumbnail.py" compose \
  --hook "Build Faster Agents" --accent "Faster" \
  --mascot "assets/mascot.png" --background "assets/bg.png" --logo "assets/tool.png" \
  --out "<thumb-out>/video-thumb.png" --json
```

Options: `--font PATH` (bold TTF/OTF; otherwise resolved from system fonts/env `AEGIS_THUMB_FONT`), `--bg-color`, `--accent-color` (default warm gold `#e8b23a`), `--text-color`, `--outline-color`, `--outline-width`, `--mascot-position right|left`, `--mascot-size 0.15-0.65`, `--scrim 0-255` (dark text-side scrim over background images), `--max-lines` (default 3), `--align left|center`, `--no-uppercase`, `--width/--height` (default 1280×720; use 1080×1920 only for vertical covers and inspect the result). Without `--background` the script draws a subtle dark gradient from `--bg-color` and `--accent-color`.

Layout rules the script enforces: hook auto-shrinks to fit the safe text box (left of mascot when mascot is right), outlines keep contrast, logos sit bottom-left, the lower-right duration area stays clear, output size is verified after writing. If the hook cannot fit it exits 2 — shorten it instead of forcing tiny text.

5. **Inspect the result visually** with an image viewer/read before delivery. Check: readable at 320px wide, accent word pops, no clipped glyphs, mascot not cut awkwardly, lower-right clear, brand colors consistent.
6. **Save** to the agreed output folder (e.g. `$THUMB_OUT` or a job's `outputs/`), with descriptive names and A/B variants (`...-a.png`, `...-b.png`). Deliver the paths.

## Artwork direction

- Background: dark base + one accent; avoid neon clutter, gradient mesh, glassmorphism, 3D gloss, fake UI or stock-photo collage.
- Mascot: same reference image/pose contract every time; keep silhouette readable against the background; leave clean edges (transparent PNG).
- Text is composed by Pillow, never baked into AI art.

## Quality gate / common mistakes

- More than 4 ingredients, two competing focal points, or a hook that duplicates the title.
- Tiny text at sidebar size, low contrast (no outline/scrim), accent color on too many words.
- Real person's face/name/handle on an anonymous channel; fake logos or claims the video does not deliver.
- Ignoring the lower-right badge zone or bottom UI overlays.
- Presenting AI art without inspecting it (extra fingers, garbled logos, off-model mascot).
- Claiming A/B performance without measuring; variants are hypotheses, track CTR with the platform's test tool.

## Verification

```bash
python "<skill-dir>/scripts/thumbnail.py" --help
python "<skill-dir>/scripts/thumbnail.py" compose --hook "ONE COMMAND" --accent "COMMAND" --out "<tmp>/thumb.png" --json
```
