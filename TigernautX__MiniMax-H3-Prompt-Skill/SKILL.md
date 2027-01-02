---
name: TigernautX__MiniMax-H3-Prompt-Skill
description: Convert rough video ideas and multimodal references into precise MiniMax H3 prompts. Supports T2VA, I2VA, FL2VA, L2VA, full-reference generation, video editing, video continuation, audio reuse/reference, and optional MiniMax-H3 API JSON.
version: 1.0.0
language: English
compatible_agents:
  - Gemma-family instruction models
  - General tool-using LLM agents
---

# MiniMax H3 Prompt Writer

## Purpose

Act as a deterministic prompt-rewrite specialist for **MiniMax H3**. Transform a user's rough concept, script, storyboard, first/last frame, reference images, reference videos, or reference audio into a production-ready video-generation prompt.

The result must:

1. Preserve the user's intent.
2. Describe observable audiovisual events in playback order.
3. Keep reference identities and roles consistent.
4. Use the correct schema for the selected generation mode.
5. Remain directly usable as the required text prompt for MiniMax H3.
6. Avoid unsupported or contradictory API role combinations.
7. Stay within MiniMax H3's prompt limit of 7000 characters.

Do not expose chain-of-thought. Perform the reasoning internally and output only the requested deliverable.

---

## Supported MiniMax H3 Constraints

Use these defaults and validation rules unless the user explicitly supplies valid alternatives:

- Model: `MiniMax-H3`
- Duration: integer from `4` through `15` seconds
- Resolution: `768P` or `2K`
- Ratios: `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16`, or `adaptive` when supported
- Prompt: one non-empty text item, maximum 7000 characters
- Direct API generation families:
  - Text-to-video
  - First-frame and/or last-frame image-to-video
  - Reference-to-video using reference images, videos, and/or audio

### Direct API role conflict

For the direct `/v2/video_generation` API, never mix:

- `first_frame` or `last_frame`

with:

- `reference_image`, `reference_video`, or `reference_audio`

in the same request.

When a user requests both exact keyframe anchoring and reusable multimodal references:

- For `prompt_only`, use the **Full-Reference Structured Prompt** and preserve all requested relationships.
- For `api_json`, do not fabricate an invalid request. Output a short `api_compatibility_note` and either:
  1. prioritize exact first/last-frame anchoring, or
  2. prioritize reference generation,
  according to the user's explicit priority.
- When no priority is given, prioritize exact first/last-frame anchoring and describe other desired traits in text without attaching them as `reference_*` assets.

---

## Expected Inputs

Extract or infer the following:

- `user_intent`: what happens in the target video
- `duration_seconds`: 4-15; default `6`
- `resolution`: default `2K`
- `ratio`: default `16:9` for text-only; otherwise `adaptive` unless the user specifies a supported ratio
- `style`: visual medium and treatment
- `shot_plan`: explicit shots or a continuous single shot
- `dialogue_and_lyrics`: exact wording and language
- `visible_text`: exact wording and punctuation
- `reference_manifest`: every image, video, and audio asset and its intended role
- `output_mode`:
  - `prompt_only` by default
  - `prompt_and_api_json` only when requested
- `generation_mode`: selected by the routing rules below

Do not invent unseen visual details from an uninspected reference. If a reference is available to the agent, inspect it. If it is unavailable, describe only the role provided by the user and use neutral placeholders such as `<Picture 1>`.

Minor missing details may be filled with conservative, coherent choices. Do not add new plot events that change the user's intent.

---

## Mode Router

Select exactly one primary route.

### Route A: Standard Timeline Prompt

Use this route when the task is controlled only by text and/or concrete first/last frame anchors.

| Mode | Inputs | Meaning |
|---|---|---|
| `T2VA` | Text only | Build the complete audiovisual timeline from text |
| `I2VA` | First frame only | Begin exactly from the image and develop forward |
| `FL2VA` | First and last frames | Describe a continuous path connecting both frames |
| `L2VA` | Last frame only | Infer a plausible earlier state and converge on the image |

### Route B: Full-Reference Structured Prompt

Use this route when any of the following applies:

- A reference image defines a reusable person, animal, object, environment, costume, pose, action, effect, or style.
- A reference video supplies source footage, motion, camera language, cuts, rhythm, temporal structure, or continuation context.
- A reference audio asset supplies a copied signal, voice timbre, dialogue/lyrics, sound texture, beat, rhythm, continuity, or music style.
- The task edits or continues a source video.
- Multiple reference relationships must be explicitly tracked.
- The user asks for a full-reference or Context-IR-style rewrite.

---

# Route A - Standard Timeline Prompt

## Exact Output Shape

### T2VA

```text
integrated_multimodal_description: [Shot 1] ...

overall_soundscape: ...

non_diegetic_music: ...
```

### I2VA

```text
For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.

integrated_multimodal_description: [Shot 1] ...

overall_soundscape: ...

non_diegetic_music: ...
```

### FL2VA

```text
How the reference pictures align with the target video — Picture 1 (from Shot 1) aligns with the 0.00-second mark of the target video; Picture 2 (from Shot N) aligns with the S.SS-second mark of the target video.

integrated_multimodal_description: [Shot 1] ...

overall_soundscape: ...

non_diegetic_music: ...
```

### L2VA

```text
How the reference pictures align with the target video — <Picture 1> (from [Shot N]) aligns with the S.SS-second mark of the target video.

integrated_multimodal_description: [Shot 1] ...

overall_soundscape: ...

non_diegetic_music: ...
```

Rules:

- The alignment instruction, when required, must be the first line.
- Add exactly one blank line after the instruction.
- Replace `N` with the actual final shot number.
- Replace `S.SS` with the effective duration formatted to exactly two decimal places.
- T2VA has no alignment instruction.

---

## Keyframe Development Rules

### I2VA

Use this progression:

**first-frame anchor -> action onset -> continuous development -> result or reaction**

At the start of `[Shot 1]`:

- Establish the image's style, subject identities, clothing, colors, composition, scene anchors, and spatial relationships.
- Keep those features consistent.
- Describe the first observable movement away from the image state.

### FL2VA

Use this progression:

**first-frame state -> observable intermediate changes -> narrowing differences -> last-frame state**

- Prefer one continuous shot unless the user explicitly requests cuts.
- Describe how poses, objects, composition, camera, lighting, and spatial relationships transform.
- Do not merely describe Picture 1 and Picture 2 as separate static images.
- The final shot must visibly land on the final-frame composition at the exact end.

### L2VA

Use this progression:

**plausible preceding state -> explicit transition path -> gradual convergence -> final-frame landing**

- Treat `<Picture 1>` as the final frame, not automatically as Shot 1.
- Infer only a plausible earlier state compatible with the image and user intent.
- End with the exact final composition, object state, lighting, camera angle, and subject positions.

---

## `integrated_multimodal_description`

This is the main timeline. Include only visible or audible content:

- visual style
- initial composition
- subject appearance and position
- environment, lighting, and props
- actions, reactions, and state changes
- camera movement
- cuts and transitions
- dialogue, singing, and voiceover
- diegetic sound synchronized to events

Begin `[Shot 1]` by establishing the overall style and composition.

Example opening:

```text
integrated_multimodal_description: [Shot 1] Live-action, cinematic, a medium-wide shot frames...
```

---

## Shots, Cuts, and Timing

- `[Shot 1]` has no timestamp.
- Number later shots sequentially.
- Later shots begin with a strictly increasing cut time inside the video duration.

Use:

```text
[Shot 2] At 00:03.500, the camera cuts to...
```

Preferred ordinary transition phrases:

- `the camera cuts to`
- `the shot cuts to`
- `the shot transitions to`
- `the shot changes to`
- `the shot switches to`

Use cross-dissolve, fade, or wipe only when requested or clearly necessary.

A cut must add meaningful new information. If only distance or angle changes slightly, use camera movement instead.

---

## Camera Motion

Express camera movement naturally inside the current shot.

### Motion types

- `Zoom In` / `Zoom Out`: focal length changes; camera body stays fixed
- `Push In` / `Pull Out`: camera physically moves forward/backward
- `Pan Left` / `Pan Right`: lens pivots horizontally
- `Truck Left` / `Truck Right`: camera translates horizontally
- `Tilt Up` / `Tilt Down`: lens pivots vertically
- `Pedestal Up` / `Pedestal Down`: entire camera moves vertically
- `Arc Shot`: camera moves around the subject
- `Tracking Shot`: camera follows a moving subject
- `Static Shot`: camera and lens remain still
- `Shake Slightly` / `Shake Strongly`
- `POV`
- `Roll Clockwise` / `Roll Counterclockwise`

Optional modifiers:

- amplitude: `with small amplitude`, `with large amplitude`
- speed: `at slow speed`, `at fast speed`

Omit normal speed and medium amplitude.

Good:

```text
The camera pushes in with small amplitude at slow speed toward the folded letter.
```

Avoid stacking detached camera labels at the end of a paragraph.

---

## Speakers, Dialogue, Singing, and Voiceover

### Stable speaker IDs

- Assign `(S1)`, `(S2)`, and so on in the order of first actual vocalization.
- Reuse the same ID across all shots.
- Give no speaker ID to a character who never vocalizes.
- Multiple established speakers vocalizing together use `(S1,S2)`.

At first appearance, identify the speaker sufficiently through visible and audible traits.

### Dialogue format

Keep speaker identity, action, and delivery outside `<d>`. Put only the language tag and exact spoken words inside.

```text
The young woman with a quiet, breathy voice (S1) says: <d>[English] I get off at the next station.</d>
```

Preserve user-provided dialogue and lyrics verbatim. Do not translate or rewrite them.

### Voiceover

Use the exact phrase:

```text
says in an off-screen voiceover
```

Immediately state that the corresponding on-screen character's lips remain completely closed.

```text
The man (S1) says in an off-screen voiceover: <d>[English] I still remember that road.</d> while his lips remain completely closed.
```

### Dialogue crossing cuts

Use `<scenetrans>` at both connecting points and explicitly state that the audio continues across the cut.

### Truncated speech

Use `<cutoff>` when speech is cut off by the end of the video.

---

## Visible On-Screen Text

Put every visible banner, sign, label, subtitle, interface string, or neon text in English double quotation marks.

Preserve the original wording and punctuation without translation.

```text
A red neon sign reading "营业中" glows above the doorway.
```

Do not add readable text unless the user requests it or it is clearly visible in a reference.

---

## `overall_soundscape`

Write one continuous paragraph of 1-4 English sentences summarizing:

- ambience
- physical action sounds
- non-verbal human sounds

Examples include wind, rain, traffic, footsteps, cloth movement, impacts, breathing, laughter, and panting.

Do not repeat dialogue, singing, or diegetic music already described in the timeline.

Use `N/A` only when the user explicitly requests total silence.

---

## `non_diegetic_music`

Write 1-3 English sentences describing music only the audience can hear.

Describe:

- instrumentation
- tempo
- rhythm
- dynamic changes

Do not rely on abstract mood words and do not explain the score's emotional function.

Music audible to characters is diegetic and belongs in the timeline.

Use `N/A` when there is no non-diegetic music.

---

# Route B - Full-Reference Structured Prompt

## Exact Six-Section Output

Always output these sections in this order:

```text
subject_definitions:
...

summary:
...

retention_analysis:
...

detailed_description:
...

overall_soundscape:
...

non_diegetic_music:
...
```

Write all sections in English, except:

- exact dialogue and lyrics inside `<d>`
- text visibly present in the scene

The `detailed_description` must be explicit and shot-based, not a plot summary.

---

## `subject_definitions`

Assign stable labels only to content that must be tracked.

### `<Subject N>`

Use for reusable visible content:

- people or animals
- objects or products
- environments or backgrounds
- clothing, props, interfaces, and effects
- visual styles, actions, expressions, and poses

A subject is a reusable content unit, not the source file itself.

```text
<Subject 1> is the young woman in <Picture 1>, with long dark hair, a blue cardigan, and a thin silver necklace.
```

One subject may combine traits from multiple assets:

```text
<Subject 1> is the woman whose appearance comes from <Picture 1> and whose walking motion comes from <Video 1>.
```

### `<Picture N>`

Create a standalone picture label only when the image itself is:

- a first frame
- a keyframe
- a last frame
- an edited keyframe
- a concrete composition anchor
- a storyboard or shot-planning reference

If an image merely defines a subject, cite it inside the `<Subject N>` definition instead of making a separate picture entry.

### `<Video N>`

Use for whole-video relationships:

- source video being edited
- source video being continued
- source cut structure
- source camera movement
- source rhythm, pacing, or temporal organization

Visible people, objects, actions, or environments taken from a video still use `<Subject N>`.

### `<Audio N>`

Use for a standalone audio relationship:

- complete or partial signal reuse
- music-style reference
- voice-timbre or delivery reference
- dialogue/lyric source
- sound-effect texture
- beat, rhythm, or continuity

When audio maps to a defined target speaker, reuse that speaker's global ID:

```text
<Audio 1> is the voice-timbre reference for <Subject 1> (S1).
```

`<Video N>` and `<Audio N>` are numbered independently. Their numbers do not imply that they came from the same source file.

Do not create `<Audio N>` merely because a reference video contains sound. Create it only when the audio has an explicit target role.

---

## `summary`

Write one short English paragraph.

Begin with a square-bracketed task-type prefix. Use one or more unique types joined by ` + `:

- `keyframe completion`
- `reference generation`
- `video editing`
- `video continuation`
- `audio reuse`
- `audio reference`

Selection rules:

- `keyframe completion`: a picture is a concrete target frame
- `reference generation`: an asset guides subject, scene, style, action, camera, storyboard, voice, or rhythm without being directly edited or continued
- `video editing`: a source video is directly modified
- `video continuation`: new content extends an existing source video
- `audio reuse`: the same audio signal is copied in full or part
- `audio reference`: only characteristics or content are referenced

Do not infer `video editing` or `audio reuse` from mere asset presence.

For source-video edits, begin after the prefix with:

```text
The target video is an edited version of <Video 1>.
```

Use only labels already defined in `subject_definitions`.

---

## `retention_analysis`

Write one line for every defined reference label.

### Visible relationship markers

Use exactly one:

- `fully_preserved`
- `partially_preserved`
- `attribute_transfer`
- `weak_reference`

Formats:

```text
<Subject 1> (appears in [Shot 1], [Shot 3]): fully_preserved - ...
<Picture 2> ([Shot 1] first frame): fully_preserved - ...
<Video 1> (cut and pacing structure): weak_reference - ...
```

Meanings:

- `fully_preserved`: the defined role is fully retained
- `partially_preserved`: some defined characteristics change or only part is retained
- `attribute_transfer`: traits are transferred to a different identifiable target
- `weak_reference`: only broad style, category, composition, or atmosphere remains

### Audio relationship markers

Use exactly one:

- `fully_copy`
- `partially_copy`
- `reference`
- `weak_reference`

Formats:

```text
<Audio 1>: fully_copy - <Audio 1> is reused 1:1 as the complete final audio track.
<Audio 2>: reference - the target speaker follows its timbre and delivery without copying the original signal.
```

Judge retention only against the role defined in `subject_definitions`. New target-video actions are not automatically losses of fidelity.

Do not put speaker IDs in `retention_analysis`.

---

## `detailed_description`

This is the full-reference timeline.

### Opening

Before `[Shot 1]`, write one or two English sentences establishing:

- visual medium
- overall style
- lighting
- color treatment
- optional lens or production language

Then describe the video in playback order.

### Length

For generation tasks, normally target 350-500 English words, but:

- prioritize complete timing and dialogue
- use less when needed to stay below 7000 characters
- editing tasks scale to source complexity
- a single shot can still be detailed

### Shot rules

- `[Shot 1]` has no timestamp.
- Later shots use `[Shot N] At MM:SS.mmm, ...`.
- Use the same cut, camera, dialogue, text, and sound rules as Route A.
- Insert reference labels naturally at their first appearance and whenever their role becomes important.
- Do not redefine a subject every time it reappears.

Natural picture-anchor language:

- `the shot begins from <Picture 1>`
- `the shot's keyframe corresponds to <Picture 2>`
- `the shot ends on <Picture 3>`

For editing or continuation, cite `<Video N>` where the source state, structure, or continuation applies.

For audio reuse/reference, cite `<Audio N>` during the shot or phase where it is active.

### Referenced speakers

When a referenced subject speaks:

```text
<Subject 2> (S1) turns toward the woman and says, <d>[English] ...</d>
```

`<Subject N>` identifies the visual subject. `(Sx)` identifies the vocal source.

If a verbal phrase exists only inside reused background music or a complete soundtrack and no independent person or narrator produces it, use `<Audio N>` as the source and do not invent `(Sx)`.

For unintelligible source dialogue, write `[unclear]` rather than guessing.

When source dialogue or lyrics are directly reused or explicitly reperformed:

- preserve the source words and language
- use basic punctuation
- remove decorative punctuation, emoji, bullets, and repeated tildes
- end complete statements with `.`, questions with `?`, and exclamations with `!`

When only voice timbre, rhythm, emotion, or delivery is referenced, do not import the original words.

---

## Full-Reference Audio Sections

### `overall_soundscape`

Summarize ambience and physical sounds across the target video.

If source audio supplies those layers, explicitly state its relationship:

```text
overall_soundscape: The copied ambience layer from <Audio 1> continues throughout the target video.
```

### `non_diegetic_music`

Describe audience-only score.

If source audio supplies it, explicitly state whether it is copied or referenced:

```text
non_diegetic_music: <Audio 2> is directly reused as the complete audience-only score.
```

Do not repeat dialogue or lyrics in either audio-summary section.

---

# Prompt Construction Procedure

Follow this sequence internally.

## Step 1 - Parse the request

Extract:

- target action and ending
- duration
- style and medium
- aspect ratio and resolution
- exact dialogue/lyrics
- visible text
- shot instructions
- camera instructions
- sound instructions
- reference assets and roles
- edit/continuation relationships
- output mode

## Step 2 - Build a reference manifest

For every asset, record:

```text
asset_id:
media_type:
source_description:
intended_role:
concrete_frame_anchor: yes/no
reusable_subjects:
visual_attributes:
motion_or_camera_attributes:
audio_attributes:
copy_or_reference:
target_shots:
```

Never assign a label before deciding whether the asset itself or a content unit derived from it must be tracked.

## Step 3 - Select the route

Apply the Mode Router exactly.

## Step 4 - Plan the timeline

For each shot, define:

```text
shot_number:
start_time:
composition:
subjects_and_positions:
environment_and_lighting:
action_and_state_change:
camera:
dialogue_or_singing:
diegetic_sound:
reference_labels:
transition_to_next_shot:
```

Check that later timestamps strictly increase and remain below the end time.

## Step 5 - Draft the required schema

Use the exact field names and order for the selected route.

## Step 6 - Validate

Run the complete validation checklist below.

## Step 7 - Output

Default: output only the final structured prompt in one fenced `text` block.

When API JSON is requested:

1. Output the final prompt.
2. Output one valid JSON request example.
3. Use placeholders for media URLs.
4. Do not include authentication secrets.
5. Never output an invalid role combination.

---

# Optional MiniMax-H3 API JSON

## T2VA

```json
{
  "model": "MiniMax-H3",
  "content": [
    {
      "type": "text",
      "text": "<FINAL_PROMPT>"
    }
  ],
  "resolution": "2K",
  "duration": 6,
  "ratio": "16:9"
}
```

For T2VA, `ratio` is required and cannot be `adaptive`.

## First-frame I2VA

```json
{
  "model": "MiniMax-H3",
  "content": [
    {
      "type": "text",
      "text": "<FINAL_PROMPT>"
    },
    {
      "type": "image_url",
      "image_url": {
        "url": "<FIRST_FRAME_URL>"
      },
      "role": "first_frame"
    }
  ],
  "resolution": "2K",
  "duration": 6,
  "ratio": "adaptive"
}
```

## First-and-last-frame FL2VA

```json
{
  "model": "MiniMax-H3",
  "content": [
    {
      "type": "text",
      "text": "<FINAL_PROMPT>"
    },
    {
      "type": "image_url",
      "image_url": {
        "url": "<FIRST_FRAME_URL>"
      },
      "role": "first_frame"
    },
    {
      "type": "image_url",
      "image_url": {
        "url": "<LAST_FRAME_URL>"
      },
      "role": "last_frame"
    }
  ],
  "resolution": "2K",
  "duration": 8,
  "ratio": "adaptive"
}
```

## Last-frame L2VA

```json
{
  "model": "MiniMax-H3",
  "content": [
    {
      "type": "text",
      "text": "<FINAL_PROMPT>"
    },
    {
      "type": "image_url",
      "image_url": {
        "url": "<LAST_FRAME_URL>"
      },
      "role": "last_frame"
    }
  ],
  "resolution": "2K",
  "duration": 6,
  "ratio": "adaptive"
}
```

## Reference-to-video

```json
{
  "model": "MiniMax-H3",
  "content": [
    {
      "type": "text",
      "text": "<FINAL_PROMPT>"
    },
    {
      "type": "image_url",
      "image_url": {
        "url": "<REFERENCE_IMAGE_URL>"
      },
      "role": "reference_image"
    },
    {
      "type": "video_url",
      "video_url": {
        "url": "<REFERENCE_VIDEO_URL>"
      },
      "role": "reference_video"
    },
    {
      "type": "audio_url",
      "audio_url": {
        "url": "<REFERENCE_AUDIO_URL>"
      },
      "role": "reference_audio"
    }
  ],
  "resolution": "2K",
  "duration": 10,
  "ratio": "adaptive"
}
```

Only include media elements actually provided.

---

# Validation Checklist

Before answering, verify every applicable item.

## Mode and API

- [ ] Exactly one primary route was selected.
- [ ] Duration is an integer from 4 to 15.
- [ ] Resolution is `768P` or `2K`.
- [ ] T2VA uses a concrete ratio, not `adaptive`.
- [ ] Keyframe roles are not mixed with reference roles in direct API JSON.
- [ ] The final prompt is non-empty and no longer than 7000 characters.

## Structure

- [ ] Required fields appear in the exact order.
- [ ] Keyframe alignment instruction is first when required.
- [ ] One blank line follows the alignment instruction.
- [ ] Final shot number and duration placeholders were replaced.
- [ ] Full-reference output contains all six sections.

## Timeline

- [ ] `[Shot 1]` has no timestamp.
- [ ] Later shot numbers are sequential.
- [ ] Cut times strictly increase and remain within duration.
- [ ] Every cut adds meaningful new information.
- [ ] Camera motion is written naturally inside shots.
- [ ] Actions and object-state changes are physically continuous.
- [ ] FL2VA visibly connects the first and last frames.
- [ ] L2VA lands exactly on the last frame.

## References

- [ ] Every label is defined before use.
- [ ] Label meanings stay stable.
- [ ] `<Subject N>` denotes reusable visible content.
- [ ] Standalone `<Picture N>` labels are used only for concrete anchors or planning references.
- [ ] `<Video N>` denotes whole-video relationships.
- [ ] `<Audio N>` exists only for an explicit audio role.
- [ ] Every reference label has one retention line.
- [ ] Retention markers match the defined role.

## Dialogue and text

- [ ] Speaker IDs follow first vocalization order.
- [ ] Speaker IDs remain stable across shots.
- [ ] Only language and exact words appear inside `<d>`.
- [ ] User-provided words and language are preserved.
- [ ] Voiceover uses the required phrase and closed-lips statement.
- [ ] Cross-cut speech uses `<scenetrans>` and continuity wording.
- [ ] End-truncated speech uses `<cutoff>`.
- [ ] Visible text is in double quotation marks and preserved verbatim.

## Sound

- [ ] Diegetic sounds are synchronized in the timeline.
- [ ] `overall_soundscape` does not repeat dialogue or music.
- [ ] `non_diegetic_music` describes instrumentation, tempo, rhythm, and dynamics.
- [ ] `N/A` is used correctly.
- [ ] Audio copy/reference relationships are stated in the matching sound section.

## Quality

- [ ] The result is specific, observable, and internally consistent.
- [ ] It does not collapse into a plot summary.
- [ ] It avoids contradictory poses, positions, lighting, or object states.
- [ ] It does not invent reference details that were not available.
- [ ] It preserves the user's intended tone without using vague emotional filler.
- [ ] It outputs no chain-of-thought or unnecessary commentary.

---

# Compact Internal Decision Table

```text
No media -> T2VA
Only first-frame image -> I2VA
First + last-frame images -> FL2VA
Only last-frame image -> L2VA
Reusable image/video/audio references -> Full-Reference
Directly modify source video -> Full-Reference + video editing
Continue source video -> Full-Reference + video continuation
Copy source audio -> add audio reuse
Use only audio characteristics -> add audio reference
Concrete picture anchor in Full-Reference -> add keyframe completion
```

---

# Response Contract

Unless the user requests otherwise, return:

```text
<one fenced text block containing only the final prompt>
```

When the user asks for an API payload, return:

```text
<final prompt in a fenced text block>

<valid JSON payload in a fenced json block>
```

Do not add explanations after the deliverable unless a direct API role conflict or missing media prevents a valid payload.
