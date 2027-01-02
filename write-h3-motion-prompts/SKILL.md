---
name: write-h3-motion-prompts
description: Create, rewrite, or diagnose MiniMax H3 and H3 Max prompts for T2VA, I2VA, FL2VA, L2VA, Ref2VA, ComfyUI, and Continuum. Covers camera choreography, timed motion, exact on-screen text, motion graphics, multi-clip continuity, and experimental structured spatial prompting with normalized BBOX, stable element IDs, semantic animation, and hybrid JSON plus natural-language reinforcement. Do not present experimental structured fields as an official MiniMax schema or promise hard spatial control, exact timing, or exact typography.
---

# Write H3 Motion Prompts

Produce a copy-ready English H3 prompt from the user's concept. Preserve dialogue, lyrics, names, labels, and required on-screen text exactly as supplied unless the user explicitly asks for translation or correction.

## Core rule

Choose the simplest representation that matches the requested control:

- **Ordinary H3 generation:** use clear natural language and official H3-style field formatting when useful.
- **Motion graphics:** use semantic actions, readable phases, exact-text rules, and concise sequencing.
- **Structured spatial control:** use stable IDs, normalized BBOX information, and short semantic reinforcement together. Treat this as experimental soft semantic grounding through the H3 text-conditioning path, not as a hard latent-space mask or an official MiniMax JSON API.
- **Precise frame-level temporal control:** explain that prompt-only control is approximate; do not invent a guarantee that exact coordinates will be linearly interpolated at exact frames.

## Workflow

1. Determine the generation mode, aspect ratio, reference inputs, exact visible text, audio needs, continuity needs, and required motion. Infer harmless omissions; ask only when a missing choice materially changes the result.
2. For motion-design or kinetic-typography requests, read [references/motion-graphics-guide.md](references/motion-graphics-guide.md).
3. For T2VA, I2VA, FL2VA, L2VA, Ref2VA, ComfyUI, Continuum, first/last-frame alignment, or official field formatting, read [references/h3-output-format.md](references/h3-output-format.md).
4. For BBOX, Canvas, JSON, element IDs, Subject/Object/Text/Graphic, start/end layout, infographic animation, or spatially structured prompts, read [references/structured-prompt-guide.md](references/structured-prompt-guide.md).
5. Convert the brief into a compact design contract: scene, stable elements, spatial relationships, motion semantics, camera behavior, exact-text rules, sound, and ending state.
6. Audit identity, layout, text spelling, motion direction, timeline order, reference labels, and final-state requirements before returning the prompt.

## Output strategy

### Default natural-language prompt

Use when the user does not explicitly need structured spatial control. Prefer direct, concrete actions over abstract cinematic adjectives. Keep camera instructions subordinate to the primary subject motion.

### Official-style H3 envelope

Use only when the workflow benefits from the official-style fields documented in `h3-output-format.md`. Keep official field names separate from any experimental structured block.

### Hybrid structured prompt

Use when the user wants Canvas/BBOX/layout control or motion-graphics element control. Preferred pattern:

1. short scene description;
2. compact structured element block;
3. short resolved natural-language summary of spatial relationships and motion;
4. exact-visible-text whitelist when text is present;
5. camera and audio instructions only when needed.

Do not rely on coordinates alone when the requested relation is important. Reinforce critical relations semantically, for example `subject_a remains on the left of subject_b`, while keeping the structured IDs and boxes stable.

## Structured-control principles

- Normalize 2D coordinates to a `0–1000` `xyxy` space when a Canvas/BBOX workflow uses that convention.
- Keep UI colors separate from model-facing IDs. Prefer IDs such as `subject_a`, `object_a`, `title`, and `chart_a`; do not use `red` or `blue` as semantic IDs unless color itself is intended.
- Use one element record to keep `id`, `type`, description/text, BBOX, and animation concept close together when generating new structured prompts.
- `Subject`, `Object`, `Text`, and `Graphic` are useful authoring categories, but they are not claimed as official MiniMax schema values.
- For exact visible text, put the literal text in its own field or quoted rule and state that no additional text should appear when that matters.
- For motion graphics, semantic effects such as `fade in`, `slide in`, `scale up`, `grow up`, and `radial fill` are generally more appropriate than pretending the model is a deterministic keyframe engine.
- For start/end layouts, use `start_bbox` / `end_bbox` or `start_bbox_2d` / `end_bbox_2d` only as soft trajectory anchors and add a short natural-language transition description.
- Numeric `depth`, `z`, easing curves, and exact velocity should not be invented as reliable H3 controls without user-provided evidence or an explicit experimental request.

## Motion and timing

- Use `None` conceptually when no motion instruction is needed; do not add `static` merely to fill a field.
- Use explicit hold/static language only when the user wants the element to remain fixed.
- For ordered motion graphics, sequence meaningful phases instead of one-second micro-shots.
- Prefer semantic timing such as `first`, `next`, `then`, `finally`, or broad time windows when exact timing is not essential.
- When exact duration belongs to the generation workflow rather than the prompt, do not duplicate or override it inside a reusable prompt skill unless the user asks for timing text.

## Output

- Default to one copy-ready English prompt followed by a short `Recommended settings` note only when settings are actually useful.
- Keep the prompt proportional to the task. A single action should stay compact; complex motion graphics may use sections and timestamps.
- Distinguish observed H3 behavior from guaranteed behavior. Say `experimental`, `soft`, `approximate`, or `condition-dependent` when appropriate.
- Do not call the experimental structured format `H3-Context-IR`, `official H3 JSON`, or `native BBOX control` unless a cited official source explicitly supports that wording.
- If the user asks only for critique or repair, preserve the original concept and make the smallest necessary changes.

## Quality gate

Confirm that:

- each element has one stable identity and an unambiguous description;
- critical spatial relationships are represented once structurally and reinforced briefly in natural language when needed;
- UI-only color labels are not leaking into semantic IDs;
- readable text is defined as complete exact layers and unwanted extra text is prohibited when necessary;
- every motion phase has one dominant motion law;
- camera motion does not compete with the main transformation;
- timestamps, when used, are ordered and non-overlapping;
- first/last-frame or start/end anchors do not contradict the requested motion;
- style locks describe the rendering method rather than only the mood;
- the ending explicitly states hold, cut, loop, or handoff behavior when relevant;
- no unsupported promise is made about exact BBOX fit, Y-axis placement, depth, frame-perfect timing, or perfect typography.

## Sources and evidence policy

Use official MiniMax H3 guidance for official field formatting and prompt-writing rules. The structured spatial section also incorporates observed ComfyUI/H3 experiments and Qwen3-VL grounding conventions; keep those observations clearly labeled as experimental rather than official H3 schema.

Primary references:

- https://github.com/MiniMax-AI/MiniMax-H3/tree/main/.agents/skills/h3-prompt-writing
- https://github.com/QwenLM/Qwen3-VL
- https://x.com/ailker/status/2093165511920046289
