# Animation & Interactions

> **Version:** 1.0.0 | **Updated:** 2026-04-02 | **Category:** Frontend Motion

## When to Activate

- Adding any animation, transition, or motion to a UI
- Building page transitions, route animations, or loading states
- Implementing scroll-based effects (parallax, reveal, pin, scrub)
- Creating hover states, tap feedback, or micro-interactions
- Using Motion (Framer Motion), GSAP, or Locomotive Scroll
- Building skeleton loaders or shimmer effects
- Optimising animation performance (jank, CLS, frame drops)
- Working on SKOUTEX, ExtraNinety, SuperNinety, DIAN, or SerenaTech

## Core Rules (always enforce)

1. **Composite-only properties.** Animate only `transform` and `opacity`. Never `width`, `height`, `top`, `left`, `margin`, `padding`, `border`, `box-shadow` (use `filter: drop-shadow()` or scale tricks instead). This keeps animations on the compositor thread — zero main-thread cost. ([web.dev](https://web.dev/articles/animations-guide))
2. **`prefers-reduced-motion` always.** Every animation must be wrapped. CSS: `@media (prefers-reduced-motion: reduce)`. JS: `useReducedMotion()` from Motion. No exceptions — WCAG 2.3.3 requirement. ([MDN](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion))
3. **Custom easing only.** Never `linear` or `ease`. Use purpose-built cubic-beziers or spring physics. See easing table below.
4. **Duration budget.** Micro: 100-200ms. Transitions: 200-400ms. Entrances: 300-600ms. Complex sequences: 500-800ms max. Nothing longer unless scrub-driven.
5. **Stagger cap.** Max 80ms between children. Max 8-10 staggered items visible at once — beyond that, batch them.
6. **`will-change` discipline.** Apply only to elements about to animate. Remove after animation completes. Never apply to more than a handful of elements simultaneously. ([web.dev](https://web.dev/articles/stick-to-compositor-only-properties-and-manage-layer-count))
7. **Skeleton before spinner.** Always use skeleton loaders shaped like the incoming content. Spinners only for indeterminate actions (submit, network calls).
8. **No scroll hijacking.** Users must retain full native scroll control. Smooth scroll via Lenis/Locomotive is fine — overriding scroll distance or direction is not.
9. **Mobile restraint.** Disable parallax on devices < 768px. Reduce stagger counts. Simplify or remove complex timelines. Test on low-end Android.
10. **Exit animations required.** Every element that animates in must animate out. Use `AnimatePresence` (Motion) or `scrollTrigger.kill()` (GSAP) for cleanup.

## Library Decision Matrix

| Use Case | Library | Why |
|---|---|---|
| UI transitions, hover/tap, layout shifts | **Motion** (formerly Framer Motion) | Declarative React-native, `layout` prop, `AnimatePresence` |
| Complex timelines, SVG morph, text split | **GSAP** + plugins | Fine-grained control, scrub, pin, SplitText |
| Scroll-driven reveal/parallax (simple) | **CSS `animation-timeline`** | Zero JS cost, compositor-thread, cross-browser 2026 |
| Smooth scroll + parallax + detection | **Locomotive Scroll v5** (built on Lenis) | 9.4kB, TypeScript, dual IntersectionObserver |
| Route/page transitions | **Motion `AnimatePresence`** | `mode="wait"`, exit animations, layout awareness |
| Skeleton loading | **react-loading-skeleton** or custom CSS | Shimmer gradient, structure-matching shapes |

## Easing Reference

| Name | Value | Use For |
|---|---|---|
| `ease-out-expo` | `cubic-bezier(0.16, 1, 0.3, 1)` | Primary exit — entrances, reveals, most UI |
| `ease-out-quart` | `cubic-bezier(0.25, 1, 0.5, 1)` | Smooth deceleration — subtle transitions |
| `ease-in-out` | `cubic-bezier(0.65, 0, 0.35, 1)` | Symmetric — tab switches, toggles |
| `ease-spring` | `cubic-bezier(0.34, 1.56, 0.64, 1)` | Overshoot — playful, attention-grabbing |
| `ease-bounce` | `cubic-bezier(0.34, 1.8, 0.64, 1)` | Strong overshoot — toasts, notifications |
| M3 Expressive | `spring(stiffness: 300, damping: 20)` | Material 3 hero moments — bouncy, alive |
| M3 Standard | `spring(stiffness: 400, damping: 30)` | Material 3 default — controlled, professional |

## Duration Budget

| Category | Range | Examples |
|---|---|---|
| Instant feedback | 50-100ms | Button press scale, colour shift |
| Micro-interaction | 100-200ms | Hover state, toggle, checkbox |
| Transition | 200-400ms | Tab change, dropdown, accordion |
| Entrance | 300-600ms | Card reveal, section fade-in |
| Page transition | 300-500ms | Route crossfade + Y shift |
| Complex sequence | 500-800ms | Hero entrance with staggered children |
| Skeleton shimmer | 1500-2000ms | Looping shimmer sweep |

## Anti-Patterns (never do)

- Animate layout properties (`width`, `height`, `top`, `left`) → use `transform`
- `will-change` on everything → apply only pre-animation, remove after
- `linear` or `ease` easing → custom cubic-bezier or spring
- Stagger > 100ms → cap at 80ms
- Scroll hijacking → let users scroll naturally
- Spinner for content loading → skeleton shaped like content
- Parallax on mobile → disable below 768px
- Missing exit animation → always animate out
- Animation without `prefers-reduced-motion` → always wrap
- GSAP + Motion on same element → pick one per element, can coexist on page

## File Map

| What | File | Use for |
|---|---|---|
| Motion patterns | `templates/motion-patterns.tsx` | Variants, gestures, layout, AnimatePresence, useScroll |
| GSAP + ScrollTrigger | `templates/gsap-scroll-trigger.tsx` | Pin, scrub, snap, timelines, SplitText, horizontal scroll |
| Locomotive Scroll | `templates/locomotive-scroll.tsx` | Smooth scroll setup, parallax, scroll detection |
| Page transitions | `templates/page-transitions.tsx` | Route animations, crossfade, slide, shared layout |
| Skeleton loaders | `templates/skeleton-loaders.tsx` | Shimmer, pulse, structure-aware skeletons |
| Hover & micro-interactions | `templates/hover-micro-interactions.tsx` | Button, card, link, toggle, menu hover/tap patterns |
| Performance guide | `references/performance-safe-patterns.md` | Compositor rules, layer management, profiling |
| Sources | `references/sources.md` | Official documentation links |
| Full example | `examples/animated-feature-section.tsx` | Complete section with stagger, scroll, hover, skeleton |

## Quality Gate

Before shipping any animation:

- [ ] Only `transform` and `opacity` animated (compositor-safe)
- [ ] `prefers-reduced-motion` respected (CSS + JS)
- [ ] Custom easing used (no `linear`/`ease`)
- [ ] Duration within budget for animation type
- [ ] Exit animation present for every entrance
- [ ] Skeleton loader for async content (not spinner)
- [ ] Stagger ≤ 80ms, ≤ 10 visible items
- [ ] `will-change` applied only pre-animation, removed after
- [ ] Parallax disabled on mobile (< 768px)
- [ ] Tested at 60fps on low-end device / throttled CPU
- [ ] No layout shifts (CLS < 0.1)
- [ ] GSAP ScrollTriggers cleaned up on unmount

## Authoritative Sources

| Topic | Source |
|---|---|
| Compositor-only animation | [web.dev: High-performance CSS animations](https://web.dev/articles/animations-guide) |
| Why animations are slow | [web.dev: Animations overview](https://web.dev/articles/animations-overview) |
| Layer management | [web.dev: Compositor properties](https://web.dev/articles/stick-to-compositor-only-properties-and-manage-layer-count) |
| CSS scroll-driven animations | [web.dev: Web platform March 2026](https://web.dev/blog/web-platform-03-2026) |
| Motion (Framer Motion) docs | [motion.dev](https://motion.dev/docs/react) |
| Motion: AnimatePresence | [motion.dev/docs/react-animate-presence](https://motion.dev/docs/react-animate-presence) |
| Motion: Layout animations | [motion.dev/docs/react-layout-animations](https://motion.dev/docs/react-layout-animations) |
| Motion: useScroll | [motion.dev/docs/react-use-scroll](https://motion.dev/docs/react-use-scroll) |
| GSAP ScrollTrigger | [gsap.com/docs/v3/Plugins/ScrollTrigger](https://gsap.com/docs/v3/Plugins/ScrollTrigger/) |
| Locomotive Scroll v5 | [scroll.locomotive.ca/docs](https://scroll.locomotive.ca/docs/) |
| MDN: prefers-reduced-motion | [MDN](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion) |
| MDN: Web Animations API | [MDN](https://developer.mozilla.org/en-US/docs/Web/API/Web_Animations_API/Using_the_Web_Animations_API) |
| MDN: Animation performance | [MDN](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/CSS_JavaScript_animation_performance) |
| M3 Motion system | [m3.material.io/styles/motion](https://m3.material.io/styles/motion/overview/specs) |
| WCAG 2.3.3 Animation | [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/#animation-from-interactions) |

See `references/sources.md` for expanded notes and browser support tables.
