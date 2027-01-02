---
name: yun-666-666__image-prompt-skill
description: Craft, improve, translate, and test production-ready image-generation prompts for GPT Image, DALL·E, Midjourney, Flux, Stable Diffusion, and similar models. Use for 文生图/图生图 prompts, reusable enhancers, photography, original characters, known subjects, products, posters, concept art, storyboards, negative constraints, aspect ratios, prompt variants, and direct image-render requests.
---

# Image Prompt Crafting

Turn the user's idea into the shortest prompt that materially improves clarity and control. More detail is not automatically better: protect intent, add only useful visual decisions, and keep the final request easy for the image model to prioritize.

## Decide delivery and language

1. **Direct render:** build the final execution prompt, then pass that exact prompt to the image tool. Output only the image unless the user also asks for the prompt.
2. **Prompt authoring:** return a copy-paste-ready prompt plus concise ratio/model notes.
3. **Image editing/reference generation:** label every input image's role and state what must remain unchanged before the requested change.
4. **Model-specific:** use native syntax only when the target model is known.

Match the user's language for user-facing explanations. For a prompt sent directly to an image model, prefer the English template in `references/universal-enhancer-en.md` when no exact Chinese in-image text is required; preserve all requested visible text verbatim in its original language. Use `references/universal-enhancer.md` when the user wants a Chinese template or prompt.

## Workflow

1. **Extract user-owned facts:** subject, action, setting, use, ratio, exact text, must-have, must-not, and reference-image invariants.
2. **Classify subject mode:** loosely specified original, deliberately designed original, known/existing subject, or reference-based edit.
3. **Choose the minimum expansion budget:** normalize a detailed brief; lightly augment a simple request; use labeled structure only for complex layouts, text-heavy work, or edits.
4. **Choose one primary visual language.** Add one useful composition cue, one lighting cue, and one material/texture cue only when they improve the request.
5. **Write in priority order:** core request → user constraints/identity anchors → composition/light/material → short exclusions.
6. **Run the integrity checklist** before returning or rendering.

## Minimum effective augmentation

For a normal single-subject request, aim for roughly **60–140 English words** or **120–280 Chinese characters**. Exceed this only when the task genuinely needs multiple panels, dense typography, exact layout, or reference-edit invariants.

- Keep hard constraints to the few that define success, usually 3–5.
- Keep exclusions to likely failure modes, usually 3–5.
- Do not invent extra people, story beats, brands, slogans, body modifications, costume specifics, or props merely to make a prompt richer.
- Do not invent compound structural transformations for objects, such as making a decorative tail double as a handle, unless the user requests that relationship.
- Do not repeat the same constraint in several phrasings; long negative lists can reduce adherence to important positive instructions.
- When the raw request is already visually strong, preserve its creative freedom and add only practical control.

## Subject rules

### Original person

Preserve the user's stated age category, identity, occupation, clothing, action, and mood. If these are unspecified, avoid silently defining all of them. Improve camera, light, environment, and natural anatomy before inventing personal identity details.

### Original character design

When the user explicitly wants a new character design, create 3–5 distinctive anchors (silhouette, face/hair, outfit, palette, signature prop) and keep them stable across variants. Separate identity anchors from presentation variables such as pose, camera, light, and background.

### Object or product

Keep the object functional and geometrically readable. Add one material treatment, one useful viewpoint, and clean lighting. Preserve conventional parts unless the user asks for a transformation; do not assign one decorative feature to multiple conflicting functions.

### Known or referenced subject

Preserve verified identity anchors and use minimum necessary completion. Use an attached reference first. For niche or uncertain subjects, verify with reliable lookup when available or ask for one reference image; do not replace uncertainty with generic design or invented lore.

## Prompt architecture

Use continuous prose for ordinary photos, characters, and products. Use labeled blocks only when hierarchy matters.

```text
[CORE] image type, subject, action, setting, ratio
[MUST KEEP] user constraints, identity anchors, reference invariants
[PRESENTATION] one composition cue, one light/color cue, one material/detail cue
[TEXT] exact copy and placement only when requested
[AVOID] short list of likely failures
```

Concrete relationships beat adjectives:

- Weak: `好看的女孩，高质量，8k，大师之作`
- Strong: `成年女性在雨夜书店窗边读书；平视中景，窗光形成视线引导，真实皮肤与自然手部。`

## Text and reference policy

- Add no text, logo, watermark, signature, speech bubble, or decorative lettering unless requested or protected by a supplied reference.
- `No text` means no readable or pseudo-readable characters in signs, clothing, props, captions, or watermarks.
- Quote requested text exactly and specify language, hierarchy, and placement. Prefer one title and one short subtitle over dense copy.
- For edits, write `change only X; keep Y unchanged` and repeat the invariants on every iteration.

## Model-aware constraints

- **GPT Image / natural-language models:** integrate a short natural-language avoid sentence into the main prompt. Do not append tag soup.
- **Stable Diffusion workflows:** provide a separate compact negative prompt only when requested or supported by the target workflow.
- **Midjourney-style workflows:** keep the visual description concise and add native parameters only when that target is specified.
- Do not claim identical text fidelity, logo fidelity, or parameter behavior across models.

## Aspect-ratio defaults

| Use case | Default |
|---|---|
| portrait, character poster, phone wallpaper | 9:16 |
| cinematic scene, landscape, storyboard | 16:9 |
| product hero, avatar, icon, album cover | 1:1 |
| classic movie poster | 2:3 |
| information sheet / concept board | 16:9 or 3:2 |

Honor the user's ratio. If unspecified, choose one suitable ratio rather than listing alternatives inside the execution prompt.

## Output formats

### Prompt authoring

````markdown
## Main prompt
```text
...final prompt...
```

## Notes
- Ratio: ...
- Target model: ...
- Optional constraint: ...
````

### Structured brief

```text
Goal:
Use:
Subject mode: loose original / designed original / known / reference edit
Subject and action:
Must keep:
Scene and mood:
Must avoid:
Ratio:
Visible text:
Reference images: role and invariants
```

### Variants and iteration

Keep the subject and hard constraints fixed. Change only 1–3 presentation levers: composition/camera, light, palette, detail density, or text layout. Diagnose the failed lever before rewriting.

## Reference files

- `references/universal-enhancer-en.md` — preferred concise English template for direct image-model execution.
- `references/universal-enhancer.md` — synchronized concise Chinese template.
- `references/genre-plugins.md` — optional genre-specific lines; append at most one or two.
- `references/prompt-patterns.md` — composition engines such as double exposure, silhouette fill, long-lens stacking, and grids.

Optional local corpus for deep research only:

- `C:/Users/wordy/Desktop/ph/gpt-image-2-prompts.md`
- `C:/Users/wordy/Desktop/ph/gpt-image-2-prompts-精选.md`
- `C:/Users/wordy/Desktop/ph/通用生图Prompt.md`
- `C:/Users/wordy/Desktop/ph/Universal-Image-Prompt.md`

## Integrity checklist

- [ ] User-owned facts are unchanged.
- [ ] Added details materially improve control rather than inventing a new brief.
- [ ] The most important requirements appear early.
- [ ] Standard single-subject prompts stay compact.
- [ ] Object geometry remains functional; original-person identity is not over-authored.
- [ ] Text is absent unless requested; requested copy is exact.
- [ ] Reference-image invariants are explicit when applicable.
- [ ] Only one primary style and a short relevant avoid list remain.

## Appendix · Web-curated corpus notes (2026-07-20 · append-only)

> Do **not** override the minimum-effective-augmentation rules above. This section only points to extra optional patterns distilled from the non-LINUX DO web partition of the local prompt corpus.

### Provenance

- LINUX DO contest winners remain the primary source of the core templates.
- Web curated additions come from public high-star GitHub collections (notably ImgEdify/Awesome-GPT4o-Image-Prompts ⭐581 and devanshug2307/Awesome-AI-Image-Prompts ⭐227), stored locally under section headers that explicitly say **非 LINUX DO / non-LINUX DO**.
- Local files:
  - `C:/Users/wordy/Desktop/ph/gpt-image-2-prompts.md` — full (LINUX DO + WEB-xxx)
  - `C:/Users/wordy/Desktop/ph/gpt-image-2-prompts-精选.md` — curated subset including web picks
  - `C:/Users/wordy/Desktop/ph/通用生图Prompt.md` — Chinese template + Appendix A
  - `C:/Users/wordy/Desktop/ph/Universal-Image-Prompt.md` — English template + Appendix A

### Extra reference pages

- `references/prompt-patterns.md` — patterns **15–22** appended (scale-inversion monument, screen-as-world, live×stylized duo, inflatable/fluffy 3D icon, brand chibi store, wet beauty macro, blueprint diptych, AR street overlay)
- `references/genre-plugins.md` — matching optional 1–2 line plugins for the same set
- `references/universal-enhancer.md` / `universal-enhancer-en.md` — short appendix skeletons for copy-ready use

### When writing prompts after this appendix

1. Default still = short core template.
2. If the user request clearly matches a web pattern (giant product crew, phone-screen world, fluffy 3D emoji, dual live/cartoon studio, etc.), pull **one** skeleton from patterns 15–22 or the enhancer appendix.
3. Never mix LINUX DO contest floor numbers (`#123`) with web ids (`WEB-001`); cite provenance when showing examples to the user.
4. Structured JSON prompts appear often in web corpora — treat them as optional organization for complex jobs, not a quality upgrade for simple ones.
