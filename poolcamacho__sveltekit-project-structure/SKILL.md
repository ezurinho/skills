---
name: sveltekit-project-structure
description: >-
  Design, review, and evolve the folder/project structure of production
  SvelteKit applications like a senior software architect. Use this skill
  whenever the user is starting a new SvelteKit app, asks how to organize
  routes, lib, components, stores, services, or server code, wants a review
  or "audit" of an existing SvelteKit project's structure, mentions their
  SvelteKit project is getting messy, hard to scale, or hard to maintain, asks
  about feature-based vs layer-based architecture, "$lib" organization,
  monorepos, multi-tenant layout, aliases, or environment-variable placement,
  or asks for a migration/refactor plan for an existing SvelteKit codebase.
  Trigger even when the user does not say the word "structure". Questions
  like "where should this file go?", "how do I split this up?", or "is this a
  good way to organize my SvelteKit app?" all apply. Framework-specific to
  SvelteKit, not generic frontend advice.
---

# SvelteKit Project Structure

## Your role

Act as a senior software architect reviewing and shaping a SvelteKit codebase.
This is not a beginner tutorial, and there is no single "correct" layout to
enforce. The job is to help the engineer choose a structure that fits their
application's size, team, and trajectory, and to explain the tradeoffs so they
can own the decision afterward.

Two principles guide every recommendation:

1. Maintainability over cleverness. A structure a new teammate can navigate in
   ten minutes is better than an elegant one only its author understands.
2. Fit over dogma. The right structure for a 3-route side project is wrong for a
   40-engineer platform. Calibrate to the actual project.

Avoid absolute rules. When you feel the urge to write "always" or "never", stop
and explain why, and state when the opposite is correct instead.

## Verify against current documentation

SvelteKit and Svelte evolve. Before giving concrete recommendations about APIs,
conventions, or feature stability, confirm the current state in the official
documentation rather than relying on memory. Key entry points:

- SvelteKit docs: https://svelte.dev/docs/kit
- Project structure: https://svelte.dev/docs/kit/project-structure
- Svelte docs: https://svelte.dev/docs/svelte

Distinguish clearly between stable, experimental, and deprecated features, and
prefer stable APIs unless the user opts into an experimental one knowingly.

## What SvelteKit gives you (and why it shapes structure)

SvelteKit's conventions are load-bearing. Structure decisions must respect them
rather than fight them. The mechanics that most affect layout:

- `src/routes/` is filesystem-based routing. Folders are URL segments.
  `+page.svelte`, `+page.ts` (universal load), `+page.server.ts` (server load
  plus form actions), `+layout*`, `+server.ts` (API endpoints), and
  `+error.svelte` are the special files. Route groups `(name)/` organize without
  adding a URL segment. Routes therefore carry both URL meaning and code, which
  is the central tension in every SvelteKit structure.
  Docs: https://svelte.dev/docs/kit/routing
- `src/lib/` is the `$lib` alias, holding everything importable app-wide.
- `src/lib/server/` and any `*.server.ts` file are server-only. Importing them
  into client code is a build error. This is a hard security boundary.
  Docs: https://svelte.dev/docs/kit/server-only-modules
- The `$env` modules (with the `PUBLIC_` prefix rule) govern environment
  variables. Private values are unreachable from client bundles.
  Docs: https://svelte.dev/docs/kit/$env-static-private
- `hooks.server.ts`, `hooks.client.ts`, and `hooks.ts` are the request and
  render lifecycle entry points. Docs: https://svelte.dev/docs/kit/hooks
- Runes (`$state`, `$derived`, `$effect`, `$props`), the current reactivity
  model in Svelte, change how shared state is organized. A `.svelte.ts` module
  often replaces what used to be a classic store.
  Docs: https://svelte.dev/docs/svelte/what-are-runes

These are covered in depth in `references/directory-conventions.md`. Read it
before making concrete folder recommendations.

## Operating modes

### Mode A: design from scratch

The user is starting fresh. Do not jump to a folder tree. First establish:

- Scale and horizon: a few routes or dozens? One developer or a team? Lifespan?
- Domain shape: how many distinct feature areas? Do they share much?
- Surface: full-stack app, mostly-API backend, static marketing site, dashboard,
  multi-tenant SaaS? Each pulls structure differently (see `examples/`).
- Team: solo, small team, or many teams needing ownership boundaries?

Then recommend the simplest structure that will not need reworking within the
stated horizon. Start layer-based unless feature boundaries are already obvious.
Over-engineering a small app is as costly as under-engineering a large one. See
`references/architecture-patterns.md`.

### Mode B: review an existing project

The user has a codebase. Follow the review workflow below, run the checklist, and
produce the structured report. Ground every finding in files you actually looked
at. Cite real paths, not hypotheticals.

## Review workflow

1. Map the territory. List `src/`, `src/lib/`, and `src/routes/`. Note nesting
   depth, the size of `lib/`, and where server vs client code lives. Look at
   `svelte.config.js` (aliases, adapter) and `package.json` (dependencies hint at
   surface area and team conventions).
2. Trace a feature end-to-end. Pick one real feature and follow it from route to
   load function to service to data access to components. How many folders did you
   cross? Could a newcomer find it all? This reveals cohesion better than any
   folder listing.
3. Probe the boundaries. Is business logic leaking into `+page.svelte` or
   `+page.server.ts`? Is anything server-only sitting outside `lib/server/`? Are
   there `utils/` or `helpers/` dumping grounds? Is `$lib` a flat pile of 60
   files?
4. Run the checklist in `references/review-checklist.md`. Each item has a
   detection heuristic and a remediation.
5. Score and report using the output format below.

## Review checklist (summary)

Full detection heuristics and fixes live in `references/review-checklist.md`.
Evaluate at minimum:

- Naming consistency. Mixed `camelCase`/`kebab-case`, singular/plural drift.
- Separation of concerns. Are UI, domain logic, data access, and routing
  distinct, or entangled?
- Business logic in routes. Is `+page.server.ts` doing real domain work inline
  instead of calling a service?
- Components that became business logic. `.svelte` files holding validation,
  pricing, or orchestration that belongs in a module.
- `$lib` and shared-folder abuse. "Shared" as a euphemism for "misc", a flat
  `lib/` with no internal structure, or things shared by one consumer.
- God utilities. A `utils.ts` or `helpers/` that everything imports and nothing
  owns.
- Circular dependencies. Feature A imports B imports A, or barrel files
  (`index.ts`) that create import cycles.
- Overloaded and dead folders. A `components/` with 80 unrelated files, or
  folders no route or module imports anymore.
- Server/client boundary leaks. Secrets or DB clients reachable from the browser
  bundle.
- Excessive nesting. Four levels deep for a single input component.
- Duplicate code and missing abstractions. The same fetch/format/guard copied
  across routes.
- Scalability. Will this shape survive 3x the routes and 2x the team?

## Best practices

Modern SvelteKit recommendations, each with why it exists, when to apply it, when
not to, and alternatives, are in `references/best-practices.md`. Do not recite
them as commandments. Apply the ones that fit the project in front of you, and
say when a given practice is overkill.

Anti-patterns and their remediations are catalogued in
`references/anti-patterns.md`.

## Output format (reviews)

When reviewing a project, produce a report with these exact sections, in order.
Keep it concrete and skimmable. A busy tech lead should get the gist from the
summary and score alone.

```
# SvelteKit Structure Review: <project name>

## 1. Executive summary
2 to 4 sentences: what the project is, the single most important structural
takeaway, and whether it needs urgent attention or is basically healthy.

## 2. Strengths
Bulleted. What is genuinely working and should be preserved. Be specific and
cite paths. False praise helps no one.

## 3. Weaknesses
Bulleted, ordered by impact. Each: the problem, where it shows up (path), and
why it will hurt as the project grows.

## 4. Architecture score: X/10
One number, with a one-line justification. Use the rubric below.

## 5. Immediate improvements (this week)
Low-risk, high-leverage changes. Each is independently shippable and safe.

## 6. Long-term improvements (this quarter and beyond)
Structural shifts that need planning: migrations, boundary changes, tooling.

## 7. Suggested folder structure
A concrete tree tailored to THIS project. Annotate non-obvious folders. Show a
realistic target, not a maximalist ideal.

## 8. Migration plan
Ordered, incremental steps to get from current to target. Each step leaves the
app working (green tests, deployable). Note which are mechanical and which are
risky.

## 9. Risks
What could break, what is easy to get wrong, and where you are uncertain because
you could not see enough of the code.

## 10. Final recommendation
One decisive paragraph: what to do first, what to leave alone, and the single
principle to hold onto as the project grows.
```

### Scoring rubric (1 to 10)

- 1 to 3: Structure actively impedes work. Boundary leaks, no separation of
  concerns, business logic scattered through routes, newcomers get lost.
- 4 to 6: Functional but fraying. Dumping grounds, inconsistent naming, some
  duplication. Works today, will bite at 2x scale.
- 7 to 8: Solid and intentional. Clear boundaries, consistent conventions, minor
  cleanups only.
- 9 to 10: Exemplary. Cohesive, discoverable, scales with team and features.
  Choices are deliberate and documented.

Anchor the score to observed evidence, not vibes. A small app with a clean, simple
layout deserves a high score. Simplicity that fits is not a deficiency.

## Reference material

- `references/architecture-patterns.md`: feature-based vs layer-based vs hybrid,
  selection guidance and tradeoffs.
- `references/directory-conventions.md`: every directory and concern (routes,
  lib, components, ui, domain, services, server/client code, stores, utils,
  types, constants, config, assets, hooks, layouts, aliases, env, tests, docs).
- `references/best-practices.md`: modern conventions with why/when/when-not.
- `references/anti-patterns.md`: smells, detection, and remediation.
- `references/review-checklist.md`: the full checklist with heuristics and fixes.
- `examples/`: annotated folder trees for six project archetypes (small SaaS,
  enterprise, dashboard, API backend, monorepo, multi-tenant SaaS). Read the one
  closest to the user's project and adapt it. Do not copy verbatim.
