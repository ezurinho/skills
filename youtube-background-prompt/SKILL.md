---
name: youtube-background-prompt
description: Create polished AI image prompts for YouTube green-screen replacement and creator setup backgrounds, especially warm indoor botanical lounge scenes. Use when Codex needs to turn a user's YouTube studio, talking-head, podcast, mic, desk, cap, or green-screen frame into a copy-ready background/image-edit prompt with subject-preservation constraints, integration notes, and a negative prompt; optionally include a matching YouTube script-context prompt when the user asks for script guidance.
---

# YouTube Background Prompt

## Workflow

1. Identify whether the user wants an image-edit prompt for an existing frame or a standalone background-generation prompt.
2. If the user provides or references a source frame, preserve the person and all front setup elements exactly: face, skin tone, clothing, cap text, microphone, mic arm, desk, pose, expression, subject shadows, and framing.
3. Build the background around a warm indoor botanical lounge unless the user explicitly asks for another environment.
4. Keep the foreground empty. Put decor in the midground/background so it sits behind the creator and does not collide with the subject silhouette.
5. Include lighting, materials, depth of field, palette, realism/integration instructions, and a negative prompt.
6. If the user asks for YouTube script help, add a short script-context prompt that tells a writing agent the visual tone, creator setup, and intended atmosphere. Do not draft a full script unless requested.
7. If the user asks for an actual generated image and an image-generation/editing tool is available, use the prompt to create it. Otherwise provide the prompt package only.

## Reference Pattern

Read `references/botanical-lounge-pattern.md` when drafting or adapting the prompt. It contains the source JSON pattern and the reusable anatomy behind it.

## Output Format

Return a copy-ready prompt package:

```text
IMAGE EDIT PROMPT
[One detailed prompt paragraph or structured prompt, depending on the target tool.]

SUBJECT PRESERVATION
[Exact details to keep unchanged.]

BACKGROUND DETAILS
[Scene, lighting, layers, materials, palette, and blur.]

INTEGRATION NOTES
[Color matching, shadow consistency, edge separation, realism.]

NEGATIVE PROMPT
[What must not change or appear.]

OPTIONAL YOUTUBE SCRIPT CONTEXT PROMPT
[Only include when requested: a concise prompt for a writing agent to match the warm, calm, botanical studio atmosphere.]
```

For standalone background generation, rename the first section to `BACKGROUND GENERATION PROMPT` and omit subject-preservation wording that depends on a source image.

## Prompt Rules

- Use concrete visual nouns over vague ambience: potted snake plants, leafy houseplants, hanging greenery, terracotta pots, ceramic pots, wooden sideboard, vertically stacked books, woven lampshade, decorative pieces, stone or concrete floor.
- Specify layered composition: no foreground additions; midground plants; background furniture, lamp, books, silhouettes, and decor.
- Specify lighting direction: warm diffused sunlight from large windows on the right, with soft lamp warmth from the left, unless the user's frame clearly requires another direction.
- Preserve believable camera behavior: shallow depth of field, soft bokeh-like background blur, clean subject-background separation, no distorted perspective.
- Match the source subject's exposure and warmth. Do not introduce neon, futuristic, overexposed, or artificial-glow elements unless the user explicitly asks.
- Keep prompts direct enough for image tools. Avoid explaining why the prompt works unless the user asks.
