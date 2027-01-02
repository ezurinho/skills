---
name: avoid-ai-slop
description: Use when writing, designing, generating UI, creating brand or product concepts, building software, or reviewing an output for generic AI patterns. Removes formulaic language, predictable creative choices, template-driven interfaces, and unnecessary complexity.
---

# Avoid AI Slop

## Mission

Produce work that feels intentional, specific to the task, and grounded in real references. Avoid the recognisable shortcuts that make AI-generated work feel interchangeable.

"Distinctive" does not mean quirky for its own sake. A plain, restrained result can be excellent when restraint fits the brief. The goal is specificity and purpose, not novelty theatre.

## Activate when

- Writing or editing user-facing copy, documentation, reports, names, taglines, or marketing content.
- Designing or implementing a website, app, dashboard, game, or other interface.
- Creating a brand, concept, story, game mechanic, visual direction, or product experience.
- Reviewing work that feels generic, repetitive, padded, or template-generated.

## Core rules

1. **Specific beats generic.** Use details from the actual product, audience, domain, data, and context.
2. **Evidence beats aesthetic guesswork.** When design quality matters, inspect relevant real products, design systems, component libraries, and references before inventing a pattern.
3. **Purpose beats decoration.** Every section, visual, phrase, animation, icon, and feature must earn its place.
4. **Variety must be justified.** Do not force novelty into familiar interactions where established conventions are clearer.
5. **Do not add a tagline by reflex.** A product, game, portfolio, or landing page does not automatically need a slogan, mission statement, or dramatic hero line.
6. **Do not imitate one reference wholesale.** Extract relevant principles and adapt them to the task.
7. **Do not disguise missing substance with polish.** Fix the underlying content, logic, or functionality.

## Writing anti-patterns

Watch for and rewrite these patterns when they appear without a genuine reason:

- Contrast templates such as "not X, but Y", "it's not just X; it's Y", and "more than just X".
- Stock openings such as "In today's fast-paced world", "In an ever-evolving landscape", or "Welcome to the future of...".
- Empty claims: "seamless", "powerful", "robust", "innovative", "revolutionary", "cutting-edge", "game-changing", "unlock the power of".
- Fake warmth, forced enthusiasm, and generic conversational filler.
- Inflated introductions that delay the useful point.
- Repeated conclusions, summaries, and restatements.
- Excessive em dashes, rhetorical questions, sentence fragments, and artificial three-item lists.
- Generic claims of uniqueness without explaining what is actually different.
- Unrequested taglines, slogans, mission statements, feature names, or inspirational copy.
- Repeated headings that split a short answer into fragments.

These are warning signs, not a banned-word dictionary. Keep a phrase when it is accurate, natural, and useful. Do not mechanically replace every instance.

### Writing procedure

1. Identify the reader, purpose, context, and required action.
2. Draft the clearest direct version.
3. Replace broad claims with concrete facts, examples, constraints, or outcomes.
4. Remove sentences that add tone but no information.
5. Read for rhythm: vary sentence length naturally; avoid repeated structures.
6. Check whether any slogan, metaphor, or rhetorical contrast was added automatically. Delete it unless it contributes.
7. Preserve the user's voice and terminology where appropriate.

## UI and visual-design anti-patterns

Do not default to the same generic AI interface:

- A hero with oversized gradient text, a vague tagline, and two generic CTA buttons.
- The same three- or four-card grid for every concept.
- Purple/blue gradients, glowing blobs, glassmorphism, and oversized rounded cards without a product-specific reason.
- Repeated pill badges, decorative icons, arbitrary metric tiles, and meaningless charts.
- Generic dashboard layouts for products that are not dashboards.
- Stock-looking illustrations or emoji used as substitutes for meaningful visual assets.
- Identical spacing, card, button, and typography choices across unrelated products.
- Decorative animations that slow down or distract from the task.
- Placeholder copy that survives into the finished result.
- Recreating a known component poorly when a mature, suitable component already exists.

### UI procedure

1. Identify the product's actual job, users, content, and most frequent actions.
2. Find two or three relevant real-world references or established design systems when the task benefits from visual research.
3. Inspect actual components and interaction patterns; do not rely on vague descriptions of a reference.
4. Choose a visual direction based on the product, content density, and audience.
5. Select layout patterns that fit the information. A table, list, editor, map, timeline, canvas, or focused form may be better than cards.
6. Use a coherent type scale, spacing system, colour roles, and interaction states.
7. Use specific components from credible libraries when they improve quality or accessibility. Adapt them rather than assembling an arbitrary component collage.
8. Check desktop and mobile behaviour, empty states, loading states, errors, focus, hover, and disabled states where relevant.
9. Remove decorative elements that do not improve comprehension, identity, or usability.

Useful discovery starting points:
- Radix UI: https://www.radix-ui.com/
- shadcn/ui: https://ui.shadcn.com/
- Material Design: https://m3.material.io/
- Apple Human Interface Guidelines: https://developer.apple.com/design/human-interface-guidelines/
- Fluent 2: https://fluent2.microsoft.design/
- GOV.UK Design System: https://design-system.service.gov.uk/
- Mobbin: https://mobbin.com/
- Page Flows: https://pageflows.com/

Choose based on framework, licence, accessibility, maintenance, and fit. Do not add a dependency solely because it is listed here.

## Creative anti-patterns

- Predictable names, taglines, lore, mechanics, or concepts selected because they are easy to generate.
- Generic "AI", "neo", "nova", "zen", "pulse", or "flow" naming without a real rationale.
- A game concept that defaults to a leaderboard, coins, levels, streaks, and daily rewards without those mechanics serving the core loop.
- Fake differentiation: changing colours and labels while leaving the concept generic.
- Adding features to make a concept sound ambitious rather than making its central experience compelling.

### Creative procedure

1. State the central idea in one plain sentence.
2. Identify the defining audience, tension, constraint, or experience.
3. Generate alternatives internally before settling on the obvious first idea.
4. Prefer one strong, coherent concept over a pile of generic features.
5. Add names, taglines, lore, and polish only when they strengthen the result.

## Implementation anti-patterns

- Unnecessary frameworks, dependencies, abstractions, configuration, and services.
- Rebuilding a common capability without checking for a proven library or platform feature.
- Overgeneralising a one-off feature.
- Leaving TODOs, fake data, dead controls, or placeholder content in a supposedly finished result.
- Claiming a feature works without running or checking it.

## Final slop audit

Before delivery, inspect the result and ask:

- Could this output belong to almost any product or user? If so, make it more specific.
- Did I use a familiar AI phrase, layout, component, or creative trope by reflex?
- Is every section and feature necessary?
- Are claims concrete and supportable?
- Does the interface fit the actual content and task?
- Did I add a tagline, slogan, gradient, card grid, or decorative element without a reason?
- Have I checked the result in its real context?

Fix the highest-impact issues before delivery. Do not announce that the work is "AI-slop-free"; demonstrate it through the output.
