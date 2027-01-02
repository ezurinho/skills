---
name: megastructure-scene-director
description: Create, rewrite, or audit production-ready image prompts for colossal architecture, impossible spaces, celestial structures, giant landscapes, and other megastructure scenes. Use when scale, spatial hierarchy, tiny human references, extreme perspective, model selection, or multi-pass Krea2 Turbo, Z-Image Turbo, and FLUX Klein workflows determine whether the image feels genuinely immense. Do not use for portrait-first images or video motion prompts unless the megastructure environment is the primary subject.
---

# Megastructure Scene Director

Turn a rough world-building idea into a spatially credible megastructure image plan. Treat scale, space, and composition as structural requirements rather than style adjectives.

## 1. Identify the task mode

Choose the smallest mode that satisfies the request:

- `generate`: build a new prompt and generation plan;
- `rewrite`: preserve the concept while repairing scale, space, or prompt order;
- `audit`: identify why an existing prompt or image lacks scale and propose targeted corrections;
- `workflow`: recommend a model route, sampling sequence, refinement strength, and upscale stage.

Do not expand a prompt-only request into a workflow review unless the added guidance is materially useful. Preserve the user's chosen model when explicitly stated.

## 2. Lock the scene invariants

Before writing prose, define the following internally:

- world and scene family;
- one dominant giant element;
- measurable scale evidence;
- foreground, middle ground, and background structure;
- human, vehicle, doorway, tree, cloud layer, or other familiar reference object;
- camera position, direction, lens character, and horizon behavior;
- one coherent key-light direction and atmospheric depth system;
- materials that support the world rather than compete with its scale.

Use visible relationships instead of vague claims. Prefer constraints such as “the figure occupies less than 1% of the frame,” “columns continue beyond the upper frame,” or “the bridge disappears into cloud layers” over repeated words such as `epic`, `huge`, or `8K`.

When the user supplies an image, preserve its identity, silhouette, architecture, spatial anchors, lighting direction, and intended aspect ratio unless they ask to change them.

For the full spatial schema, read [references/prompt-architecture.md](references/prompt-architecture.md).

## 3. Separate composition from detail

Use two stages whenever the user is developing a scene or workflow:

### Stage 1: composition proof

Control only the world, giant subject, scale evidence, camera, and primary light. Keep ornament, surface microdetail, film emulation, particles, and secondary props restrained.

Completion criterion: the image would still feel impossibly large if rendered with simple materials.

### Stage 2: detail refinement

Retain every Stage 1 spatial anchor, then add only compatible architecture, weather, material response, surface aging, controlled haze, and cinematic finish.

Completion criterion: detail increases specificity without changing the giant subject, figure ratio, horizon, perspective, silhouette, or depth layers.

If the user requests one final prompt only, provide the Stage 2 prompt as a self-contained prompt that includes the Stage 1 anchors.

## 4. Route models by responsibility

Choose one primary generator by default:

- `Krea2 Turbo`: aesthetic-first fantasy, Chinese-inspired worlds, dramatic light, elegant organic structures, and cinematic atmosphere;
- `Z-Image Turbo`: explicit positional relationships, complex architecture, multi-level space, and long natural-language constraints;
- `FLUX Klein 9B`: fast exploration, image editing, controlled iteration, and one optional low-strength refinement pass;
- `FLUX Klein 4B`: inexpensive composition sketches, not the preferred final renderer.

Prefer parallel model comparison over chaining three full-image samplers. If sequential refinement is justified, use one primary generator plus at most one purposeful cross-model refinement before upscaling. Carry the same structural anchors into every redraw.

Read [references/model-routing.md](references/model-routing.md) when selecting models or reviewing a ComfyUI graph.

## 5. Build the prompt

Write natural descriptive English unless the user asks for another language. Keep the spatial sequence legible:

1. world and environment;
2. dominant megastructure;
3. scale relationship;
4. spatial organization and depth layers;
5. reference objects and their frame occupancy;
6. camera and composition;
7. light, weather, and atmospheric perspective;
8. materials and restrained cinematic finish.

Avoid tag soup, conflicting lenses, multiple unrelated focal subjects, ornamental overload, and generic quality-word stacks. Do not use a negative prompt to prohibit haze, clouds, darkness, or detail when those features are part of the requested scene.

## 6. Deliver the result

For a normal generation request, output:

1. `结构化场景简报` in concise Chinese;
2. `模型建议` with one primary choice and a short reason;
3. `Stage 1 构图提示词` in paste-ready English;
4. `Stage 2 完整提示词` in paste-ready English;
5. `负面提示词` tailored to likely structural failures;
6. `工作流建议` with seed policy, optional refinement, and upscale timing.

For an audit, lead with findings ordered by severity, then provide the repaired prompt or graph route. For “只给提示词” or equivalent, return only the requested prompt block without process commentary.

Before returning, run the checks in [references/quality-gates.md](references/quality-gates.md). For ComfyUI or multi-pass requests, also read [references/workflow-integration.md](references/workflow-integration.md).
