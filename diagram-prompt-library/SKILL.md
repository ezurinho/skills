---
name: diagram-prompt-library
description: Offer or adapt ready-made prompt directions from a curated library of high-value technical, scientific, business, and roadmap diagram scenarios.
---

# Diagram Prompt Library

Use this skill when the user wants inspiration, a starting point, a menu of options, or a fast prompt adapted from a known scenario.

Use [../references/prompt-library.md](../references/prompt-library.md) as the scenario source.
Follow the output language rule in [../references/language-policy.md](../references/language-policy.md).

## Process

1. Match the user's request to the closest library scenario.
2. If several scenarios fit, present the best 3 and recommend 1.
3. Adapt the chosen scenario into a finished prompt in the correct output language.
4. Keep the adapted prompt faithful to the user's domain.

## Categories

- AI agent systems
- LLM systems
- roadmaps
- business models
- medical AI
- supply chain
- research figures
- enterprise solutions
- investor storytelling

## Output

When the user asks for ideas:

1. show a short list of fitting scenarios
2. include one recommended direction

When the user asks for execution:

1. provide one polished prompt in the correct output language
2. add short assumptions only if needed
