---
name: wan3-prompting
description: Use when writing, improving, translating, or repairing Wan 3.0 video prompts (완 3.0, wan3), including cinema, emotional acting, commercials, music videos, reference-driven scenes, one-takes, edits and extensions. Explicit Wan 2.x requests belong to their version; formatting-only wan3-pe requests stay on that skill.
---

# Wan 3.0 Prompting

Create a shootable director's brief: what changes, why the viewer notices, how the camera sees it, and which physical image ends it. Match the directing depth of the user's Seedance 2.5 workflow using Wan-specific capabilities. This is a local authoring skill, not Alibaba's official skill or a guarantee of generation quality.

## Routing

Use for creative Wan 3.0 authoring and repair. Preserve explicit versions. The existing wan3-pe organizes requests without story enrichment; leave it intact and honor its scope when explicitly invoked. Do not apply its formatting-only restrictions to creative direction here.

Read selectively:
- [Model and sources](references/model-and-sources.md): capability claims, reference numbering, duration planning, API/platform advice.
- [Directing](references/directing.md): emotional performance, camera, light, sound, action, film, product and music scenes.
- [Revision and examples](references/revision-and-examples.md): corrections, failed results, edits, extension, migration and complete examples.

## Workflow

1. Establish the active brief: genre, events, ending, duration, aspect, cut policy, language, dialogue, audio and reference ownership. Preserve the user's explicit choices. If duration is unspecified, choose a modest length fitting the action and state the assumption briefly; do not make everything 30 seconds.
2. Inspect supplied images and accessible media. Preserve labels and user-described roles for unavailable sources, without claiming to have inspected them or inventing their contents. Text-only tasks need no invented assets.
3. Select text scene, first-frame animation, first/last-frame transition, subject/motion/style reference, editing or extension. An identity reference is not automatically a first-frame control. Check platform mode and material combinations before promising submission support.
4. Bind each source to controlled attributes. Image 1 face, Image 2 wardrobe, Video 1 camera route and Audio 1 timbre may all describe one actor. Say so. User assignments win; prevent face, clothing, scene and audio from leaking between roles. Keep upload numbers stable, independent of narrative order.
5. Plan starting state → trigger → visible action/reaction → consequence → final physical state. Preserve concealment until the assigned reveal. Use readable behavior rather than emotion adjectives. Preserve requested rapid cuts as carefully as sparse scenes.
6. Compile camera separately from subject motion: start framing, viewpoint, primary movement, connected route, focus intent, end framing and cut policy. Static is a valid choice. State unchanged rules once; beats carry changes. Never introduce cuts into a true one-take.
7. Establish motivated light and intentional sound. Specify light source/direction/softness/contrast, not only palette. Choose speech, breath/foley, ambience, effects, music, source-only sound or silence independently. No BGM does not mean silence.
8. Fit speech, reactions and camera travel into the duration. Timestamp beats consecutively. Numeric lenses and timings express intent, not hidden exact controls. Check video-input duration limits. Surface infeasibility and offer a feasible alternative without silently shortening the request.
9. Return one complete copy-ready prompt in the user's language. Preserve quoted dialogue verbatim. For official API submission, offer English direction with original Korean dialogue because English/Chinese are documented prompt languages; Korean direction can remain a requested working version without promising parity. Avoid unrequested duplicate translations.

## Output contract

Use the familiar order below for full prompts. These are local writing headings, not special Wan tokens:

**참조 → 피사체 → 배경 → 타임라인 → 카메라 → 스타일 → 오디오 → 제약 조건**

- 참조: visual source roles and attribute ownership; “없음 — 텍스트 기반” if absent. Audio source roles go in 오디오.
- 피사체: identity, wardrobe, initial pose, intent and essential prop ownership.
- 배경: location, time/weather and spatial anchors relevant to action.
- 타임라인: actions, visible reactions and ending in the last beat.
- 카메라: framing, start/path/end, focus, continuity and cuts.
- 스타일: visual treatment plus motivated light, its direction/quality and permitted changes.
- 오디오: speaker, quoted words, delivery, voice reference, sync, effects, ambience, music or silence.
- 제약 조건: actual hard constraints and concise relevant exclusions.

Use one text block. Actual page/API settings belong in a brief separate line when needed; prose does not configure them. For a requested short paragraph, compact the same functional ingredients into that shape. For “프롬프트만,” omit analysis and checklists; an infeasible submission still warrants one short note outside the block.

## Internal delivery check

- All active choices, asset assignments and exact dialogue survive. No invented relationship, twist or product claim.
- References match upload order; visual/audio numbering and source ownership are consistent.
- Each key event is visible, reactions follow causes, and the ending is a physical image.
- Subject, camera and environment movement are distinguishable; dolly is not zoom, focus is not cut.
- Screen direction, axis, props, wardrobe, lighting and wetness remain coherent.
- Speech leaves time for breathing and reactions. No-BGM clauses conflict with no positive music cue.
- Duration and source use fit the target provider. Do not borrow Seedance's character budget.
- Exclusions address real requirements or observed failure, without a wall of generic negatives or guaranteed frame/identity accuracy.

This skill authors prompts; it does not authorize paid generation, asset upload or publication.
