---
name: traidium__realistic-seedance-2.5-prompting
description: Write prompts for AI video generation (Veo, Sora, Kling, Runway and similar) that produce photorealistic, documentary-style cinematic scenes with professional-grade acting, consistent characters, physically coherent spaces and restrained emotion. Use when the user asks to write, improve, review or structure a video-generation prompt for a realistic live-action scene, a cinematic shot sequence, a film scene with dialogue, or a video-to-video transformation using a motion/choreography reference. Triggers on requests like "write a video prompt", "make this AI video look real/cinematic", "prompt for a film scene", or when scenes must share one consistent film look across multiple prompts.
---

# Cinematic Video Prompting

Write AI-video prompts as a **director's shooting document**, not a description. Core principle: realism comes from what the prompt **forbids**, not what it requests. Every default AI behavior (beauty lighting, gimbal-smooth camera, theatrical acting, teleporting props) must be named and banned.

## Workflow

1. **Copy the DNA blocks verbatim** — camera module + LOOK block from [references/dna-blocks.md](references/dna-blocks.md). Never paraphrase them; identical wording across all scenes of a film is what keeps the look consistent. The camera module is the FILM'S SIGNATURE, not a per-scene choice: pick one module for the whole film (even tender scenes in a violent-handheld film use the violent module) and temper it in-text where needed (`Do not invent walking jolts during these crouched close-ups`, `Keep enough framing margin for the eyes to remain readable`).
2. **Assign every reference an exclusive role** — `Image N defines ONLY X`. Always add: reference-sheet layouts/masks never appear.
3. **Lock the space** — one connected location, anchored backgrounds, eyeline axis, left/right geography, what the camera can never pass through.
4. **Direct the acting** — staged emotional arc + restraint + inner motive + breath + body-before-line. See the performance formula in [references/rules-library.md](references/rules-library.md).
5. **Build the shot structure** — montage (shot cards + HARD CUT) or oner (continuous take). Lens by degrees (8° telephoto → 84° wide).
7. **Cut discipline (every cut, inside one prompt or between two prompts)** — a cut is a real change of angle AND size: a new camera place and a new direction, never a push-in. The first frame of a continuing take is a new angle, never the last frame of the previous clip. Exception: the sacrificial bridge shot (shot 0 repeats the previous clip's last framing for ~1s and is cut out in the edit), after which the next shot must be a real angle change.
6. **Duration strategy** — current tools (Seedance 2.5 / Cinema Studio) support takes up to ~30 seconds. Prefer fewer, longer takes: montage 3-6 shots inside one 15-30s generation when shots are simple and cuts land on action or phrase borders. Reserve one-shot-per-take for lip-sync, exact timing and heavy physics. ~8s is a floor for simple shots, never a ceiling.
6. **Set motivated light + disciplined sound** — one dominant anchored practical source; only scripted lines; no music/stingers.
7. **Write the scene-specific negative list** — ban every shortcut the model could take in THIS scene.
8. **Run the final checklist** in [references/template.md](references/template.md).

Use [references/template.md](references/template.md) as the fill-in skeleton for every new scene.

## The rules that matter most (never skip)

- **No beauty light**: `No automatic face brightening or unmotivated beauty lighting.` — the single highest-impact anti-AI line.
- **Operator is a body**: camera shake comes from hands, breathing, weight shifts; it overshoots and re-catches the subject; focus slips and recovers. Never smooth, never stabilized.
- **Shots start mid-action and end mid-movement**: no establishing shots, `End with the camera still moving.`
- **Acting is restrained**: small staged reactions, no screams, no sudden revelations, emotion through breath and micro-gesture.
- **Physics is explicit**: weight, contact, compression; props have a state machine (before/after); nothing appears unhandled; no instant transformations.
- **Continuity is locked**: wardrobe = identity (especially with doubles/twins), hand positions persist across cuts, distress/makeup states never reset.
- **Sound is sourced**: only scripted dialogue, room tone, physical sounds. NO MUSIC unless diegetic from a visible source. No stingers on reveals.

Full rule library with copy-ready phrasing: [references/rules-library.md](references/rules-library.md)

## When scenes need complex choreography

For fights, dances or multi-contact action, do not describe motion in prose alone. Require a **motion reference video** (e.g. a 3D mannequin previs) and make it the authoritative source: map color-coded figures to characters (`BLUE mannequin → woman from Image 1`), preserve timing frame-for-frame, and extract time windows from the video into the prompt. Pattern and phrasing: [references/rules-library.md](references/rules-library.md) §8.
