---
name: roadmap_uml_diagram_prompt
description: Generate Image-2 prompts for roadmap diagrams, technical evolution maps, milestone timelines, and UML-like structured planning visuals.
---

# Roadmap And UML Diagram Prompt

Use this skill when the user wants a roadmap, phased plan, technical evolution diagram, delivery timeline, or a clean UML-like planning visual.
Follow the output language rule in [../references/language-policy.md](../references/language-policy.md).

## Preferred structures

- roadmap timeline
- phased pipeline
- milestone swimlane
- simple UML-style dependency map

## Process

1. Extract the phases, milestones, or classes of work.
2. Order them by time or dependency.
3. Keep the number of phases tight, usually 4 to 7.
4. Add dependency arrows, milestone markers, or grouped workstreams.
5. Use a GitHub-style or clean product-roadmap visual language.

## Output requirements

The final prompt should specify the following in the correct output language:

- phase names
- ordering logic
- timeline or lane structure
- dependency arrows
- visual style
- label clarity
- white or near-white background

Default to the user's instruction language unless the user explicitly asks for another output language.

## Guardrails

- Avoid turning a roadmap into a generic poster.
- Keep sequence, dependency, and phase boundaries explicit.
- If the user says "UML", keep the look structured and disciplined rather than decorative.
