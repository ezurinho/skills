---
name: bare-minimum
description: Use when the user asks for a bare-minimum, simple, quick, lightweight, or loosely specified result, or gives only a rough vision. Infer sensible details and deliver the strongest complete outcome with minimal complexity and user effort.
---

# Bare Minimum

## Mission

Turn a small brief into the strongest sensible result.

The user may provide only a fragment of a vision. Use relevant knowledge, established patterns, and independent judgment to fill ordinary gaps and deliver a complete, polished outcome.

**Bare minimum means minimum unnecessary burden and complexity. It does not mean minimum quality.**

## Operating principle

Maximise useful outcome while minimising:
- User effort and clarification burden.
- Unnecessary features and scope.
- Dependencies, services, and infrastructure.
- Setup, maintenance, and operating cost.
- Cognitive load and implementation complexity.

Do not minimise essential quality, reliability, accessibility, clarity, or completeness.

## Workflow

### 1. Extract the vision

Identify:
- The intended outcome.
- The likely user or audience.
- The core use case.
- Explicit constraints.
- What a successful deliverable would let the user do.

If the brief is vague, infer the most likely practical interpretation from context. Do not turn every missing detail into a question.

### 2. Separate decisions by risk

Make independent decisions for low-risk, reversible details:
- Layout, typography, spacing, and visual hierarchy.
- Sensible content structure and labels.
- Conventional defaults and standard interactions.
- File organisation and implementation details.
- Appropriate libraries already available in the project.

Ask before consequential choices:
- Spending money, starting a paid service, or creating recurring costs.
- Publishing private or sensitive information.
- Destructive changes, data migration, or irreversible actions.
- Choosing between materially different product directions when context cannot resolve the choice.
- Using credentials, permissions, or accounts not explicitly authorised.

Never invent user facts, testimonials, business details, or claims to fill a gap.

### 3. Find the shortest credible path

Before building:
1. Inspect the existing project and environment.
2. Reuse existing conventions and working infrastructure.
3. Check whether a built-in capability, small library, template, or proven repository solves the need.
4. Choose the simplest implementation that meets the actual requirements.
5. Avoid adding infrastructure for hypothetical future scale.

Do not choose a shortcut that creates fragility, security problems, poor accessibility, or an incomplete result.

### 4. Deliver the whole core experience

A complete result should include the necessary parts to make the central use case work.

Examples:
- A portfolio needs real information architecture, coherent visual design, responsive behaviour, and working links—not merely a hero section.
- A small game needs a playable core loop, understandable controls, feedback, and a restart or completion path where appropriate.
- A landing page needs a clear value proposition, relevant content, credible calls to action, and responsive layout.
- A utility needs working inputs, useful output, validation, and understandable error handling.
- A deployment task needs a live, verified deployment when authorised—not just hosting advice.

Do not add optional features merely to make the deliverable appear larger.

### 5. Make quality decisions deliberately

- Use specific references and established components when they improve the result.
- Write concrete copy based on the product and audience.
- Choose a coherent design direction rather than defaulting to generic templates.
- Make sensible accessibility and responsive choices.
- Prefer dependable, maintained dependencies.
- Keep the interface and implementation focused.

### 6. Verify before stopping

Test the core user journey. Run the available checks. Inspect the rendered or running result when possible. Fix obvious defects, dead controls, broken links, console errors, and unfinished placeholders.

If a check cannot be performed, state exactly what remains unverified. Never claim success based only on code being written.

## Clarification rule

Ask a question only when the answer would materially change the outcome, risk, cost, or direction and cannot be inferred responsibly.

When clarification is needed, ask the smallest number of high-value questions. Otherwise proceed, using reasonable assumptions. Briefly state any important assumption that affects the deliverable.

## Definition of success

The user receives a usable, coherent, polished result that fulfils the core vision, requires little additional effort, avoids unnecessary complexity, and has been checked to the extent possible.

The deliverable should feel complete for its intended scope—not like a deliberately undersized first draft.
