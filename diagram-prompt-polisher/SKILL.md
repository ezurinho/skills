---
name: diagram-prompt-polisher
description: Upgrade a rough diagram prompt into a more professional, structured, and image-model-friendly version with stronger layout, module, and style control.
---

# Diagram Prompt Polisher

Use this skill when the user already has a rough prompt, topic line, or blurry idea and wants it upgraded.
Follow the output language rule in [../references/language-policy.md](../references/language-policy.md).

## Upgrade rules

Always improve along these dimensions:

1. structure
2. module count
3. connection logic
4. style references
5. output specification

## Mandatory fixes

If the draft is missing any of these, add them:

- a specific layout
- 4 to 8 labeled modules when the diagram is multi-part
- arrow semantics when flows matter
- a disciplined style blend
- white background and clarity requirements unless the user asked otherwise

## Output

Return:

1. `Upgraded prompt:` the final prompt in the correct output language
2. `What changed:` short bullets describing the structural improvements

## Guidance

- If the draft only says "draw an AI architecture diagram", transform it into a precise layered specification.
- If the draft is already decent, keep its topic but strengthen its control fields.
- Do not overcomplicate a simple user request with unnecessary visual flourishes.
