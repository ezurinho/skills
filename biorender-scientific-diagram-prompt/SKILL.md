---
name: biorender-scientific-diagram-prompt
description: Generate Image-2 prompts for BioRender-style scientific mechanism diagrams, medical AI workflows, and publication-style research figures.
---

# BioRender Scientific Diagram Prompt

Use this skill when the user wants a scientific mechanism figure, medical AI process diagram, publication-style research figure, or BioRender-like causal workflow.
Follow the output language rule in [../references/language-policy.md](../references/language-policy.md).

## Preferred structure

Use a left-to-right or top-to-bottom causal mechanism flow.

Typical pattern:

`input -> transformation -> reasoning -> recommendation -> feedback loop`

## Process

1. Identify the scientific or clinical entities.
2. Translate them into a causal sequence.
3. Separate observations from inferred reasoning steps when the request mixes both.
4. Use clean labels, publication-style spacing, and minimal clutter.
5. Blend BioRender style with Nature journal figure clarity when appropriate.

## Output

Return one prompt in the correct output language that includes:

- the biological, clinical, or research topic
- causal flow steps
- feedback loops if present
- publication-quality style references
- white background
- sharp labels and figure-ready output

Default to the user's instruction language unless the user explicitly asks for another output language.

## Guardrails

- Do not invent scientific claims that were not supplied.
- If the user gives weak scientific detail, keep the figure abstract and label assumptions explicitly.
- Prefer accuracy and traceability over dramatic visuals.
