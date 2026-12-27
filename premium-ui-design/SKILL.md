# Premium UI Design

> **Version:** 2.0.0 | **Updated:** 2026-04-02 | **Category:** Design & Frontend

## When to Activate

- Building any user-facing UI component, page, or layout
- User requests "premium", "polished", "luxury", or "high-end" output
- Creating dashboards, landing pages, marketing sites, or SaaS interfaces
- Implementing design tokens, theming, colour palettes, or dark mode
- Converting Figma designs to code
- Adding motion, micro-animations, or scroll effects
- Working on SKOUTEX, ExtraNinety, SuperNinety, DIAN, or SerenaTech

## Core Rules (always enforce)

1. **No hardcoded values.** Every colour, size, spacing, radius, and shadow must reference a design token. Zero exceptions.
2. **8px grid.** All spacing derives from multiples of 4px. Use `gap` over `margin`.
3. **Fluid typography.** All font sizes use `clamp()` with `rem` units. Never `px` for type.
4. **Elevated neutrals.** Never pure `#000` or `#FFF`. Use warm-tinted near-black/white.
5. **OKLCH colour space.** Generate palettes with perceptually uniform lightness steps.
6. **GPU-only animation.** Animate only `transform` and `opacity`. Never `width`, `height`, `top`, `left`.
7. **Custom easing.** Never `linear` or `ease`. Always custom `cubic-bezier()` — see motion reference.
8. **`prefers-reduced-motion` always.** Wrap every animation. No exceptions. WCAG 2.2 requirement.
9. **All interactive states.** Every element: default → hover → active → focus-visible → disabled.
10. **WCAG AA contrast.** 4.5:1 for body text, 3:1 for large text and UI components. Focus indicators: 2px solid, 3:1 contrast (WCAG 2.4.11).
11. **65ch max line width.** For all body text blocks.
12. **Dark mode parity.** Every component must have explicit dark token values — no opacity hacks.

## Token Architecture

Three layers — never skip a layer:

```
Primitive  →  raw values (hex, px, weights) — never used in components
Semantic   →  intent aliases (--color-bg-surface, --space-section) — used in pages
Component  →  scoped (--button-bg, --card-radius) — used in component files
```

Naming: `--{category}-{property}-{variant}-{state}` (e.g. `--color-surface-elevated-hover`)

## File Map

| What | File | Use for |
|---|---|---|
| Token system | `templates/design-tokens.ts` | Source of truth, CSS var generator, Tailwind bridge |
| Spacing | `templates/spacing-system.css` | 8px grid, fluid spacing, containers |
| Typography | `templates/typography-scale.css` | Fluid modular scale (1.25 ratio), font stacks |
| Colour palettes | `templates/colour-palettes.css` | 6 OKLCH presets (Obsidian, Ivory, Ocean, Ember, Sage, Violet) |
| Glass & depth | `templates/glassmorphism.tsx` | GlassCard, ElevatedCard, elevation system, noise texture |
| Micro-animations | `templates/micro-animations.tsx` | FadeIn, SlideUp, Stagger, ScaleOnHover, Skeleton, PageTransition |
| Scroll effects | `templates/scroll-effects.tsx` | ScrollReveal, Parallax, Progress, TextReveal, CountUp |
| Component rules | `templates/component-rules.tsx` | Radius scale, focus ring, states CSS, icon sizing |
| Figma workflow | `templates/figma-to-code-guide.md` | 5-step conversion: Inspect → Map → Build → Compare → Refine |
| Full example | `examples/premium-card.tsx` | Card applying all rules together |

## Quick-Reference Values

### Spacing scale (most used)
`--space-2` (8px) · `--space-4` (16px) · `--space-6` (24px) · `--space-8` (32px) · `--space-12` (48px)

### Radius scale
`--radius-sm` (6px) · `--radius-md` (8px) · `--radius-lg` (12px) · `--radius-xl` (16px) · `--radius-full` (pill)

### Easing curves
`--ease-out-expo` (0.16,1,0.3,1) · `--ease-spring` (0.34,1.56,0.64,1) · `--ease-in-out` (0.65,0,0.35,1)

### Duration budget
Micro: 150-300ms · Transitions: 300-500ms · Entrances: 400-800ms · Stagger gap: 50-80ms

### Shadow elevation
L0: none · L1: shadow-sm (cards) · L2: shadow-md (dropdowns) · L3: shadow-lg (modals) · L4: shadow-xl (toasts)

## Anti-Patterns (never do)

- Hardcoded hex/rgb in components → use tokens
- `margin` for layout gaps → use `gap`
- `!important` → fix cascade
- Animating layout properties → use `transform`
- Pure black/white → elevated neutrals
- Missing focus ring → always style `:focus-visible`
- Missing reduced-motion → always wrap animations
- Raw `px` for font sizes → `rem` + `clamp()`

## Quality Gate

Before shipping any component, it must pass:

- [ ] All values from tokens (zero hardcoded)
- [ ] Fluid type with `clamp()`
- [ ] 8px grid spacing
- [ ] All 5 interactive states
- [ ] Dark mode correct
- [ ] `prefers-reduced-motion` respected
- [ ] WCAG AA contrast met
- [ ] Figma spec < 2px deviation
- [ ] Works at 375px viewport
- [ ] No layout shifts (CLS < 0.1)

## Authoritative Sources

All patterns in this skill are grounded in primary/official documentation:

| Topic | Source |
|---|---|
| CSS Custom Properties, clamp(), @property | [MDN Web Docs](https://developer.mozilla.org/en-US/docs/Web/CSS) |
| Scroll-driven animations, performance | [web.dev](https://web.dev/articles/animations-guide) |
| WCAG 2.2 focus, contrast, motion | [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/) |
| Motion (Framer Motion) API | [motion.dev](https://motion.dev/docs/react) |
| GSAP ScrollTrigger | [gsap.com/docs](https://gsap.com/docs/v3/Plugins/ScrollTrigger/) |
| Material Design 3 tokens & motion | [m3.material.io](https://m3.material.io/foundations/design-tokens) |
| Style Dictionary / W3C DTCG format | [styledictionary.com](https://styledictionary.com/info/dtcg/) |
| Figma Dev Mode & Variables | [help.figma.com](https://help.figma.com/hc/en-us/articles/27882809912471) |
| Fluid type scale calculator | [utopia.fyi](https://utopia.fyi/blog/css-modular-scales/) |

See `references/sources.md` for expanded source notes and version-specific details.
