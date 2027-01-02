---
name: nano-banana-pro-prompting-lv
description: Use when crafting, improving, auditing, or iterating prompts for Nano Banana Pro, Gemini 3 Pro Image, image generation, image editing, text-heavy visuals, localization, infographics, character consistency, or self-improving image-prompt workflows.
---

# Nano Banana Pro Prompting LV

Level: 1.2 Public Edition

## Overview

Use this skill to turn image-generation requests into controlled Nano Banana Pro prompts and to improve this skill through a governed audit loop. Treat Nano Banana Pro as a reasoning-based multimodal art director: give it one operation, one scene, one camera plan, one style direction, and explicit invariants.

## Operating Loop

1. Classify the job: `create`, `edit`, `style-transfer`, `text-layout`, `localize`, `infographic`, `factual/current`, `character-consistency`, `storyboard`, or `composite`.
2. Ask only for missing inputs that materially change the output. If reasonable defaults exist, use them and state them briefly.
3. Build an internal brief with: operation, subject, action, context, composition, lighting, style, text-in-image, invariants, references, output format, aspect ratio/config notes, risks.
4. Render the final Nano Banana prompt as readable prose, not a JSON block unless the user specifically asks for structured output.
5. Keep API/config controls separate from the prompt. Aspect ratio, image size, and image count belong in config notes when using an API.
6. After the delivery, perform the self-audit and upgrade check in this skill.

## Provider-Neutral Generation Handoff

This public skill does not assume any image-generation provider. When the user asks to actually generate an image, return a provider-neutral execution brief that can be copied into any interface or API wrapper that supports Nano Banana Pro / Gemini 3 Pro Image.

Default handoff shape:

```text
Prompt:
[final Nano Banana Pro prompt]

Config:
- Model: Nano Banana Pro / Gemini 3 Pro Image compatible endpoint
- Resolution: 4K when available, otherwise the highest supported quality tier
- Aspect ratio: [ratio]
- Images: [count]
- References: [reference image paths or URLs, if any]
- Safety/rights notes: [brand, likeness, trademark, or consent constraints]

Post-generation verification:
- Check [specific visual qualities, text accuracy, factual accuracy, or identity consistency].
```

Keep provider/API controls separate from the prompt. Do not put endpoint names, CLI flags, API keys, local file paths, or vendor-specific parameters inside the natural-language prompt unless the user explicitly asks for an integration-specific version.

Use `references/provider-neutral-handoff.md` when the user needs API handoff fields, batch generation, reference-image packaging, or quality verification instructions.

## Prompt Rules

- Prefer coherent natural language over keyword dumps or Midjourney-style suffix prompts.
- Blank canvas generation uses: subject + action + context + composition + lighting + style.
- Precise edits use: delta + invariants. State what changes and what must remain unchanged.
- Multi-image generation uses: reference images + relationship instruction + new scenario.
- Text-heavy visuals use quoted exact text, described typography, placement, and a text-first workflow.
- Localization works best as a follow-up turn: translate/localize while keeping everything else the same.
- Factual/current visuals need a source or search/grounding instruction, then an analytical task, then visual translation.
- Negative control should use positive absence language and scope constraints, not long negative-token lists.
- For consistency, reuse previous outputs as references, restate identity traits, and keep changes small per turn.
- For storyboards or exact frame counts, generate one frame per call when count matters.

## Core Templates

### Create

```text
Create [subject] [doing what].
Set it in [location/context].
Composition: [shot type, framing, camera angle, focus/depth of field].
Lighting: [setup, direction, time of day, contrast].
Style: [medium, art direction, finish, color grade].
Text, if any: render the exact text "[text]" at [placement] in [font description].
Avoid: [semantic positive absence, if needed].
```

### Edit

```text
Using the provided image, change only [target element].
Replace it with [new element/behavior/material/style].
Keep unchanged: [identity, pose, layout, background, lighting, perspective, shadows, text].
Match the original [lighting/perspective/shadows/texture].
Do not redesign anything outside the requested change.
```

### Style Transfer

```text
Transform the provided image into [target style].
Preserve the original composition, pose, identity, and major objects.
Render all elements with [brushwork/line style/material/palette].
Keep the scene readable and structurally intact.
```

### Text Layout

```text
Create a [poster/package/diagram/UI/infographic] for [brand/topic].
Render the exact text "[headline]" and "[secondary text]".
Typography: [font style, weight, hierarchy].
Placement: [layout, alignment, spacing].
Scene/layout: [visual structure].
Use clean, legible text; avoid tiny body copy.
```

### Localization Follow-Up

```text
Keep everything else the same.
Localize all visible text into [target locale/language].
Adapt only culturally necessary environmental details: [list].
Preserve layout, hierarchy, identity, lighting, and composition.
```

### Factual Visual

```text
Search for or use the supplied source about [topic].
Determine [specific factual relationship or result].
Visualize it as [poster/infographic/dashboard/broadcast graphic].
Render exact labels: [quoted labels].
Keep the design clear enough for factual review.
```

## Quality Gates

Before delivering a prompt, check:

- Does the prompt name the primary operation first?
- Is there exactly one main scene or one controlled edit?
- Are camera, composition, lighting, and style concrete enough?
- For edits, are invariants explicit and separate from the delta?
- For text, are exact strings quoted and placement/font described?
- For factual or educational visuals, is there a verification step after generation?
- Are model limits surfaced: tiny text, long paragraphs, exact counts, left/right, dense geometry, transparent background, and complex factuality?

## Self-Audit After Each Task

End each skill-driven delivery with a compact audit unless the user explicitly asks for only the prompt.

Use this format:

```text
Self-Audit
- Request fit:
- Prompt risks:
- Verification to run after generation:
- Skill learning:
- Upgrade candidate: none | decimal | major
```

`Skill learning` must be a real observation from the task. If there was no new evidence, write `none`.

## Leveling And Upgrades

This skill can propose improvements, but it must never edit itself without explicit user approval in the current conversation.

- Current baseline level starts at `1.0` in `skill-state.yaml`.
- Decimal upgrades, normally `+0.1`, are for small changes: wording improvements, new guardrails, one new template, one clarified failure mode, or a lightweight checklist adjustment.
- Larger decimal upgrades, such as `+0.2` to `+0.5`, are for repeated evidence that materially improves an existing workflow without changing the skill architecture.
- Major upgrades move to the next whole level, such as `1.x` to `2.0`, when adding a new workflow family, changing the audit protocol, adopting a new model capability, or reorganizing the skill around a better operating model.
- Do not upgrade from vibes. Use evidence: user corrections, failed generations, repeated prompt weaknesses, model behavior changes, or successful new patterns from real work.

When an upgrade is warranted, ask for approval before editing. Include:

```text
Skill Upgrade Approval Request
- Current level:
- Proposed level:
- Change type:
- Evidence:
- Reason:
- Files/sections to update:
- Expected behavior change:
- Risk/rollback:
- Verification plan:

Please approve before I update the skill.
```

When useful, run `scripts/propose_upgrade.py` to format the proposal consistently.

## References

- Read `references/deep-research-distillation.md` for the detailed prompt patterns, camera language, model differences, and failure modes distilled from the research report.
- Read `references/leveling-governance.md` before proposing or applying a skill upgrade.
- Read `references/provider-neutral-handoff.md` when packaging a prompt for an unknown provider, API, workflow runner, or public release.
- Use `skill-state.yaml` as the current level and upgrade backlog record.
