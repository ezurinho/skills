---
name: gundamgungungun__create-xhs-concept-notes
description: Research, clarify, script, illustrate, typeset, and verify Chinese Xiaohongshu concept-explainer or knowledge-diagram notes. Use when Codex is asked to explain a scientific or technical concept as a unified series of at least four 3:4 portrait cards, especially requests involving a centered cover title, recurring character/IP, top-or-bottom copy, fixed corner marks, title alternatives, and a post body under 200 Chinese characters.
---

# Create Xiaohongshu Concept Notes

Produce a fact-checked Xiaohongshu note as one publishable package: one recommended title, two alternatives, a body of no more than 200 characters, and at least four 3:4 cards with consistent illustration and typography.

## Required resources

- Read [content-research.md](references/content-research.md) before researching or writing a new concept.
- Read [visual-system.md](references/visual-system.md) before planning or generating visuals.
- Read [image-prompts.md](references/image-prompts.md) before calling an image-generation tool.
- Read [qa-checklist.md](references/qa-checklist.md) before delivery.
- Copy [card-content.template.json](assets/card-content.template.json) for deterministic typesetting. Run [render_cards.py](scripts/render_cards.py) after textless artwork is ready.

## Workflow

### 1. Resolve the concept

Identify the requested term, audience, desired tone, and output count. Treat four cards as the default and minimum.

Before explaining the concept, browse and cross-check what it is, why it happens, how it is observed or implemented, where it is used, and which popular explanations are misleading. Prefer primary papers, official scientific institutions, standards, textbooks, and university course material.

If the term has materially different meanings, ask a focused clarification question before scripting. If the user explicitly delegates decisions, choose the broadest standard meaning, state the scope briefly, and proceed.

### 2. Write the content package

Build one compact narrative, not a list of disconnected facts. Default to this four-card arc:

1. Cover: concept plus one sharp question or contradiction.
2. Intuition: a concrete metaphor or short scene.
3. Mechanism: the decisive rule, formula, process, or experiment.
4. Payoff: application, consequence, and one misconception correction.

Keep metaphors vivid but mark their boundary. Never preserve a catchy analogy when it changes the scientific meaning.

Prepare:

- one recommended title and two alternatives;
- a post body of no more than 200 characters including hashtags;
- exact top and bottom copy for every card;
- optional speech-bubble copy only when a character is visibly speaking.

### 3. Lock the visual system

Use 1080 × 1440 px unless the user specifies another 3:4 size. Keep all explanation text at the top or bottom. Reserve the middle for the recurring IP or the main scene.

Default house style:

- cover: deep midnight navy, centered large concept title, restrained cyan and warm-gold highlights;
- inner cards: warm ivory background, deep-cobalt linework, generous whitespace;
- IP: one intelligent anthropomorphic quantum particle, pale cyan-white sphere, cobalt rim, restrained face, minimal limbs;
- cover marks: `2026`, `XZH`, and `Q·{{2–4 character abbreviation}}`;
- inner marks: page number only;
- formula: use once when it materially clarifies the mechanism.

Treat user-provided images as references unless the user explicitly asks to edit them. Do not copy their text, branding, exact artwork, or composition.

### 4. Generate textless artwork

Use the available image-generation skill/tool. Generate one artwork per card rather than asking for a multi-card collage.

Generate the cover first. Use it as the character and visual-system anchor for subsequent cards. Require clean top and bottom text-safe areas. Prohibit text, letters, numbers, formulas, logos, and watermarks in generated artwork; add all copy later through deterministic typesetting.

Inspect every output for character consistency, story accuracy, composition, and unwanted pseudo-text. Iterate with one targeted change at a time.

### 5. Typeset deterministically

Copy `assets/card-content.template.json`, replace all placeholder copy and artwork paths, and keep at least three `inner_pages` entries.

Run:

```bash
python scripts/render_cards.py \
  --config /absolute/path/to/content.json \
  --output-dir /absolute/path/to/output
```

Use a Python environment with Pillow. In Codex desktop, use the bundled workspace Python returned by `load_workspace_dependencies` when the system Python lacks Pillow.

The renderer preserves artwork, adds exact Chinese text, creates 1080 × 1440 PNGs, and writes a contact-sheet preview. Use `--force` only when the user requested replacement.

### 6. Verify and deliver

Render and inspect every final PNG at full size. Fix overflow, tiny type, misplaced text, inaccurate formulas, character drift, or inconsistent marks. Do not deliver only a contact sheet.

Deliver:

- links to every final card and the preview;
- one recommended title, two alternatives, and the final body;
- character count for the body;
- concise source links supporting the scientific claims;
- saved paths and the final image prompt set or a file containing it.

