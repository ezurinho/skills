---
name: h3-video-prompt
description: Write final prompts and full-reference rewrites for the H3 video model. Use when a task needs T2VA (text-only), I2VA (text + first-frame image), FL2VA (text + first/last-frame images), or L2VA (text + last-frame image) prompts with integrated_multimodal_description, overall_soundscape, and non_diegetic_music; or full-reference rewrites with subject_definitions, summary, retention_analysis, and detailed_description driven by reference images, videos, or audio assets.
---

# H3 Video Prompt Writing

## Overview

Produce spec-compliant English prompts for the H3 video model. Two output formats exist: the four task modes (T2VA / I2VA / FL2VA / L2VA) and full-reference rewrites. Always preserve the original language of dialogue, lyrics, and on-screen text; write everything else in English.

## Workflow

### Step 1: Identify the task mode

- **T2VA** — text only, no reference image. Build the complete audiovisual timeline from text.
- **I2VA** — text + first-frame image. The image is the actual 0.00-second frame of `[Shot 1]`.
- **FL2VA** — text + first-frame and last-frame images. The images anchor the opening and ending.
- **L2VA** — text + last-frame image. The image is the final frame of the final shot.
- **Full-reference rewrite** — reference images/videos/audio are tracked as subjects, frame anchors, editing sources, or audio sources. Output the six sections defined below instead of the four-task structure.

### Step 2: Compose the final prompt structure

**Part 1 — alignment instruction** (T2VA skips this and begins with the core fields):

- I2VA:
  `For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.`
- FL2VA:
  `How the reference pictures align with the target video — Picture 1 (from Shot 1) aligns with the 0.00-second mark of the target video; Picture 2 (from Shot N) aligns with the S.SS-second mark of the target video.`
- L2VA:
  `How the reference pictures align with the target video — <Picture 1> (from [Shot N]) aligns with the S.SS-second mark of the target video.`

`N` is the index of the actual final shot; `S.SS` is the effective video duration formatted to exactly two decimal places. The instruction is the first line, followed by one blank line.

**Part 2 — the three core fields** (one blank line after the instruction):

```text
integrated_multimodal_description: ...
overall_soundscape: ...
non_diegetic_music: ...
```

### Step 3: Write the multimodal description

Develop `integrated_multimodal_description` along the timeline. State overall style and initial composition at the start of `[Shot 1]` (e.g., `Live-action, cinematic, ...`; derive style from the reference image for keyframe tasks). Every detail must correspond to something visible or audible: visual style, composition, subject appearance and position, scene and props, actions and reactions, shot changes, dialogue, and synchronized diegetic sound.

Keyframe development paths:

- **I2VA**: first-frame anchor → action onset → continuous development → result or reaction. First establish the image's style, subjects, composition, and scene anchors; keep identity, clothing, colors, objects, and spatial relations consistent.
- **FL2VA**: first-frame state → observable intermediate changes → progressively narrowing differences → last-frame state. Prefer a single shot so the model interpolates continuously; the last frame must be reached by the final `[Shot N]`.
- **L2VA**: plausible preceding state → explicit action and transition path → gradual convergence in the final shot → last-frame landing. Infer a plausible earlier state from user intent and the final frame.

### Step 4: Apply the shared writing rules

- **Shots and cuts**: `[Shot 1]` carries no timestamp. Later shots begin `[Shot N] At MM:SS.mmm, ...` with strictly increasing cut times inside the video duration. Use natural cut phrases (`the camera cuts to`, `the shot transitions to`, etc.); cross-dissolve/fade/wipe only when requested. A cut introduces new information; otherwise prefer camera motion.
- **Camera motion**: express motion type + amplitude + speed as natural English in the shot, e.g., `The camera pushes in with small amplitude at slow speed toward the letter.` Omit amplitude and speed when they are medium/normal.
- **Speakers and dialogue**: assign stable IDs `(S1)`, `(S2)`; use compound IDs like `(S1,S2)` for simultaneous speech. Put identity, action, and delivery outside `<d>`; inside `<d>`, write only the language tag and the exact user-provided words, preserving punctuation verbatim. For voiceover use the exact phrase `says in an off-screen voiceover` and state that the character's lips remain closed. Use `<scenetrans>` at both sides of a cut with a continuity phrase when a line continues across a cut, and `<cutoff>` when speech is truncated by the video's end.
- **On-screen text**: wrap visible banners, signs, labels, subtitles, and neon text in English double quotation marks, verbatim, without translation.
- **`overall_soundscape`**: 1–3 English sentences in one paragraph covering ambient, physical action, and non-verbal human sounds across the whole video. Do not repeat dialogue, singing, or diegetic music from the description. Use `N/A` only when the user requests complete silence.
- **`non_diegetic_music`**: 1–3 English sentences describing audience-only background music with instrumentation, speed, rhythm, and dynamics. Avoid abstract mood words and emotional function. Diegetic music belongs in the multimodal description. Use `N/A` when absent.

### Step 5: Full-reference rewrite mode

Output exactly six sections in this order:

```text
subject_definitions:
summary:
retention_analysis:
detailed_description:
overall_soundscape:
non_diegetic_music:
```

- **Labels**: `<Subject N>` (reusable visible content), `<Picture N>` (concrete frame or shot-planning anchor), `<Video N>` (source video being edited/continued or structural reference), `<Audio N>` (copied or referenced audio). Once assigned, a label keeps its meaning across all sections; do not introduce new labels in `summary`. `<Video N>` and `<Audio N>` are numbered independently.
- **`subject_definitions`**: one line per tracked referenced item, stating what the label denotes, its role, and main features to follow. Cite source assets inline when provenance matters; do not add a standalone picture entry if the image only defines a subject.
- **`summary`**: one short paragraph beginning with a square-bracketed task-type prefix chosen from `keyframe completion`, `reference generation`, `video editing`, `video continuation`, `audio reuse`, and `audio reference`; combine applicable types with ` + ` without repeating, e.g., `[video continuation + keyframe completion]`. For video editing, continue after the prefix with `The target video is an edited version of <Video 1>.`
- **`retention_analysis`**: one line per label with fixed relationship markers. Visible content: `fully_preserved`, `partially_preserved`, `attribute_transfer`, `weak_reference`. Audio: `fully_copy`, `partially_copy`, `reference`, `weak_reference`. Choose each marker only within the role defined for that label; do not write `(Sx)` here.
- **`detailed_description`**: 350–500 English words for generation tasks (dialogue-dense content prioritizes the complete spoken timeline). Establish the style in one or two sentences before `[Shot 1]`, then follow the base shot/camera/speaker rules. Insert labels at first appearance and wherever their roles apply. Cite `<Audio N>` in the shot or phase where the audio relationship is active. Keep the same speaker IDs as the target video's global vocal-event order; verbal cues inside a directly reused soundtrack belong to `<Audio N>`, not to an invented `(Sx)`. When dialogue or lyrics are directly reused or reperformed, keep the exact source words and original language inside `<d>`, write `[unclear]` for unintelligible spans, and standardize punctuation to `.`, `?`, or `!` endings; when only timbre, rhythm, or delivery is referenced, do not carry over the original dialogue. A single shot does not automatically justify a shorter description.
- **Audio sections**: state audio copy/reference relationships only in the section matching the audible layer — ambience/SFX in `overall_soundscape`, audience-only score in `non_diegetic_music`. Do not repeat dialogue or lyrics outside `<d>`.

## References

- [base-guide.md](references/base-guide.md) — complete rules and cases for T2VA / I2VA / FL2VA / L2VA: camera vocabulary, dialogue across cuts, on-screen text, soundscape, and four full examples. Read this for any four-task-mode prompt.
- [full-reference-guide.md](references/full-reference-guide.md) — complete full-reference rewrite specification: label definitions, task-type selection, relationship markers, detailed_description requirements, speaker/audio rules, and a complete six-section example. Read this for any full-reference rewrite.
