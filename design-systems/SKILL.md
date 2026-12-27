# Design Systems

> **Version:** 1.0.0 | **Updated:** 2026-04-06 | **Category:** Design Infrastructure

## When to Activate

- Building or maintaining a shared component library across pages, apps, or teams
- Creating or refactoring design tokens, theme primitives, semantic tokens, or component tokens
- Setting up Storybook, token pipelines, package boundaries, or docs for reusable UI
- Implementing light/dark mode, brand themes, white-labeling, or runtime theme switching
- Exporting tokens to web, iOS, Android, or multiple frontend stacks
- Applying dynamic brand color without rewriting component code
- Working on SKOUTEX, ExtraNinety, SuperNinety, DIAN, SerenaTech, or Piscilimp

## Core Rules (always enforce)

1. **One source of truth for design decisions.** Colors, typography, spacing, radius, shadows, motion, and z-index live in tokens, not in component files. ([Design Tokens Format Module](https://www.designtokens.org/TR/2025.10/format/), [MDN Custom Properties](https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Cascading_variables/Using_custom_properties))
2. **Keep token layers separate.** Primitive tokens hold raw values, semantic tokens express intent, and component tokens scope usage. Components consume semantic/component tokens only. Never wire primitives directly into product code.
3. **Token names must be stable and platform-agnostic.** Prefer semantic names like `color.surface.default` or `space.inline.md`, not visual names like `blue-500` in consumer-facing APIs. ([Style Dictionary Tokens](https://styledictionary.com/info/tokens/))
4. **Build for multiple outputs from the same token graph.** Generate CSS variables, JS, Android, and iOS artifacts from one canonical token set through a pipeline such as Style Dictionary. ([Style Dictionary Overview](https://styledictionary.com/getting-started/installation/), [Transforms](https://styledictionary.com/reference/hooks/transforms/), [Formats](https://styledictionary.com/reference/hooks/formats/))
5. **Themes are data, not forks.** Light/dark mode, density, and brand changes should switch token values and theme state, not duplicate component implementations. ([MDN prefers-color-scheme](https://developer.mozilla.org/en-US/docs/Web/CSS/%40media/prefers-color-scheme), [MDN color-scheme](https://developer.mozilla.org/en-US/docs/Web/CSS/color-scheme))
6. **Dynamic brand color maps into roles.** Accept one or more brand seed colors, derive semantic roles from them, and keep the role contract stable. Do not let each screen invent new brand variables. ([MDN color-mix()](https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/color-mix), [Android Developers Material 3](https://developer.android.com/develop/ui/compose/designsystems/material3))
7. **The component library is the product surface.** Every shared component needs API boundaries, documented states, versioning, and migration paths. Deprecate with adapters before breaking consumers. ([Storybook Docs](https://storybook.js.org/docs), [How to document components](https://storybook.js.org/docs/9.0/writing-docs))
8. **Control cascade and override order deliberately.** Use cascade layers and predictable theme scopes so product overrides do not silently break the system. ([MDN @layer](https://developer.mozilla.org/en-US/docs/Web/CSS/%40layer))
9. **Dark mode and system UI must stay in sync.** Declare supported color schemes, honor user preference by default, and avoid flash-of-wrong-theme on load. ([web.dev color-scheme](https://web.dev/color-scheme/), [MDN color-scheme](https://developer.mozilla.org/en-US/docs/Web/CSS/color-scheme))
10. **Cross-platform parity is part of the system.** When tokens ship to multiple platforms, document which tokens are shared, transformed, or platform-specific, and keep divergence explicit.

## System Layers

| Layer | Purpose | Example |
|---|---|---|
| Primitive | Raw values only | `color.blue.600`, `space.4`, `radius.md` |
| Semantic | Intent and usage | `color.action.primary`, `color.surface.raised` |
| Component | Component-local mapping | `button.primary.bg`, `input.border.focus` |
| Theme | Runtime selection | `light`, `dark`, `brand-acme`, `brand-serena` |

## Anti-Patterns (never do)

- Hardcoded colors or spacing inside shared components
- Shipping separate component forks for each brand
- Using visual token names as public consumer APIs
- Product apps overriding component internals with deep selectors
- Light mode complete but dark mode partial
- Brand tokens applied directly to components without semantic mapping
- Token exports generated manually instead of from a repeatable build step
- Unversioned breaking changes in the component library
- Storybook docs that drift away from shipped component behavior
- Theme state stored per component instead of at system/provider level

## File Map

| What | File | Use for |
|---|---|---|
| Token architecture | `templates/token-architecture.ts` | DTCG-style source tokens, semantic aliases, component mapping |
| Token pipeline | `templates/style-dictionary-pipeline.ts` | Cross-platform exports, transforms, formats, build flow |
| Theming system | `templates/theming-system.css` | Light/dark mode, `color-scheme`, layers, theme scopes |
| Component library patterns | `templates/component-library.tsx` | package boundaries, Storybook, versioning, deprecation |
| Dynamic brand theming | `templates/dynamic-brand-theming.ts` | Brand seed mapping, runtime brand switching, role derivation |
| Sources | `references/sources.md` | Official DTCG, MDN, web.dev, Style Dictionary, Storybook sources |
| Full example | `examples/design-system-provider.tsx` | End-to-end provider, tokens, brand switch, shared components |

## Quality Gate

Before shipping any design-system change:

- [ ] Tokens remain the single source of truth
- [ ] Primitive, semantic, and component layers are clearly separated
- [ ] Components consume semantic/component tokens only
- [ ] Pipeline can generate all required platform outputs deterministically
- [ ] Light and dark themes both work and declare supported color schemes
- [ ] Brand changes are mapped through semantic roles, not direct overrides
- [ ] Shared components have docs, states, and migration guidance
- [ ] Override order is explicit and protected by scope/layers
- [ ] Breaking changes are versioned and deprecations are documented
- [ ] Example usage in docs matches shipped code

## Authoritative Sources

| Topic | Source |
|---|---|
| DTCG token format | [Design Tokens Format Module 2025.10](https://www.designtokens.org/TR/2025.10/format/) |
| Style Dictionary overview | [Style Dictionary Overview](https://styledictionary.com/getting-started/installation/) |
| Style Dictionary tokens | [Style Dictionary Tokens](https://styledictionary.com/info/tokens/) |
| Style Dictionary transforms | [Style Dictionary Transforms](https://styledictionary.com/reference/hooks/transforms/) |
| Style Dictionary formats | [Style Dictionary Formats](https://styledictionary.com/reference/hooks/formats/) |
| CSS custom properties | [MDN Custom Properties](https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Cascading_variables/Using_custom_properties) |
| Typed custom props | [MDN @property](https://developer.mozilla.org/docs/Web/CSS/Reference/At-rules/%40property) |
| Cascade layers | [MDN @layer](https://developer.mozilla.org/en-US/docs/Web/CSS/%40layer) |
| User color preference | [MDN prefers-color-scheme](https://developer.mozilla.org/en-US/docs/Web/CSS/%40media/prefers-color-scheme) |
| UA theme support | [MDN color-scheme](https://developer.mozilla.org/en-US/docs/Web/CSS/color-scheme) |
| Color derivation | [MDN color-mix()](https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/color-mix) |
| Storybook docs | [Storybook Docs](https://storybook.js.org/docs) |
| Material dynamic color | [Android Developers Material 3](https://developer.android.com/develop/ui/compose/designsystems/material3) |

See `references/sources.md` for expanded notes and cross-platform guidance.
