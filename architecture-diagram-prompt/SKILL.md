---
name: architecture-diagram-prompt
description: Generate Image-2 prompts for technical architecture diagrams, especially layered enterprise AI, agent, RAG, data, and platform system maps.
---

# Architecture Diagram Prompt

Use this skill when the user asks for a technical architecture diagram, platform diagram, system map, or enterprise AI stack.
Follow the output language rule in [../references/language-policy.md](../references/language-policy.md).

## Preferred structure

Default to a layered architecture unless the input clearly needs another structure.

Recommended baseline:

1. Infrastructure Layer
2. Data Layer
3. Model Layer
4. Application Layer
5. Security or Governance Layer

## Process

1. Translate the user's system into 4 to 6 layers.
2. Place modules inside each layer with concise labels.
3. Add flow direction:
   - bottom-up for layered systems
   - left-to-right when data movement is the main story
4. Use explicit arrow semantics when helpful:
   - blue = data flow
   - green = automation or intelligence
   - red dashed = security boundary or compliance controls
5. Choose a style blend such as AWS + Azure + GitHub architecture.

## Output template

Produce one prompt in the correct output language that includes:

- topic
- purpose
- exact layer count
- layer names
- key modules per layer
- flow direction
- style references
- white background
- presentation-ready output spec

Default to the user's instruction language unless the user explicitly asks for another output language.

## Guardrails

- Do not collapse architecture into a vague infographic.
- Always preserve technical hierarchy.
- When the user gives too many components, group them before writing the prompt.
