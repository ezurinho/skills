---
name: mechanism-business-diagram-prompt
description: Generate Image-2 prompts for mechanism diagrams, business model diagrams, value loops, flywheels, and platform ecosystem maps.
---

# Mechanism And Business Diagram Prompt

Use this skill when the user wants to explain a business mechanism, platform loop, ecosystem, flywheel, monetization structure, or strategic relationship map.
Follow the output language rule in [../references/language-policy.md](../references/language-policy.md).

## Preferred structure

Choose one of these layouts:

- center hub with surrounding nodes
- circular flywheel
- radial ecosystem
- three-column mechanism

## Process

1. Identify the center entity, such as a platform, token, product, or strategic core.
2. List the surrounding actors, modules, or revenue nodes.
3. Show the loop logic:
   - acquisition
   - value creation
   - retention
   - monetization
   - feedback
4. Use directional arrows to express causal motion rather than static relationships.
5. Prefer consulting-slide clarity and restrained business visuals.

## Style defaults

- McKinsey consulting slide
- keynote-level clarity
- clean white background
- limited but intentional color coding

## Output

Return one prompt in the correct output language with:

- central hub
- surrounding entities
- loop or directional logic
- layout choice
- style references
- output clarity spec

Default to the user's instruction language unless the user explicitly asks for another output language.

If the user asks for investor or strategy materials, bias toward concise labels and executive readability.
