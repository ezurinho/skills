# Accessibility (A11y)

> **Version:** 1.0.0 | **Updated:** 2026-04-06 | **Category:** UX Quality

## When to Activate

- Building any UI component, page, form, modal, menu, tabset, accordion, or navigation flow
- Designing or reviewing semantic HTML, ARIA, keyboard interactions, focus management, or screen reader behavior
- Working on colour systems, text styles, interactive states, or contrast-sensitive UI
- Implementing signup, login, checkout, onboarding, or multi-step forms that must meet WCAG 2.2
- Auditing an interface for accessibility regressions before release
- Working on SKOUTEX, ExtraNinety, SuperNinety, DIAN, SerenaTech, or Piscilimp

## Core Rules (always enforce)

1. **Accessibility is a release requirement.** Treat WCAG 2.2 AA as the baseline for shipped UI, not a later enhancement. Broken keyboard or screen reader access is a real bug. ([WCAG 2.2](https://www.w3.org/TR/WCAG22/))
2. **Use semantic HTML first.** Reach for `<button>`, `<a href>`, `<nav>`, `<main>`, `<dialog>`, `<fieldset>`, `<table>`, and heading elements before adding ARIA. Native semantics are the fastest path to compatibility. ([MDN: HTML and accessibility](https://developer.mozilla.org/en-US/docs/Learn/Accessibility/HTML), [WAI Page Regions](https://www.w3.org/WAI/tutorials/page-structure/regions/))
3. **All functionality must work with a keyboard.** No click-only interactions, no keyboard traps, no positive `tabindex`, and the DOM order must match the visual order. Focus must stay visible and not be hidden by sticky UI. ([MDN: Keyboard widgets](https://developer.mozilla.org/en-US/docs/Web/Accessibility/Guides/Keyboard-navigable_JavaScript_widgets), [web.dev Focus](https://web.dev/learn/html/focus), [WAI Focus Not Obscured](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum))
4. **Every control needs an accessible name.** Inputs, buttons, icon-only controls, dialogs, landmarks, and iframes need labels or names that assistive tech can announce. Placeholders are not labels. ([MDN: Text labels and names](https://developer.mozilla.org/en-US/docs/Web/Accessibility/Guides/Understanding_WCAG/Text_labels_and_names), [WAI Labels](https://www.w3.org/WAI/tutorials/forms/labels/))
5. **ARIA enhances semantics; it does not replace behavior.** If you build a custom widget, you own its keyboard support, focus movement, name/role/state mapping, and announcements. Prefer native elements whenever possible. ([MDN: ARIA](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA), [APG Patterns](https://www.w3.org/WAI/ARIA/apg/patterns/))
6. **Forms must expose instructions, errors, and status changes.** Use labels, `aria-describedby`, fieldset/legend, inline errors, and an error summary or status message when submission fails. Preserve entered data whenever possible. ([WAI Form Instructions](https://www.w3.org/WAI/tutorials/forms/instructions/), [WAI User Notification](https://www.w3.org/WAI/tutorials/forms/notifications/), [WAI Redundant Entry](https://www.w3.org/WAI/WCAG22/Understanding/redundant-entry.html))
7. **Dynamic updates must be announced intentionally.** Use `aria-live`, `role="status"`, or `role="alert"` for async success/error states and background updates. Do not move focus unless the workflow truly requires it. ([MDN: aria-live](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Attributes/aria-live))
8. **Contrast and cues must be perceivable.** Body text needs 4.5:1, large text 3:1, and UI components/focus indicators 3:1 against adjacent colors. Never rely on colour alone to signal state. ([WCAG 2.2 Contrast Minimum](https://www.w3.org/TR/WCAG22/#contrast-minimum), [WAI Non-text Contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast?level=0), [WAI Use of Color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color))
9. **Meet the key WCAG 2.2 interaction updates.** Provide single-pointer alternatives to drag interactions, minimum 24x24 target sizes or spacing, and authentication flows that do not force memory tests or block paste/password managers. ([WAI Dragging Movements](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements), [WAI Target Size Minimum](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum), [WAI Accessible Authentication](https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-minimum))
10. **Test with real navigation modes.** Ship only after keyboard traversal, zoom/reflow, and a screen reader smoke check pass. Automated checks help, but they do not prove accessibility on their own. ([web.dev Learn Accessibility](https://web.dev/learn/accessibility))

## WCAG 2.2 AA Quick Focus

| Area | Baseline |
|---|---|
| Semantics & structure | Landmarks, headings, labels, relationships are programmatically clear |
| Keyboard & focus | All controls operable by keyboard, visible focus, logical order, no traps |
| Forms & feedback | Labels, instructions, errors, status messages, preserved user input |
| Contrast & cues | 4.5:1 text, 3:1 large text and UI indicators, no colour-only meaning |
| New 2.2 interactions | 24x24 targets or spacing, drag alternative, accessible auth, redundant-entry reduction |

## Anti-Patterns (never do)

- Clickable `div` or `span` instead of `<button>` / `<a href>`
- `tabindex` greater than `0`
- Removing focus outlines without an accessible replacement
- Placeholder text used as the only label
- Icon-only buttons without an accessible name
- `aria-hidden="true"` on focusable content
- ARIA roles added to native controls without need
- Dialogs that do not trap focus and restore it on close
- Colour alone indicating errors, selection, or required fields
- Reordering content visually so keyboard order no longer makes sense
- Blocking paste or password managers in auth fields

## File Map

| What | File | Use for |
|---|---|---|
| Semantic HTML foundations | `templates/semantic-html.tsx` | Landmarks, headings, buttons vs links, forms, tables, images |
| ARIA widget patterns | `templates/aria-patterns.tsx` | Dialog, tabs, accordion, menu button, state/role wiring |
| Keyboard navigation & focus | `templates/keyboard-navigation.ts` | Roving tabindex, focus trap, restore focus, focus-visible, order |
| Screen reader compatibility | `templates/screen-reader-compatibility.tsx` | Labels, descriptions, live regions, error summaries, visually hidden text |
| Colour contrast system | `templates/colour-contrast.css` | Accessible tokens, focus rings, links, states, high-contrast adaptations |
| Sources | `references/sources.md` | Official W3C, MDN, and web.dev references |
| Full example | `examples/accessible-settings-page.tsx` | Accessible page shell, form flow, tabs, dialog, live status |

## Quality Gate

Before shipping any interface:

- [ ] Semantic landmarks and heading hierarchy are correct
- [ ] Buttons trigger actions; links navigate
- [ ] Every interactive element is reachable and usable by keyboard
- [ ] No positive `tabindex`; focus order matches the visual order
- [ ] Focus is visible and not fully obscured by sticky UI or overlays
- [ ] Every form control and icon-only action has an accessible name
- [ ] Instructions, errors, and status changes are announced accessibly
- [ ] No ARIA misuse; no focusable `aria-hidden` elements
- [ ] Text and UI indicators meet contrast requirements
- [ ] Colour is not the only way to convey meaning
- [ ] Targets meet 24x24 minimum or spacing exception where required
- [ ] Drag interactions have a simpler pointer alternative
- [ ] Authentication allows paste/password managers and avoids memory-only tests
- [ ] Keyboard, zoom/reflow, and screen reader smoke checks pass

## Authoritative Sources

| Topic | Source |
|---|---|
| WCAG 2.2 Recommendation | [W3C: WCAG 2.2](https://www.w3.org/TR/WCAG22/) |
| Quick reference | [WAI: How to Meet WCAG 2.2](https://www.w3.org/WAI/WCAG22/quickref/) |
| ARIA patterns | [WAI-ARIA APG Patterns](https://www.w3.org/WAI/ARIA/apg/patterns/) |
| Semantic HTML | [MDN: HTML and accessibility](https://developer.mozilla.org/en-US/docs/Learn/Accessibility/HTML) |
| Keyboard widgets | [MDN: Keyboard-navigable widgets](https://developer.mozilla.org/en-US/docs/Web/Accessibility/Guides/Keyboard-navigable_JavaScript_widgets) |
| Labels and names | [MDN: Text labels and names](https://developer.mozilla.org/en-US/docs/Web/Accessibility/Guides/Understanding_WCAG/Text_labels_and_names) |
| Live regions | [MDN: aria-live](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Attributes/aria-live) |
| Regions & headings | [WAI Page Structure Tutorial](https://www.w3.org/WAI/tutorials/page-structure/) |
| Forms | [WAI Forms Tutorial](https://www.w3.org/WAI/tutorials/forms/) |
| Learn Accessibility | [web.dev Learn Accessibility](https://web.dev/learn/accessibility) |
| ARIA and HTML | [web.dev ARIA and HTML](https://web.dev/learn/accessibility/aria-html) |
| Focus | [web.dev Focus](https://web.dev/learn/html/focus) |

See `references/sources.md` for expanded WCAG 2.2 notes and pattern links.
