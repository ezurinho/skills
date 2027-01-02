---
name: dot-Justin__teenage-engineering-ui-ux-skill
description: "Use when the user wants a visual identity inspired by teenage engineering — Swiss/Braun modernism applied to consumer hardware: proportional viewport-scaled layout, thin sans-serif type, lowercase voice, en-dashed product codes, true-black and warm-white surfaces, near-zero shadow or gradient. Trigger on phrases like \"teenage engineering style\", \"TE style\", \"OP-1 aesthetic\", \"Pocket Operator aesthetic\", \"Swiss design\", \"Braun-inspired UI\", or whenever the user references TE, OP–1, OP–XY, EP–133, TX–6, TP–7, OB–4, CM–15, or PO-* series products as a style reference. Strongly prefer over \"Swiss minimalism\" or \"neumorphism\" skills when any TE keyword is present."
---

# teenage engineering ui/ux (inspired-by, not cloned)

a design system for building sites that **feel like they belong in TE's neighborhood** without being a clone. the patterns here are transferable — proportional layout, thin type, lowercase, technical line-drawings, numbered editorial sections. the user provides their own brand mark, their own menu structure, their own micro-copy.

## what this skill teaches (the transferable DNA)

these are universal patterns you can apply to any brand:

1. **proportional viewport layout** — every dimension is `calc(fraction * 100vw)` against a baseline width. one page at 1024px reads as a perfect scaled-down of the same page at 1920px.
2. **lowercase house style** — every UI label, button, heading, microcopy written lowercase in source. only product codes are uppercase.
3. **en-dashes in product codes** — "PRODUCT–01", not "PRODUCT-01". U+2013 (–).
4. **thin font weights only** — 100 (thin) or 300 (light). never 400+.
5. **true black + warm white** — body bg is `#000` (marketing) or `#f5f5f5` (most pages). never pure white. text is `#0f0e12`, not pure black.
6. **massive whitespace** — ~60% of any above-the-fold area should be empty. instinct will say "too empty", trust the gut.
7. **technical line-art product diagrams** — annotated SVG drawings (knob labels, port numbers, pad grids, screws, vent dots) instead of marketing renders.
8. **numbered editorial sections with watermarks** — `((N))` rendered HUGE in `#e5e5e5` BEHIND the section heading, not as a small kicker.
9. **giant CTAs** — ~140px tall at 1440 viewport; "add to cart" not "BUY NOW".
10. **icon-cluster navigation** — line-art icons stacked above grouped sub-labels, brand mark at far-right. (the *pattern*, not TE's specific icons.)
11. **no shadows, no gradients, no bounce** — only one shadow exists in the system (on toasts). no spring transitions, no hover-scale, no parallax.
12. **single-radius family** — hairline (~1.5px) on buttons, ~37px on tiles, 0 or pill on everything else. there is no "rounded-md".

## what this skill DOES NOT do (and why)

| ❌ don't ship | reason | what to do instead |
|---|---|---|
| TE's hexagon logo / wordmark | it's their trademark | use the user's own brand mark or design a fresh geometric mark |
| TE's actual nav icons (pinwheel/bag/finder) | they're TE-specific assets | author your own line-art icons that match the user's product categories |
| the menu labels "store / latest / now / finder" | TE's specific information architecture | use the user's actual site sections |
| TE's Japanese manifesto block | it's TE's copyright | the user can write their own short tagline / address / quote in tiny type, or omit entirely |
| TE product names (OP–1, EP–133, etc.) as if they were the user's | obvious reasons | the user invents their own product names, also en-dashed |
| TE-specific product line drawings | locked to TE devices | draw the user's actual product, not a recognizable TE device |

if the brief reads "make me a teenage engineering site", clarify with the user whether they want a TE clone (their personal project, fan site, study) or a TE-inspired but distinct site (commercial work, portfolio, real product). default to inspired-but-distinct unless they explicitly ask for the clone path.

## read these next

1. **`assets/components.html`** — **a complete drop-in component library** rendered in a live browser-viewable gallery. open it directly. it covers: palette, typography, image placeholders, buttons (all sizes + variants), form fields, badges, swatches, tiles, watermark sections, subsection grids, spec tables, metadata strips, price blocks, marquees, toasts, keyboard chips, footers. each component has its own original CSS — copy/paste freely.
2. **`references/DESIGN.md`** — the full design system spec following Google Labs' DESIGN.md format. has the complete token reference, type scale, color palette, do/don't list.
3. **`assets/templates/icon-cluster-nav.html`** — the icon-cluster navigation PATTERN with placeholder icons and clearly-marked "swap these for your own brand" comments.
4. **`assets/templates/te-page-header.html`** — the 5-column page header pattern (product code | tagline | doctype | air | version).
5. **`assets/templates/te-watermark-section.html`** — the `((N))` watermark + numbered subsection grid.
6. **`assets/screenshots/`** — 13 captured TE pages as visual reference. study them to understand the patterns, but don't pixel-copy them.

## the canonical page archetypes

a typical TE-inspired page combines multiple archetypes in one scroll.

### archetype 0: marketing hero (dark variant)

- bg `#000`, fg `--te-white`
- 2-column grid: text left, large line-drawing of the product right
- type scale: small grey-300 eyebrow → very large display title (weight 300, letter-spacing -0.025em) → grey-300 sub paragraph → 2 CTAs (red filled + ghost white)
- emphasize a single phrase in `--te-grey-500` mid-title using `<em>` styled `font-style: normal`
- min-height ~70vh, padding `calc(var(--space-xxl) * 1.4)`

### archetype 1: guide / product page top (5-column header)

```
[icon-cluster nav]                                  [user's brand mark]
                                                                       
PRODUCT–CODE   tagline       doctype                          V.X.Y.Z
[badge]        line 2
                                                                       
                                                                       
            [technical line-drawing of the product, ~60vw, centered]   
```

5-column pattern: **product code | tagline | document-type | empty | version**. all at fs-20 except product code (fs-40+ weight 300, letter-spacing -0.025em). always en-dash.

### archetype 2: numbered guide section

`((1))` `((2))` `((3))` watermarks are giant ghost-grey numbers positioned absolutely BEHIND each heading. `#e5e5e5`, weight 300, font-size `clamp(60px, calc(.085 * 100vw), 140px)`, line-height 0.9.

below each watermark + h2, a stack of `2.1` / `2.2` sub-sections in a 3-column grid: number | heading + body | optional grey example string.

### archetype 3: store grid

4-column grid of borderless tiles. each tile is: `padding: 2vw; background: #fff; border-radius: ~37px; (no border, no shadow)`. inside each tile: a media area with `background: var(--te-grey-100); border-radius: ~29px; aspect-ratio: 4/3;` containing a 70%-width line-art product drawing, then name (fs-20 weight 100), tag (fs-15 grey-700), price (fs-30 weight 300).

### archetype 4: editorial / dark manifesto

bg `--te-black`, fg `--te-white` / `--te-grey-300`. 2-column grid: left = `((kicker))` + big title; right = paragraph body. placed near bottom before footer.

### archetype 5: marquee strip

1px borders top + bottom, 24s linear infinite translateX(-50%) animation, pauses on hover. pipe-separated items with `border-right: 1px solid grey-300`. duplicate items twice for seamless loop. honor `prefers-reduced-motion: reduce`.

### archetype 6: spec table

simple 2-column grid: `1fr 2fr`. left has a single h2 title. right is a table with `th` in grey-700, hairline `border-bottom` between rows.

### archetype 7: dark footer

bg `--te-black`, fg `--te-grey-300`. 4 columns: brand + 3 link groups. links arranged vertically with hairline `border-bottom: 1px solid #272727` between each. tall and breathy (10%+ viewport height).

## starter token set

drop into your `:root` for 90% of the look. Inter substitutes for TE's licensed Univers Next Pro.

```css
:root {
  --te-white: #f5f5f5;
  --te-black: #0f0e12;
  --te-grey-100: #e5e5e5;
  --te-grey-200: #ccc;
  --te-grey-300: #b2b2b2;
  --te-grey-500: #a1a7af;
  --te-grey-700: #7f7f7f;
  --te-grey-900: #4d4d4d;
  --te-grey-1000: #272727;
  --te-orange: #f05a24;  /* postage-stamp accent only */
  --error: #c0262c;       /* primary CTA bg */

  /* type — Inter substitutes for licensed Univers Next Pro */
  --te-20: 'Inter', sans-serif;
  --te-40: 'Inter', sans-serif;

  --fs-10: clamp(11px, calc(.00918 * 100vw), 16px);
  --fs-15: clamp(13px, calc(.01327 * 100vw), 20px);
  --fs-20: clamp(17px, calc(.01837 * 100vw), 28px);
  --fs-30: clamp(26px, calc(.02755 * 100vw), 44px);
  --fs-40: clamp(34px, calc(.03673 * 100vw), 60px);
  --fs-hero: clamp(48px, calc(.07142 * 100vw), 120px);

  --space-sm: calc(.0102 * 100vw);
  --space-md: calc(.0153 * 100vw);
  --space-lg: calc(.0229 * 100vw);
  --space-xl: calc(.0459 * 100vw);
  --space-xxl: calc(.0918 * 100vw);

  --r-hair: 1.5px;          /* buttons */
  --r-md: 29px;             /* inputs */
  --r-lg: 37px;             /* tiles */
}

body {
  margin: 0;
  background: var(--te-white);
  color: var(--te-black);
  font-family: var(--te-20);
  font-weight: 100;
  font-size: var(--fs-20);
  line-height: 1.18;
  letter-spacing: -0.004em;
  word-break: keep-all;
  font-variant-numeric: tabular-nums;
}
```

## product photography: use placeholders, not AI-generated diagrams

teenage engineering's technical product line drawings are made by professional illustrators. **do not try to AI-generate them.** the result reads as uncanny: knobs slightly off-axis, port labels nudged, screws floating, fader handles the wrong proportion. it makes the whole page feel "approximated" rather than "engineered" — the exact opposite of the TE feel.

instead:

### preferred: image placeholders during prototyping

use the `.te-img-placeholder` component from `assets/components.html`:

```html
<div class="te-img-placeholder">
  <div class="te-img-placeholder__label">SP–1 product photo</div>
  <div class="te-img-placeholder__hint">1600 × 960</div>
</div>
```

```css
.te-img-placeholder {
  position: relative;
  background: var(--te-grey-100);     /* warm grey, matches tile media areas */
  border-radius: var(--r-md);
  aspect-ratio: 4 / 3;                /* or 1/1, 16/9, 3/4 */
  display: grid;
  place-items: center;
  color: var(--te-grey-700);
  font-size: var(--fs-10);
  text-align: center;
}
.te-img-placeholder__label { padding: 12px 16px; max-width: 16em; line-height: 1.4; }
.te-img-placeholder__hint { position: absolute; bottom: 8px; right: 12px; font-family: monospace; font-size: 9px; opacity: 0.7; }
```

variants: square (`aspect-ratio: 1/1`), wide (`16/9`), portrait (`3/4`), crosshatch (subtle diagonal pattern overlay), dark (black bg for marketing hero).

### production: real photography or commissioned illustration

for actual launch:
- **commission a photographer** to shoot the product on a `#f5f5f5` warm-white seamless or true black background, with a soft shadow directly underneath. this is the TE house style — single product, levitating, no styling.
- **or commission an illustrator** for technical line drawings if the brand needs that schematic look. don't fake it.
- **or shoot it yourself** with a phone in good window light against white paper. honestly even that looks better than AI svg.

if the brief is "design a website" and you don't have real images yet, leave the placeholders. they read as honest "WIP" markers, not as a finished product. when the photos arrive, drop them in with `<img>` inside the same media slot — the geometry stays the same.

### when AI-generated svg IS acceptable

- icons, glyphs, geometric brand marks — anything that doesn't try to look like a real photo of a real object
- abstract diagrams of CONCEPTS (a flow chart, a signal path, a layer diagram)
- decorative elements where the "off-ness" reads as charm

it's specifically photoreal-or-schematic-of-a-real-product where AI svg fails.

## voice / microcopy bank

style-only — adapt content to the user's actual product, don't copy verbatim:

- "8-track sampler. battery + USB-C. v.X.X.X"
- "notice. read this first."
- "install only new batteries of the same type."
- "check that the following items are included when you open the box"
- "JUMP directly to \"get started\""
- "designed and engineered in [your city]"
- "please enjoy [your product category] in a new way."

### voice rules

- **lowercase** everything authored, in source (not `text-transform: uppercase`)
- **en-dash** in product codes (–, U+2013)
- **lowercase v + dot** in version strings (v.0.4.0)
- **telegraphic** — declarative, short sentences, no marketing superlatives
- **no exclamation points** unless absolutely warranted
- title tag: `<title>lowercase product - studio name</title>`

## things that look like TE but aren't TE

these are the patterns you should *invent* for the user's brand, not copy from TE:

- **the brand mark / logo**: TE uses a hexagon-with-spokes. you should design something else for the user. simple geometric forms work — a monogram in a circle, a sans-serif initial inside a square, a custom glyph. test it at 60×60px.
- **the navigation icons**: TE has a specific 4-cluster set (pinwheel / bag-door / square / funnel+disc). you should draw your own icons that match the user's actual information architecture. follow the line-art convention: 1px stroke on a 24-grid, currentColor, no fill.
- **the manifesto text block**: TE has 4-5 lines of small Japanese text in the nav. the user can write their own tagline (your studio's mission, your city, a quote), or omit the block entirely.
- **product line drawings**: every diagram is the user's actual product. don't draw an OP–1 silhouette unless this is literally a TE fan project.
- **product names**: invent product codes that fit the user's brand. "EP–133" is theirs. yours might be "SP–1", "AT–24", "BL–07" — whatever fits.

## responsible cloning vs inspiration

if the user wants a literal TE clone for personal study / hobby — that's fine, but flag it as such. for any commercial work, portfolio, real product, or anything that will be public-facing, default to inspired-but-distinct.

red flags that mean "you're cloning, not inspiring":
- including TE's wordmark or hex logo verbatim
- using TE's exact menu labels ("store / latest / now / finder")
- using TE product codes (OP–1, EP–133, etc.) as if they were the user's
- copying the Japanese manifesto verbatim
- drawing a recognizable TE device as the product hero

## anti-patterns the model has learned from past iterations

10 specific mistakes the model has made before, codified so they don't repeat:

1. ❌ horizontal text nav `<ul><li>products</li>...</ul>` — replace with the icon-cluster pattern in `assets/templates/icon-cluster-nav.html`
2. ❌ generic product placeholder rectangles — replace with annotated line drawings (see checklist above)
3. ❌ small `((N))` as a section kicker — make it a giant absolutely-positioned watermark BEHIND the heading
4. ❌ adding borders to tiles — tiles are bg + radius only
5. ❌ medium whitespace — TE pages have MASSIVE air; use `--space-xxl` between sections
6. ❌ "BUY NOW" or "ADD TO CART" in caps — always lowercase
7. ❌ rounded-md card corners (~8px) — TE tiles use ~37px radius; there is no medium rounding
8. ❌ version inconsistency — pick `V.X.Y.Z` for the page header, `v.X.Y.Z` for body / changelog — don't mix
9. ❌ AI-generated svg technical product drawings — use image placeholders instead, swap in real photos at launch
10. ❌ shipping TE's actual logo or menu labels — author your own

## workflow

1. **clarify "inspired" vs "cloned"** — if the user is doing personal study / hobby, full-clone path is OK. otherwise inspired-but-distinct.
2. **read `references/DESIGN.md`** for the full system.
3. **identify page archetypes** present in the build (marketing / guide / store / editorial / specs / buy / footer).
4. **start from the starter tokens** in `:root`.
5. **build the icon-cluster nav** from `assets/templates/icon-cluster-nav.html` with the user's actual icons + labels + brand mark.
6. **drop in `.te-img-placeholder` slots** wherever a product photo would go. do NOT generate svg technical drawings. wait for real photography or commissioned illustration.
7. **fill the page with massive whitespace** — your gut will say "too empty"; trust the gut.
8. **use `((N))` watermarks** for editorial sections, not as inline labels.
9. **honor the do/don't list** in `references/DESIGN.md`.
10. **screenshot at 1440 and squint** — does it feel like it belongs in TE's neighborhood without being a knockoff?

read `references/DESIGN.md` and the templates in `assets/templates/`. then build something that nods to TE without being them.
