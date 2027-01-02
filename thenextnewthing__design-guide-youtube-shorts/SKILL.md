---
name: thenextnewthing__design-guide-youtube-shorts
description: Create, art-direct, and finish high-performing vertical YouTube Shorts for Andrew Warner's The Next New Thing. Use when Codex is asked to design, generate, revise, critique, or select a thumbnail; assemble or revise supplied video clips; clean speech audio; remove dead air; preserve clip order; or place an approved thumbnail as the video's first frame.
---

# Design Guide - YouTube Shorts

Create a 9:16 thumbnail that communicates one compelling promise in about one second. Preserve Andrew Warner as the recognizable human anchor while giving every topic a story-specific visual world.

## Route the task

- For thumbnail work, follow this file and the design-system reference.
- For video assembly or revision, read [references/video-workflow.md](references/video-workflow.md) completely and follow it as a separate workflow.
- When both are requested, finish and approve the thumbnail before inserting it into the video.

## Load the design system

Read [references/design-system.md](references/design-system.md) completely before choosing a concept or generating an image.

Inspect the five images in `assets/reference-thumbnails/` when visual range, identity treatment, composition, or the quality bar matters. Treat them as examples of range, not templates to copy.

## Gather inputs

Use what the user provides. Look for:

- title, premise, script, transcript, or URL;
- a current reference photo of Andrew;
- recent thumbnails to avoid resembling;
- channel performance data when the task asks for evidence-based selection.

If a public channel or video URL is supplied and current performance matters, use an applicable YouTube data connector before browser inspection. Rank by the metric the user requests; otherwise prefer current views and note the snapshot date. Do not claim private CTR or retention data unless supplied or authorized.

Do not block on missing inputs when a reasonable concept can be produced. Ask only when Andrew's identity must be preserved but no usable reference image is available.

## Find the click idea

Write one sentence each for:

1. **Promise:** What does the viewer get or discover?
2. **Curiosity gap:** What makes the result surprising, consequential, or unresolved?
3. **Visible proof:** What object, number, action, or scene can make the claim tangible?

Select one dominant idea. Do not illustrate every element of the video.

## Choose the headline

Propose three options, then select one.

- Prefer 2–6 words.
- Make the strongest noun, number, or verb dominant.
- Avoid repeating what the picture already communicates.
- Use a question mark for exploratory or disputed conclusions.
- Check exact spelling before delivery.

## Choose a fresh aesthetic

Choose the medium because it strengthens the story. Before generating, state:

> This aesthetic is appropriate because ___, and it makes the viewer feel ___.

Differ from the most recent thumbnails in at least three dimensions: medium, composition, typography, palette, lighting, metaphor, historical reference, or realism. A palette swap is not a new aesthetic.

Use the story-to-aesthetic routing table in the design-system reference. Do not default to generic neon circuitry, holograms, or arbitrary AI imagery.

## Generate

Use the available image-generation workflow for raster thumbnails.

- Treat Andrew's photo as an identity reference.
- Treat bundled thumbnails as quality and range references only.
- Design vertically at 9:16 and target at least 1080×1920 when supported.
- Keep Andrew, the proof object, and key text within the safe zones defined in the design system.
- For a 1080×1920 selected-frame thumbnail, keep every headline inside the channel-grid crop: `y=285–1635`; prefer `y=340–1560` for breathing room.
- If the frame also appears during Shorts playback, use the stricter interface-safe box for critical text: `x=48–888`, `y=288–1248`.
- Use one clear reading order and strong value contrast.
- Avoid unnecessary logos, tiny UI, watermarks, decorative arrows, and clutter.
- Never invent metrics, revenue, quotes, or product behavior.

Create one strong result by default. Produce multiple outputs only when they test genuinely different creative hypotheses or the user requests variants.

## Inspect and revise

Inspect the generated image at full size and mentally at mobile-thumbnail size. Check:

- Andrew remains recognizable and natural;
- expression matches the story;
- headline is exact and readable;
- hands, faces, phones, and repeated objects are structurally plausible;
- the visual count matches any stated number;
- no critical content falls near crop or interface danger zones;
- a simulated centered 4:5 crop still shows the complete headline with breathing room;
- the premise is understandable without reading a description;
- the result does not duplicate a bundled or recent aesthetic.

Make one targeted revision for any critical failure, then re-check.

## Deliver

Provide:

- the final PNG;
- exact headline;
- one short paragraph explaining the performance logic;
- exact generation prompt;
- the aesthetic-choice sentence;
- performance source and snapshot date when metrics influenced the concept.
