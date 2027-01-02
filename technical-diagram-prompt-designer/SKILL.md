---
name: technical_diagram_prompt_designer
description: Build a professional Image-2 technical diagram prompt from a topic, goal, and rough description. Use when the user wants a general-purpose prompt for architecture, infographic, mechanism, or academic diagrams.
---

# Technical Diagram Prompt Designer

Use this skill when the user wants a strong diagram prompt but has not yet chosen a narrow diagram subtype.

Prefer the master template in [../references/master-template.md](../references/master-template.md). Use the keyword bank in [../references/keywords.md](../references/keywords.md) to tighten structure and style.
Follow the output language rule in [../references/language-policy.md](../references/language-policy.md).

## Workflow

1. Identify the core topic, the communication goal, and the target audience.
2. Choose a layout that matches the information shape:
   - layered for architecture
   - pipeline for workflows
   - radial for ecosystems or hubs
   - concentric for tiers or influence zones
   - timeline for roadmap content
3. Turn the topic into 4 to 8 clearly labeled modules.
4. Define connection semantics, not just "use arrows".
5. Choose a visual style blend that matches the request.
6. Produce one clean prompt ready for image generation in the correct output language.

## Defaults

If the user does not specify otherwise:

- use a pure white background
- use `16:9`
- keep labels precise and presentation-ready
- prefer a clean academic infographic style

## Output

Return:

1. `Prompt:` one polished prompt block in the correct output language
2. `Assumptions:` short bullet list only when you had to infer missing details
3. `Optional variants:` up to 3 short variants only when the user asked for options

## Quality bar

- Do not output only a topic sentence.
- Always include purpose, layout, modules, connections, style, and output spec.
- Prefer concrete module names over vague placeholders.
- If the input is already a draft prompt, improve structure rather than rewriting the topic.
