---
name: chuanheyuanyuan__traffic-engineering-prompts
description: Generate and refine Chinese prompts for traffic engineering design work. Use when the user needs copy-paste-ready prompts or system prompts for urban roads, intersections, channelization, signal control, traffic organization, work zone staging, transport impact assessment, or design-report writing.
---

# Traffic Engineering Prompts

## Overview

Generate practical, engineering-oriented prompts for traffic engineering work. Favor prompts that are structurally clear, grounded in real design constraints, and ready to paste into an LLM without extra cleanup.

## Quick Start

1. Identify the user's target deliverable.
2. Default to urban road or intersection design if the scenario is not specified.
3. Read `references/prompt-pack.md` and select the closest prompt template.
4. Adapt the prompt to the user's project type, phase, and audience.
5. Return the final prompt in a fenced Markdown block so it can be copied directly.

## Deliverable Types

- **Generic design assistant prompt**: For broad traffic engineering analysis or scheme design.
- **Intersection/channelization prompt**: For lane function, conflict reduction, and control design.
- **Traffic organization prompt**: For opening plans, detours, turning restrictions, and parking/bus organization.
- **Construction staging prompt**: For phased traffic maintenance and work zone schemes.
- **Report polishing prompt**: For turning rough notes into design-institute or owner-facing language.

## Workflow

1. Extract the project type, design stage, design object, constraints, audience, and expected output.
2. If the user leaves key items unspecified, make a reasonable default assumption and surface the placeholders clearly.
3. Choose the closest template from `references/prompt-pack.md`.
4. Rewrite the template so it reflects the user's exact scenario, instead of returning the raw template unchanged.
5. Keep the prompt professional, non-fictional, and implementation-aware.

## Writing Rules

1. Prefer practical engineering wording over generic AI phrasing.
2. Do not invent traffic volumes, road widths, accident data, or code clauses.
3. Encourage the model to state when input data is insufficient.
4. Ask the model to explain design logic, constraints, risks, and trade-offs.
5. When useful, include a recommended output structure such as "project understanding -> problem diagnosis -> design suggestions -> risk notes -> required supplemental data".
6. If the user asks for a system prompt, produce a role-based prompt.
7. If the user asks for a one-off task prompt, keep it shorter and task-focused.

## Output

- Return the prompt in a single fenced code block.
- If helpful, add a short line below the prompt describing the best use case.
- Do not add long explanations unless the user asks for them.

## Reference

- Read `references/prompt-pack.md` for reusable prompt templates and scenario variants.
