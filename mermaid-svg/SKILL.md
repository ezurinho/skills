---
name: mermaid-svg
description: Render Mermaid diagrams to committed SVG/PNG files and embed the picture directly beneath its own ```mermaid fence, so every diagram's source and rendered output sit side by side. Use whenever writing, editing, or being asked for a flowchart, architecture/sequence/ER diagram, or any mermaid block in a markdown doc, and whenever asked to render, export, regenerate, or resize such a diagram as an image.
---

# Mermaid diagrams: always ship the picture with the source

A bare ```mermaid fence only renders on hosts that support it (GitHub, some
viewers). In a plain editor, a diff, a PDF, or an offline copy it is unreadable
text. So **any mermaid fence written into a markdown file also gets a rendered
image committed next to it.** Source stays editable and diffable; the image
makes it visible everywhere.

## The rule

Whenever you add or change a ```mermaid block in a markdown file:

1. Write or edit the fence as normal.
2. Render it and embed the output immediately after the fence, in one step:

```bash
python3 ~/.claude/skills/mermaid-svg/scripts/render_mermaid.py \
  --from-markdown docs/deployment_plan.md \
  --out docs/media/architecture.svg \
  --embed --alt "Architecture: scrape → extract → embed → LanceDB"
```

That writes the SVG and inserts `![alt](media/architecture.svg)` after the
fence, with a path relative to the markdown file. It is idempotent: re-running
refreshes the existing embed instead of stacking duplicates.

3. If the file has several fences, pass `--index N` (0-based) and give each its
   own `--out` path.

**Never let the two drift.** The script always re-extracts the fence from the
file, so after editing a diagram, re-run the same command — do not hand-edit a
rendered SVG.

## Conventions

- **SVG, not PNG.** Vector stays sharp at any size and diffs as text. Use
  `--format png --width 1200` only when the target genuinely cannot show SVG.
- **Put images in a `media/` directory** beside the doc (`docs/media/`), not
  next to prose files.
- **Embed with `![alt](path)`**, never a bare link — a link does not display.
  Alt text should say what the diagram shows, not "diagram".

## Check the aspect ratio before accepting the result

`flowchart TB` stacks subgraphs vertically and very often yields an unusable
ribbon (a real case: 425×1941, 1:4.57). The script warns when a render exceeds
1:1.5. To compare directions without writing a file:

```bash
python3 ~/.claude/skills/mermaid-svg/scripts/render_mermaid.py \
  --from-markdown docs/deployment_plan.md --measure-layouts
```

Aim for roughly **1:0.4 – 1:1.2**. Switching the *top-level* directive to
`flowchart LR` fixed the case above to 1986×929 (1:0.47). Do not also flip the
subgraphs' inner `direction` lines — that overshot to 3208×322 (1:0.10), a
sliver that is worse than the original.

Changing the layout direction edits the doc's own source, so **say so, and
confirm it** rather than silently rewriting someone's diagram.

## Why the script exists (mermaid.ink's four traps)

Do not hand-roll these requests; each of these is a defect that ships silently.

1. **403 without a browser User-Agent.** Cloudflare answers the default
   `urllib` UA with `error code: 1010`. The script sends a browser UA.
2. **`/img/` returns JPEG, not PNG** — despite the route name. Saving those
   bytes as `.png` yields a JPEG with a lying extension. PNG requires an
   explicit `?type=png`.
3. **`?bgColor=` is ignored on `/svg/`.** The SVG comes back transparent with
   `#333` text: invisible on dark-themed pages. The script injects an opaque
   `<rect id="bg">` as the first child (`--background none` to opt out).
4. **The root is `width="100%"` with no height**, so the file has no intrinsic
   size and embeds stretch it to the container, scaling height to match — a
   tall diagram becomes thousands of pixels. The script pins `width`/`height`
   from the `viewBox`, keeping `max-width` so it still shrinks on narrow
   screens.

## Caveats worth stating to the user

- The service is a **third-party dependency reached by spoofing a bot check**.
  It works today and can break without warning; a 403 means that happened.
  Diagram source is sent to `mermaid.ink`, so do not render anything
  confidential this way.
- For an offline or vendored setup, `mermaid-cli` (`mmdc`) renders locally, but
  it pulls in Puppeteer/Chromium — a heavy install worth asking about first.
- **Artifacts need none of this**: they render ```mermaid fences natively, so
  publish the fence and skip the image.
