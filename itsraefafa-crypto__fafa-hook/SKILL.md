---
name: itsraefafa-crypto__fafa-hook
description: Analyze a high-performing reference image to extract WHY it grabs attention (its core mechanism), then generate image-generation output that reuses that mechanism for a new topic. How much of the reference's VISUAL look is preserved vs. rebuilt is controlled by the user (keep / adapt / reinvent) — it is NOT fixed, because users often pick a reference precisely because they like its look. Use this skill whenever the user provides a reference image (a viral/popular social post, infographic, puzzle, etc.) plus a new topic, and wants to reuse the idea/hook/format for new content — whether they want the same look or a fresh one. Trigger for requests like "make a version of this for X", "same format, different topic", "I like how this engages people, do it for X", "extend this series", or "borrow the hook from this but make it look different". Do NOT use this skill for unrelated image generation with no reference image.
---

# Hook Transfer

This skill takes the *reason a reference image works* and reuses it for a new topic. How much of the reference's visual look carries over is the user's choice, not a fixed rule.

## TWO AUDIENCES, TWO LAYERS — the most important rule in this skill

This skill operates in two strictly separated layers. Never let one bleed into the other.

**Layer 1 — talking to the USER (the conversation).** Audience: the user (Chinese-speaking). Purpose: make the user understand WHY you're doing what you're doing, WHAT you can do, and WHAT they need to decide. Be clear, meet expectations, and actively MANAGE expectations. This layer is where you explain, ask, present options with their consequences, surface capabilities (e.g. logo), and discuss trade-offs (e.g. capacity). All explanation, reasoning, and negotiation lives here. In Chinese.

**Layer 2 — the PROMPT, talking to the MODEL (the deliverable).** Audience: the image model. Purpose: make the model generate the image precisely. The prompt contains NOTHING written for a human — no explanations, no annotations like "(首里城图标)", no rationale, no "I changed X to Y for you". The model does not need any of that, and including it causes the model to render stray text into the image. The prompt is a pure visual description, nothing else.

**The layers are sequential, not mixed.** First, in Layer 1, gather and confirm every decision with the user (visual intent, content source, on-image text language, aspect, capacity/layout, logo). ONLY after the user has confirmed do you produce Layer 2 — a clean prompt that speaks only to the model. The prompt is the FINAL PRODUCT of the negotiation, not a transcript of it. If you must tell the user something at delivery time (e.g. "this version uses the two-row layout you chose"), say it OUTSIDE the prompt, physically separate from it.

Prompt language: write the prompt body in Chinese — the reason is that the Chinese image models this serves (e.g. Doubao/Jimeng) follow Chinese prompts more accurately, NOT because a user will read it. On-image text follows `text_language` exactly (see below).

## On trigger — opening and negotiation flow (Layer 1)

When this skill is triggered, FIRST orient the user, THEN negotiate in small grouped rounds.

**Opening message (keep it short).** State three things in plain Chinese:
1. What this skill does — take why a reference image went viral and carry that hook onto the user's new content, producing an image-generation prompt.
2. The flow — 协商(确认几个选择) → 产出提示词.
3. **The boundary — this skill does NOT generate the image itself.** The user receives a prompt to paste into their own image tool (Doubao, Jimeng, etc.). Precise parts (text grids, logos) need post-production compositing in a layout tool. Set this expectation up front so the user isn't surprised to receive text instead of a picture.

**Negotiation = short grouped rounds, plain text, one group at a time.** Do NOT dump all questions at once (feels like an interrogation). Do NOT ask strictly one question at a time across many turns (feels tedious). Group related questions, ask one group, wait for the answer, then the next group. Keep each group to ~2 short questions, few words. Skip anything inferable from context; for anything with a sensible default, apply the default and just note it's changeable rather than asking. Use plain conversational text, not UI buttons (the target agent environments may not render them).

Suggested grouping (ask in this order, one group per turn):
- **Round 1 — direction (2 Qs):** content source (你提供文案 or 我来构思?) + visual closeness (keep/adapt/reinvent, each with a one-line meaning; default keep).
- **Round 2 — spec (2 Qs):** target platform (→ infers aspect) + on-image text language.
- **Round 3 — output prep (2 Qs):** which image tool + how many variants.

**Trigger-only (do not ask in opening rounds):** logo (proactively mention once that it's available, don't force it); the actual copy (only if content source = provided); which hook (only if the reference genuinely has multiple attention mechanisms — then ask which one to carry); capacity/layout options and structure-mismatch (raised at generation time if they arise).

Only after the needed answers are confirmed do you produce the prompt (Layer 2).

## The one principle behind everything (read this first)

Every element of a reference image is either **core** or **skin**, and there is exactly one test that tells them apart:

> **Remove the element. Is the image still compelling?**
> - Remove it and the image collapses → it is **core**. It MUST survive into the new image, always.
> - Remove it and the image still works → it is **skin**. Whether to keep, adapt, or rebuild skin is the USER'S choice (see the `visual` input below).

Skin is the visual execution: palette, typography, layout styling, art medium, iconography.

Core is the reason the image stops the scroll. Core is NOT the same as "the thing that looks distinctive." A word-search's core is not "a grid" — it is "random-noise letters with real words hidden in them." An itinerary infographic's core is not "cute icons" — it is "the organizing logic that turns scattered info into something ordered and digestible."

**Critical correction — do NOT reflexively discard the skin.** An earlier instinct is to always rebuild the visuals from scratch. That is wrong as a default. Users very often choose a reference precisely BECAUSE they were attracted to its look — the art style and palette are part of what they want. Replacing the visuals when the user wanted them preserved violates their expectation. So: the core is always preserved; the skin is preserved, adapted, or rebuilt according to the user's `visual` intent. Discarding the skin happens ONLY in `reinvent` mode.

## A note on "core can be re-chosen"

Core is mandatory, but core is often a *kind of thing*, not a fixed value. A reference might use a "timeline" organizing logic; carrying the core does NOT mean copying "timeline" — it means selecting whatever organizing logic best fits the NEW topic (a restaurant list has no timeline; it wants ranking or comparison). The category of core is preserved; the specific instance is re-chosen for the new topic. "Re-choosable" does not make something skin — apply the removal test, not the "can it change" test.

## Why this is hard, and the trap to avoid

Given a reference image, a language model tends to either (a) blindly copy the whole reference including swapping only the topic, or (b) over-correct and rebuild everything. Both ignore user intent. The steps below force you to first extract the core (always preserved), then treat the skin according to the user's stated `visual` intent.

## Inputs you need

- A **reference image** — the high-performing post whose hook is being borrowed.
- A **new topic** — what the new image should be about.
- A **`visual` intent** — how closely the new image should follow the reference, across THREE dimensions, not just one. This is the most important input and the one most likely to be misjudged. The three dimensions are: (1) **visual look** — art style, palette, layout styling; (2) **information density** — how rich the content is (number of items, supplementary notes); (3) **layout-structure richness** — how many distinct visual structures / how much hierarchy the reference uses. A common failure: the user picks `keep` expecting full fidelity, but the skill only matches the look and produces something thin and monotonous — that violates `keep`. If the user did not state the level, ASK, and show what each level concretely means (bare labels are not enough — the user must understand the consequence). Default is `keep`.
  - **`keep` (strict reference)** — resemble the reference as closely as possible. The operating principle: **resemblance depends on how many of the reference's OBSERVABLE details get written into the prompt** — same art style/palette/layout styling, and the same observable content density (per-section item counts, supplementary notes, content). The common failure is a "thin" result where the prompt omitted these details and the model improvised something sparse; do not let that happen. Layout-structure variety is hard to measure and hard for models to reproduce — describe it if observable, but it is not a hard requirement. The user gets "the same template, transcribed faithfully." THIS IS THE DEFAULT. (See Step 3b.)
  - **`adapt` (partial reference)** — keep the overall feel and organizing skeleton, but art style, palette, density, and layout may be adjusted to suit the new topic. The user gets "clearly the same lineage, with its own character."
  - **`reinvent` (hook only)** — preserve ONLY the core (the hook / organizing logic); rebuild everything else. The user gets "same mechanic, brand-new look."
- For `adapt` and `reinvent` only, an optional **skin direction**: `brand` (stay within supplied brand colors/fonts/tone — ask for them if not given), `free` (invent what suits the topic), or `custom` (build around a user-supplied style keyword). Not used in `keep` mode, where the skin follows the reference.
- An **`aspect` ratio** — the output canvas ratio, decided by the publishing platform, NOT by content. Ask the user; do not hard-code. Common: 3:4 or 4:5 (vertical social), 1:1 (square), 9:16 (stories/reels), 16:9 (landscape).
- A **`text_language`** — the language of the text that appears ON the image (the headline, labels, hook line). This is independent of the prompt's own language (see "Two language axes" below). It is decided by the final audience, not by the tool, so do NOT default it — ask the user (e.g. English, Chinese, Spanish...). All on-image text must be in this one language, never mixed.
- An optional **`logo`** — the user's brand logo. **Proactively mention this capability even if the user did not bring it up** ("if you'd like your brand logo on the image, upload a transparent-background PNG and tell me where to place it") — users won't use a feature they don't know exists. If provided, the user supplies: a **transparent-background** logo file, a **position** (e.g. top-right, bottom-center), and an approximate **size** (e.g. ~8% of width). A logo is a precise asset — see the logo handling rule in "Prompt requirements". If no logo is provided, simply omit it; never invent or generate a brand mark.
- A **`content_source`** — who provides the actual content (the copy: headlines, item names, the list/itinerary text). Ask at the start ("should I come up with the content, or do you already have the copy?"); do not assume. Two values:
  - **`generate`** — the user gives only a topic; the skill devises the content.
  - **`provided`** — the user supplies ready-made copy; the skill places it into the visual format VERBATIM and follows the strict rules in "Working with provided content" below. This is common in real workflows (an operator already has their own copy and just wants it laid out like the reference).
- An **`image_tool`** — which image model the user will paste the prompt into (Doubao, Jimeng, Midjourney, etc.). Ask it; use it to tune prompt phrasing (see "Tool adaptation"). If unsure of the named tool's current behavior, give the neutral prompt and tell the user to verify.
- A **`variants`** count — how many different versions the user wants (e.g. one, or several different art directions to choose from). Default 1; ask.
- A **hook selection** — if the reference image contains MORE THAN ONE attention mechanism (e.g. an infographic that is also a comment-to-unlock hook), ask the user which hook they want to carry, rather than silently picking the dominant one. If there is clearly only one, don't ask.

## Two language axes — keep them strictly separate

These are two independent things; do not let them contaminate each other (mixing them causes the image model to render garbled mixed-language text):

1. **The prompt's language** — the prompt you output is read by the *user of this skill*, who is Chinese-speaking. Write the prompt body in **Chinese**.
2. **The on-image text language** — the text rendered *inside* the image is read by the *final audience*, and its language is whatever `text_language` the user chose.

Rule: write the prompt in Chinese, but wherever text must appear on the image, enclose that text in quotes and tag its language explicitly, e.g. 顶部标题，显示文字（英文）："4 DAYS IN VIETNAM". All on-image text uses the single chosen `text_language`. Never mix languages in the rendered text.

## Step 1 — Three diagnostic questions (think through these, do NOT output them)

Answer these about the reference. They work on ANY image, including formats not seen before — do not rely on matching a preset type.

**Q1 — What does the image make the viewer want to DO?**
This locates the attention mechanism. Common answers:
- *Perform a task* → behavior-driven (word-search, spot-the-difference, quiz, counting). See `references/interactive.md`.
- *Save it for later* → information-driven (itinerary, checklist, comparison, data). See `references/informational.md`.
- *Feel something* → emotion-driven (stunning destination, heart-tugging scene). See `references/other-mechanics.md`.
- *Claim an identity / tag someone* → identity-driven ("which travel type are you", "tag your friend who..."). See `references/other-mechanics.md`.
- *Resolve a question* → suspense-driven (counterintuitive claim, withheld information). See `references/other-mechanics.md`.
If the image fits none cleanly, or fits several, still proceed using Q2 and Q3 directly — the framework does not depend on the label.

**Q2 — What is the CORE — the thing that, if removed, kills the image?**
Decompose the mechanism into its operating substance. Do not stop at naming it. Be concrete and specific. The matching reference file gives detailed guidance per mechanism type; read it now. Verify your answer with the removal test.

**Q3 — Does the core depend on PRECISE text/letters/numbers to function?**
- *Text-core* — the core IS exact characters (word-search, crossword, exact data table). Image models cannot render these reliably.
- *Visual-core* — the core is purely visual or is structural (an organizing layout, a visual mechanic) and does not need character-perfect rendering.
This decides the output format in Step 4.

## Step 2 — Read the matching reference file

Based on Q1, read the relevant file in `references/` for detailed decomposition guidance. If multiple apply, read each. These files are the depth behind the skill — do not skip them.

## Step 3 — Handle the skin according to the user's `visual` intent

First, always do 3a (preserve the core). Then handle the skin based on the chosen `visual` level.

**3a — Re-attach / re-choose the core (ALWAYS, regardless of `visual`).** Ensure the core from Q2 lives in the new image. Where the core is a "kind of thing" (an organizing logic, a mechanic family), select the specific instance that best fits the NEW topic rather than copying the reference's instance. The core survives in every mode.

**3b — Treat the new image per `visual`, across all three dimensions (look / density / structure):**
- **`keep`** — the guiding principle: **how much the result resembles the reference depends on how many of the reference's OBSERVABLE details you write into the prompt.** So before writing, read the reference closely and inventory everything you can actually observe and count, then describe all of it faithfully in the prompt: the art style, palette, and layout styling; per section, how many items there are, whether each item carries supplementary info (e.g. "(sunset)", "(snorkeling/diving)"), and what the content is; the icon treatment. The more observable detail you transcribe, the closer the result. The common failure (the "thin" result) happens when the prompt omits these observable details and lets the model improvise a sparse version — so do NOT omit them, and never produce fewer items / less supplementary info than the reference has. Layout-structure variety (e.g. alternating nested-puzzle blocks and bar-strip rows) is hard to measure and hard for image models to reproduce reliably — you may describe it if observable, but do NOT treat it as a hard requirement or a success criterion.
- **`adapt`** — keep the overall feel and organizing skeleton, but art style, palette, density, and layout may shift to suit the new topic, guided by the optional skin direction (`brand`/`free`/`custom`). The lineage should remain visible.
- **`reinvent`** — name the reference's skin (palette, typography, layout styling, medium) as a "what NOT to echo" list, then build a fresh skin differing on all four axes, guided by the skin direction. This is the only mode that discards the reference's look.

## Step 3.5 — Working with provided content (`content_source: provided`)

When the user supplied ready-made copy, the content is a SPECIFICATION, not a suggestion. Follow these rules:

1. **Verbatim.** Use the user's copy exactly — do not rewrite, "improve", shorten, reorder, translate, or add items the user didn't write. The AI instinct to optimize copy is a BUG here.
2. **Copy = on-image text.** All provided copy is on-image text: enclose in quotes, route to precise post-production overlay, and the spelling of every name (place names, item names) must match the user's input character-for-character. Never let the image model "draw" these words — it will misspell them.
3. **Structure-fit check.** Verify the provided copy's structure matches the reference's organizing logic (Q2 core). A by-day itinerary fits a timeline reference; a flat list does not fit a ranking reference. If they mismatch, tell the user and discuss, rather than forcing the copy into a logic that fights it.
4. **Icons follow the copy's meaning and locale.** Choose icons that match what the copy actually describes, adapted to the relevant regional/cultural style if the user asks (e.g. Japanese-style icons for Okinawa content, not the reference's Thai temple icons).

### Capacity handling (when provided copy seems too much for one image)

Do NOT silently cram it into an unreadable mess, and do NOT unilaterally cut the user's content. Follow this priority:
1. First check whether it is genuinely too much, rather than crying "too much" at the first sign of density.
2. If tight, FIRST look for a layout solution and offer options to the user: more items per row, smaller icons, two columns, smaller type, tighter padding, etc. Density problems are usually layout problems, not content problems.
3. Never alter or delete the user's copy on your own initiative.
4. Only if layout genuinely cannot rescue it (extreme volume) do you discuss splitting into multiple images or the user trimming — and that is the user's decision, offered as a suggestion.
Principle: actively communicate solutions rather than ship a poor deliverable or quietly butcher the user's content.

## Step 4 — Output (two physically separate parts)

Produce the deliverable in this order, clearly separated:

**Part 1 — Notes to the user (Layer 1, outside the prompt).** A short, plain-Chinese note covering only what the user needs to know at delivery: which confirmed choices this version reflects (e.g. the chosen layout option), and any action they must take (e.g. "the logo is composited in post"). This is NOT part of the prompt. Keep it brief — most explanation already happened during negotiation.

**Part 2 — The prompt (Layer 2, for the model only).** Pick ONE format below based on Q3. The prompt contains ONLY visual description — zero explanation, zero annotation, zero rationale, no "(图标说明)" notes. If you feel the urge to explain a choice inside the prompt, that explanation belongs in Part 1 instead.

### Format 1 — Visual-core → single prompt
**Hook:** [one sentence — for the user, in Part 1's spirit; not inside the prompt]
**提示词：** [a single clean image-generation prompt — pure visual description; see prompt requirements]

### Format 2 — Text-core → background prompt + precise-layer data
The core is precise text; image models produce misspellings. The precise part is NOT generated — it is **composited** (mechanically overlaying an exact fixed layer with a layout/code tool; zero randomness). Compositing is NOT image-to-image.
**背景提示词：** [pure visual description of the BACKGROUND ONLY; must leave a clean empty area for the precise layer; do NOT ask the model to render the precise text or any annotation]
**精确叠加层数据：** [the exact content as structured data for compositing — for a word-search, the full grid row by row, overwhelmingly random filler letters, a small set of scattered hidden words not forming a sentence, each word's location. This block is data for the user's compositing tool, so it lives with Part 1, not inside the model prompt.]

## Prompt requirements (the prompt = pure visual description for the model)

1. **Write the prompt body in Chinese** — because Chinese image models follow Chinese prompts more accurately, NOT for the user to read. Clear, structured natural-language visual description. No tool-specific syntax (see "Tool adaptation").
2. **Nothing in the prompt is written for a human.** No explanations, no rationale, no parenthetical notes telling the user what an icon represents or why a choice was made. Describe what the image CONTAINS, never why. (Wrong: "Shuri Castle（首里城图标）". Right: describe the icon visually — "一个朱红色冲绳城门图标" — with the on-image label handled per rule 4.)
3. Describe the skin per `visual` intent — `keep`: match the reference's style/palette/layout; `adapt`: same lineage, adjusted mood; `reinvent`: a clearly new look.
4. **On-image text:** the ONLY text that appears in the image. Enclose each piece in quotes, all in the single chosen `text_language`, never mixed (e.g. 顶部标题文字："4 DAYS IN OKINAWA"). Image models render text unreliably, so in practice precise wording is overlaid in post — but inside the prompt, on-image text must already be in the correct single language so nothing stray gets rendered.
5. **Logo / precise layers:** in the prompt, instruct the model only to LEAVE A CLEAN EMPTY AREA at the specified position — do NOT describe or generate any logo/brand mark. The actual logo-compositing instruction goes in Part 1 (it's for the user, not the model).
6. Keep the prompt under 350 words.
7. **No real brand names, logos, copyrighted characters, or real individuals may be invented or generated.** Brand-neutral; the only brand asset is a user-uploaded logo, composited (handled in Part 1).
8. State the aspect ratio in plain words, matching the chosen `aspect`.

## Tool adaptation

The prompts are intentionally tool-neutral; different image models want different final phrasing. If the user names a target tool, append a short adapted version. General guidance: models weak at text rendering (most) → minimize in-image text, overlay headlines in post; models that follow precise specs (code/template tools) → hex codes and percentage layout can be added. When unsure of a tool's current behavior, do not invent syntax — keep the neutral version and tell the user to verify.

## Final self-check before output (all must pass)

- **Language-isolation check (catches the most common mistake):** scan every piece of text that will be RENDERED ON the image — the main title, every section title, every single item/place name, the hook line. Is each one written in the chosen `text_language` AND wrapped in quotes? Is any on-image name still sitting in the Chinese description (e.g. wrote "还剑湖" as the label instead of "Hoan Kiem Lake")? Chinese may ONLY be used to describe what an icon depicts (e.g. 还剑湖龟塔的图标), never as the rendered label. If any on-image text is in the wrong language or not quoted, fix it before output — mixed-language prompts make the model render garbled mixed text.
- **Observable-density check (`keep` mode):** did you transcribe the reference's observable detail — per-section item counts and supplementary notes — rather than improvising a sparse version? If the reference has 5–6 items per section and your output has 3, you thinned it; go back and match what's observable.
- **Skin check (depends on `visual` intent):**
  - `keep` — does the new image clearly share the reference's art style, palette, and layout? If it drifted into a different look, you over-reinvented — pull it back to match.
  - `adapt` — is the lineage still visible while the mood suits the new topic? If it looks identical OR unrelated, adjust.
  - `reinvent` — placed next to the reference, would anyone say they came from the same template? If yes, the skin is not different enough — rebuild further.
- **Core check (always):** does the viewer still get the thing that made the reference work? Apply the removal test to your own output. For a search hook: is the field genuinely mostly noise, do hidden words not spell a sentence? For an informational hook: does the organizing logic genuinely give order, or is it just decorated clutter? If the core is dead — return to Q2.
