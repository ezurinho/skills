---
name: YankielDBC2__pagespeed-optimization
description: Optimize websites, landing pages, and web apps for PageSpeed Insights, Core Web Vitals, and Lighthouse while preserving visual quality, brand polish, and conversion UX. Use when improving LCP, INP, CLS, TTFB, render-blocking resources, hydration cost, image/font loading, third-party script overhead, or when implementing performance fixes in HTML, Next.js, React, or TypeScript.
version: 1.1.0
---

# PageSpeed Optimization

## Overview

Use this skill to improve real user performance, not just lab scores. It is for pages that need to load faster, respond faster, and shift less while keeping the intended design, motion, and conversion flow intact.

Read the references when you need the official PSI model, metric thresholds, or detailed optimization tactics:

- `references/pagespeed-insights-official-notes.md`
- `references/optimization-playbook.md`
- `references/stack-implementations.md`

## Workflow

1. Establish the performance goal and the visual constraints.
2. Measure mobile and desktop separately in PageSpeed Insights.
3. Compare field data and lab data before changing anything.
4. Identify the dominant bottleneck: LCP, INP, CLS, TTFB, JS, CSS, images, fonts, or third-party code.
5. Apply the smallest fix that improves performance without flattening the UI.
6. Re-test after every meaningful change on mobile and desktop.
7. Document the tradeoffs and the remaining gaps.

## Baseline Rules

- Use PSI as the primary diagnostic entry point.
- Treat field data as the real-user signal and lab data as the debugging signal.
- Read the mobile and desktop reports independently; do not assume one result explains the other.
- If the page lacks page-level field data, inspect origin-level data and continue with the best available evidence.

## Non-Negotiable Rules

- Do not remove useful content, hierarchy, trust signals, or conversion paths just to push a score up.
- Do not replace a strong visual hero with a generic low-density layout.
- Do not hide the LCP element behind client-only rendering unless you have measured the tradeoff and accepted it.
- Do not preload everything. Only preload what is truly critical.
- Do not ship a change that improves the metric but clearly harms perceived quality, accessibility, or business conversion.
- Do not stop at lab numbers if the real page still feels slow on a phone.

## Metric Playbook

### LCP

Optimize the element users actually see first.

- Make the LCP asset discoverable in the initial HTML.
- Prefer server-rendered or statically rendered above-the-fold content.
- Use responsive images, correct dimensions, and efficient formats.
- Preload the true hero image or critical font only when it is the real LCP dependency.
- Reduce TTFB, blocking CSS, and blocking JavaScript before tuning cosmetics.
- Avoid CSS background images for the hero unless there is a deliberate reason and the preload path is correct.

### INP

Reduce main-thread work and long tasks.

- Keep event handlers short and focused.
- Split expensive work into smaller tasks.
- Move non-UI computation off the main thread when possible.
- Defer non-critical scripts, widgets, and analytics until after interaction.
- Avoid layout thrashing, large synchronous loops, and heavy hydration on startup.
- Keep client-side rendering islands small when the rest of the page can be static or server-rendered.

### CLS

Reserve space before content arrives.

- Set width and height, or `aspect-ratio`, for media and embeds.
- Reserve container space for ads, chat widgets, maps, cookie banners, and late-loading modules.
- Avoid injecting content above the fold after the page has already started painting.
- Stabilize web fonts and sticky UI so they do not push content around.
- Animate with transforms and opacity when possible, not layout-affecting properties.

## Implementation Priorities

1. Fix the metric that is actually failing the page experience.
2. Fix the bottleneck that blocks the biggest visible content first.
3. Remove unnecessary JS, CSS, or third-party code only after the critical path is understood.
4. Prefer structural fixes over one-off hacks.
5. Validate the design after every change set.

## Stack Patterns

Use the reference examples when implementing the fix in code:

- HTML: keep the critical path semantic, stable, and preload only the true LCP dependency.
- Next.js: keep metadata in Server Components, use `next/image` for visual stability, and isolate client-only interactivity.
- React: keep the interactive surface small, use transitions for non-blocking updates, and defer non-critical UI.
- TypeScript: encode budgets, route rules, and performance contracts in types so regressions are harder to introduce.

## Output Expectations

When you finish a task with this skill, provide:

- the pages or templates touched;
- the measured before/after result;
- the concrete changes made;
- any visual tradeoff that remains;
- any follow-up work needed for mobile, desktop, or production data.
