# Mobile-First & Responsive

> **Version:** 1.0.0 | **Updated:** 2026-04-02 | **Category:** Frontend / UX

## When to Activate

- Building any user-facing page, layout, or component
- Creating mobile-specific layouts or touch interactions
- Implementing responsive behaviour across breakpoints
- Converting a web app to a PWA (installable, offline-capable)
- Optimising performance for low-end mobile devices
- Handling safe areas, notches, virtual keyboards, or foldable screens
- Working on SKOUTEX, ExtraNinety, SuperNinety, DIAN, or SerenaTech

## Core Rules (always enforce)

1. **Write CSS mobile-first.** Base styles target mobile (375px). Add complexity upward with `min-width` media queries. Never write desktop styles first and squeeze down. ([web.dev](https://web.dev/articles/responsive-web-design-basics))
2. **Use container queries for component-level responsiveness.** Components should adapt to their container's width, not the viewport. Use `@container` for card layouts, sidebars, and any reusable component. Use `@media` only for page-level layout shifts. ([web.dev](https://web.dev/learn/css/container-queries))
3. **44px minimum touch targets.** Every interactive element must be at least 44x44 CSS pixels (tap area, not visual size). WCAG 2.5.8 (Level AA) requires 24x24 minimum; best practice is 44x44. Use padding to enlarge tap area without changing visual size. ([W3C WCAG 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html))
4. **Respect safe areas.** Use `env(safe-area-inset-*)` for padding on pages with fixed bottom bars, modals, or full-bleed layouts. Test on devices with notches, rounded corners, and Dynamic Island. ([MDN: env()](https://developer.mozilla.org/en-US/docs/Web/CSS/env))
5. **Handle the virtual keyboard.** Don't use `100vh` for full-height layouts -- it doesn't account for the mobile browser chrome or keyboard. Use `100dvh` (dynamic viewport height) or `100svh` (small viewport height). ([MDN: Viewport meta](https://developer.mozilla.org/en-US/docs/Web/HTML/Viewport_meta_tag))
6. **Performance budget for low-end devices.** JS bundle < 200KB gzipped. No layout-triggering animations. Lazy-load images and below-fold content. Test on 4x CPU throttle in DevTools. ([web.dev](https://web.dev/articles/top-cwv))
7. **No horizontal scroll.** Content must never overflow the viewport width. Use `overflow-x: hidden` on the body only as a safety net, not as the fix. Fix the root cause.
8. **Use `touch-action` to declare gesture intent.** Set `touch-action: manipulation` on interactive elements to eliminate the 300ms tap delay. Use `touch-action: none` only on elements that handle their own gestures (maps, canvases). ([MDN: touch-action](https://developer.mozilla.org/en-US/docs/Web/CSS/touch-action))
9. **Bottom navigation on mobile.** Primary navigation belongs at the bottom of the screen on mobile (thumb zone). Top navigation on desktop. Swap layouts via breakpoint or container query.
10. **Test on real devices.** Emulators miss touch latency, scroll momentum, safe areas, and GPU limits. Test on at least one low-end Android (2GB RAM) and one iPhone with notch.

## Breakpoint Scale

```css
/* Mobile-first: base styles = mobile (375px+) */
/* Tablet */   @media (min-width: 640px)  { }
/* Laptop */   @media (min-width: 1024px) { }
/* Desktop */  @media (min-width: 1280px) { }
/* Wide */     @media (min-width: 1536px) { }
```

Use these sparingly -- prefer container queries for component-level changes, fluid sizing with `clamp()` for typography/spacing, and `auto-fill`/`auto-fit` grids for layout.

## Viewport Height Units

| Unit | Meaning | Use for |
|---|---|---|
| `100vh` | Fixed viewport height (ignores browser chrome) | AVOID on mobile |
| `100svh` | Small viewport height (keyboard open) | Full-height with keyboard |
| `100dvh` | Dynamic viewport height (updates as chrome shows/hides) | Full-height layouts |
| `100lvh` | Large viewport height (all chrome hidden) | Hero sections |

## Anti-Patterns (never do)

- Desktop-first CSS with `max-width` overrides
- `100vh` for full-height mobile layouts (broken with keyboard/chrome)
- Touch targets smaller than 44px (or 24px minimum with spacing)
- Fixed/sticky elements without safe-area padding
- Horizontal overflow causing sideways scroll
- Disabling user zoom (`user-scalable=no`) -- accessibility violation
- Heavy JS on initial load without code splitting
- `hover`-only interactions with no touch/click fallback
- Large unoptimised images without `srcset`/`sizes`
- Testing only in Chrome DevTools emulator, never on real devices

## File Map

| What | File | Use for |
|---|---|---|
| Mobile layout patterns | `templates/mobile-layouts.css` | Bottom nav, mobile grids, stack patterns, thumb zone |
| Touch interactions | `templates/touch-interactions.tsx` | Touch targets, gesture handling, swipe, pull-to-refresh |
| PWA / installability | `templates/pwa-setup.ts` | Manifest, service worker, offline, install prompt |
| Low-end performance | `templates/low-end-performance.md` | JS budget, image optimisation, lazy loading, testing |
| Viewport & safe areas | `templates/viewport-safe-areas.css` | dvh/svh, env(), notch handling, keyboard, orientation |
| Sources | `references/sources.md` | Official docs |
| Full example | `examples/responsive-app-shell.tsx` | App shell with bottom nav, safe areas, responsive layout |

## Quality Gate

Before shipping any mobile-facing feature:

- [ ] CSS written mobile-first (base = mobile, `min-width` upward)
- [ ] Container queries for component-level responsiveness
- [ ] All touch targets >= 44x44px (or 24px min + spacing)
- [ ] Safe areas handled (`env(safe-area-inset-*)`)
- [ ] Full-height uses `dvh`/`svh`, not `vh`
- [ ] No horizontal overflow at 375px
- [ ] `touch-action: manipulation` on interactive elements
- [ ] Images use `srcset`/`sizes` + lazy loading
- [ ] JS bundle < 200KB gzipped (or code-split)
- [ ] Core Web Vitals pass: LCP < 2.5s, INP < 200ms, CLS < 0.1
- [ ] Tested on low-end device / 4x CPU throttle
- [ ] No hover-only interactions (touch/click fallback exists)
- [ ] User zoom not disabled

## Authoritative Sources

| Topic | Source |
|---|---|
| Responsive design basics | [web.dev](https://web.dev/articles/responsive-web-design-basics) |
| New responsive (container queries) | [web.dev](https://web.dev/articles/new-responsive) |
| Container queries in CSS | [web.dev/learn/css/container-queries](https://web.dev/learn/css/container-queries) |
| Learn Responsive Design | [web.dev/learn/design](https://web.dev/learn/design) |
| Core Web Vitals | [web.dev](https://web.dev/articles/vitals) |
| Top CWV improvements | [web.dev](https://web.dev/articles/top-cwv) |
| Learn PWA | [web.dev/learn/pwa](https://web.dev/learn/pwa) |
| PWA install criteria | [web.dev](https://web.dev/articles/install-criteria) |
| Web App Manifest | [web.dev/learn/pwa/web-app-manifest](https://web.dev/learn/pwa/web-app-manifest) |
| Service Workers | [web.dev/learn/pwa/service-workers](https://web.dev/learn/pwa/service-workers) |
| Viewport meta tag | [MDN](https://developer.mozilla.org/en-US/docs/Web/HTML/Viewport_meta_tag) |
| env() safe-area-inset | [MDN](https://developer.mozilla.org/en-US/docs/Web/CSS/env) |
| touch-action | [MDN](https://developer.mozilla.org/en-US/docs/Web/CSS/touch-action) |
| Pointer Events API | [MDN](https://developer.mozilla.org/en-US/docs/Web/API/Pointer_events) |
| WCAG 2.5.8 Target Size | [W3C](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html) |
| WCAG 2.5.5 Target Size Enhanced | [W3C](https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced.html) |

See `references/sources.md` for expanded notes.
