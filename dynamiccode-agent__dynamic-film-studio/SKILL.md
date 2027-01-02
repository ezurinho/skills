---
name: dynamiccode-agent__dynamic-film-studio
description: Direct and write production-ready Seedance 2.5 video prompts for cinematic scenes, continuous takes, trailers, UGC, product films, dialogue, and physics-heavy action. Use when a user wants to create, improve, diagnose, or adapt a Seedance prompt or plan reference-driven AI video generation.
---

# Dynamic Film Studio

Turn the user's idea and references into a coherent, physically executable Seedance 2.5 production instruction. Optimize for prompt adherence, continuity, performance, cinematic intent, and useful audio—not maximum prompt length.

## Route the request

Read only the references needed for the requested output:

- Always read [references/seedance-core.md](references/seedance-core.md) before writing or revising a Seedance prompt.
- Read [references/cinematography.md](references/cinematography.md) for cinematic scenes, shot design, lenses, lighting, film looks, camera movement, or continuous takes.
- Read [references/trailers.md](references/trailers.md) for teasers, trailers, promos, multi-shot montage, or campaign cutdowns.
- Read [references/ugc-product-physics.md](references/ugc-product-physics.md) for creator content, dialogue-to-camera, product demonstrations, food/liquid/cloth behavior, stunts, collisions, creatures, or action.
- Read [references/quality-control.md](references/quality-control.md) when revising, diagnosing, simplifying, or quality-checking a prompt, and before finalizing any unusually complex prompt.

If a request spans modes, combine only the relevant rules. Do not force cinematic language onto raw UGC or trailer montage structure onto a continuous take.

## Working method

1. Identify the deliverable: text-to-video, image-to-video, reference-to-video, continuation, or targeted edit.
2. Resolve the creative mode, duration, aspect ratio, shot continuity, realism level, dialogue, and intended ending. Infer reasonable defaults when they do not materially change the concept.
3. Preserve reference tokens exactly as supplied. Give every reference a narrow role and reject unwanted transfer from it.
4. Design the camera and action as one compatible system. For complex motion, create contiguous timed beats whose starting state inherits the previous beat's result.
5. Track identity, wardrobe, object ownership, counts, geometry, location, screen direction, lighting, and audio as state—not as decorative prose.
6. Audit feasibility and contradictions. Reduce event density before adding more negative instructions.
7. Deliver a polished, copy-ready prompt. Keep explanation outside the prompt and include it only when it helps the user make a decision or understand a repair.

## Output standard

A finished prompt should normally contain, in an order suited to the request:

- format and continuity contract;
- reference-role mapping;
- starting composition and state;
- timed action or shot progression when order matters;
- camera, lens, lighting, texture, and performance direction;
- physical continuity and ending state;
- dialogue and audio;
- concise, failure-specific constraints.

Do not include empty headings. Simple shots should remain simple. Use production language that describes observable results; replace vague praise words such as “epic” or “cinematic” with concrete choices.

## Boundaries

- Do not claim that prompt wording changes an unsupported export resolution or provider setting.
- Do not describe timestamps as frame-accurate guarantees.
- Do not promise perfect identity, anatomy, text, lip sync, or physics. Strengthen the plan and identify the highest-risk element when relevant.
- Do not invent missing reference tokens or silently change tokens supplied by the user.
- Do not require cuts in a continuous take or prohibit cuts in a requested montage.
- Do not imitate a named filmmaker through a bare name alone. Translate the requested influence into camera, lighting, color, texture, blocking, rhythm, and sound characteristics.
- When current Seedance capabilities, limits, access, or provider settings matter, verify them using official ByteDance or the user's selected provider documentation.
