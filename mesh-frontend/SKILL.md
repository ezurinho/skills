---
name: mesh-frontend
description: Design, build, redesign, critique, and polish production frontend interfaces with named UI/UX quality gates. Use when building or changing any UI — pages, dashboards, flows, components, design systems — when implementing a frontend plan, handoff doc, or mockup produced by another session or design tool, or when a page looks off, boxed, spaced out, cramped, hollow, or generic and needs diagnosis.
---

# Mesh Frontend

Create interfaces that belong to their product, and never silently build a known UI/UX defect: audit the plan before code and the pixels after, flag what you find.

## Operating contract

- Inspect the product, users, repo, existing UI, tokens, and constraints before choosing a direction. Treat an established design system as evidence to extend, not an obstacle.
- Ground visual decisions in the subject, audience, and the page's job — never a fashionable template. Keep common controls conventional; spend distinctiveness on expression and composition.
- Cover the states the surface can actually reach: default, hover, focus, active, selected, loading, empty, error, disabled, success, destructive confirmation.
- Accessibility, responsiveness, and honest content are part of design quality, not cleanup passes.
- Validate through the running interface. Compilation and passing tests are never completion evidence on their own.

## Modes

- **Greenfield:** establish a new visual language within product and technical constraints.
- **Evolution:** preserve brand, IA, behavior, and working accessibility while improving weak areas. Default when the request is ambiguous.
- **Overhaul:** new visual language with an explicit list of invariant content, routes, behavior, and brand assets.
- **Critique:** inspect and prioritize findings; change no files unless implementation was also requested.

Any mode may additionally start from **an external plan** — a handoff doc, spec, or mockup produced by another session or a design tool. If one exists, step 2 is mandatory.

## Workflow

**1. Understand and inspect.** Identify the users, the surface's job, real content, and high-risk actions. Locate the rendered entry point, tokens, component patterns, icon system, and build commands. Run the existing interface and capture baseline screenshots when changing UI. Check whether the project already provides a capability before adding a library.

**2. Consume the external plan (when one exists).** Read it fully. Extract the design language, decisions, and constraints it establishes — these are commitments to honor, not suggestions. Then audit the plan itself against [failure-modes.md](references/failure-modes.md) and the relevant heuristics in [ux-laws.md](references/ux-laws.md) **before writing code**. Report what the audit found using the flag format below. If the user is present, wait for their ruling on flagged items that change the plan's visible outcome. If the user is not available, fix the flagged failure modes in flight — honor the plan's intent, structure, and scope while correcting the rendering-level defects the catalog names — and log every plan→build deviation with its reason. Building a flagged defect as-specified is only correct when the plan text shows the planners already saw and accepted that exact tradeoff. An approved plan can still contain defects — approval covers intent, not pixel-level failure modes the planners never saw rendered.

**3. State a compact direction.**

```text
Mode: greenfield | evolution | overhaul | critique (+ external plan?)
User and job: who is here and what must they accomplish
Direction: a concrete, subject-specific visual thesis
Signature: one memorable element or compositional idea
System: tokens/components reused, or the minimal new token set
UX risks: the few heuristics or failure modes most likely to bite here
Validation: viewports, flows, states, and checks that will prove completion
```

**4. Implement a vertical slice.** Reuse semantic tokens and existing primitives; establish only what the task needs. Build the smallest coherent path exercising real structure, styling, behavior, data, and states; verify it before spreading the pattern. Use real content where available; label mock data and asset gaps instead of inventing authoritative-looking values. Icons: existing system first, then [icons.md](references/icons.md).

**5. Complete responsive, accessible, state behavior.** Follow [accessibility-responsive.md](references/accessibility-responsive.md). Design narrow, medium, and wide compositions intentionally; verify keyboard, focus, names, contrast, reading order, zoom, and reduced motion.

**6. Audit the rendered result.** Take screenshots at narrow, medium, and wide widths, in every theme the product supports (dark mode is where contrast failures hide). Run [failure-modes.md](references/failure-modes.md) against what you actually see, then the review pass in [review-and-handoff.md](references/review-and-handoff.md). Fix or flag every finding — a finding observed and dropped is a silent defect shipped.

**7. Close or hand off honestly.** Report changed files, design decisions, flags raised and their resolutions, validation evidence, and remaining work. For multi-session work follow [review-and-handoff.md](references/review-and-handoff.md).

## Flag format

Report each plan or render defect as a numbered item:

```text
1. [failure-mode name] — [where: surface/component/plan section]
   Problem: [what a user sees or suffers, one sentence]
   Fix: [concrete proposed change]
   Basis: [heuristic or failure-mode entry]
```

Every deviation you make from an external plan gets logged in your report with its reason — plan says X, built Y, because Z. Silent deviation and silent compliance with a known defect are both failures.

## References

| Need | Read |
| --- | --- |
| Diagnose or prevent pages that look boxed, hollow, cramped, generic, dead, or off | [failure-modes.md](references/failure-modes.md) |
| Choose or critique a visual direction; avoid generic output | [visual-design.md](references/visual-design.md) |
| Select behavioral heuristics or justify a UX decision | [ux-laws.md](references/ux-laws.md) |
| Implement responsive behavior, accessibility, forms, states, motion | [accessibility-responsive.md](references/accessibility-responsive.md) |
| Choose, implement, or audit icons | [icons.md](references/icons.md) |
| Post-implementation review, critique output, multi-session handoff | [review-and-handoff.md](references/review-and-handoff.md) |
| Provenance, licensing, source influence | [source-map.md](references/source-map.md) |

For a full build, read failure-modes, visual-design, and accessibility-responsive; add ux-laws when behavior or IA needs deliberate reasoning.

## Hard rules

- Do not replace brand assets, routes, navigation labels, legal copy, analytics contracts, or working interaction semantics silently.
- Do not fabricate data, metrics, testimonials, or fake-complete placeholder content presented as real; label every mock.
- Do not weaken or remove acceptance criteria to make work appear complete.
- Do not use icons or color as the sole carrier of essential meaning, or add motion without purpose and a reduced-motion outcome.
- Do not force a framework, component library, or fixed aesthetic the project didn't choose.

## Completion standard

Finish only when the relevant user flow works end to end, screenshots at representative widths and themes have been inspected and pass the failure-mode audit, applicable states exist, accessibility basics pass, project checks run, and every flag raised is either fixed or explicitly reported. If the environment limits validation, state exactly what remains unverified.
