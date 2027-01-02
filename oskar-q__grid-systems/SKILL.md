---
name: oskar-q__grid-systems
description: Apply Müller-Brockmann grid-systems discipline to UI, typography, and layout decisions — column structures, modular grids, baseline grids, measure, proportional type scales, image integration, information design, and mathematical spacing. Use when designing or reviewing page layout, choosing a column / track structure, setting up vertical rhythm, picking type sizes and leading, aligning components across a surface, designing for a corporate identity system, laying out tables / data / diagrams, or when the user mentions grid systems, Müller-Brockmann, Swiss design, baseline grid, column widths, measure, vertical rhythm, typographic hierarchy, or feels the layout is "off" / "not settling" / "lacking order".
---

# Grid Systems

A working skill distilled from Josef Müller-Brockmann's *Grid Systems in Graphic Design* (1981). It covers every topic the book treats — philosophy, typography, grid construction, page proportions, images, information design, media-specific applications, corporate identity, and the working method.

**The skill is principle-first by design.** Every recommendation traces back to one of the sixteen principles indexed below. Specific numbers (pixels, ratios, columns) appear throughout as *applications* of the principles, not as the principles themselves — so the same rules adapt to print, screen, mobile, poster, exhibition, environmental signage, identity systems, and any future medium where arranged information meets a looking eye.

When designing: use the principles as a checklist. When reviewing: use them as a diagnostic — "which principle is this violating?" When adapting to a new medium: start from the principles, derive the specifics.

---

## Principles Index

1. **The grid is a tool for order, not a style.** Discipline, not decoration. (§0)
2. **The task and content determine the grid; the grid doesn't determine them.** Name the user's task first (what are they trying to do on this surface?), list the content it requires, *only then* design the grid. Surfaces built grid-first read as template-driven; surfaces built task-first read as considered. (§0, §10, §0.5)
3. **The measure is the root of every other decision.** The width of one column of body text sets the system. (§2, §3)
4. **One grid per surface — derive sub-layouts by span.** Never introduce a second grid on the same page. (§3)
5. **Every vertical measurement is a multiple of a single baseline unit.** The baseline is the atom of the system. (§3)
6. **Type sizes derive from one progression, not picked individually.** Arithmetic or geometric; trimmed to what's used. (§2)
7. **Leading scales inversely with type size, directly with measure.** Small text wants loose leading; wide measure wants more leading. (§2)
8. **White space is active compositional material, not leftover space.** The "inactive field" paces reading and names hierarchy. (§4)
9. **Every element aligns to the grid on at least one axis.** Near-alignment reads as unease; full alignment reads as intention. (§5)
10. **Hierarchy is communicated by position and size before weight and color.** Strongest tool first; weakest last. (§6)
11. **Images and data snap to modules; captions align to image, not body.** Whole-unit cropping, not "nearly four columns wide." (§7, §8)
12. **Proportional relationships outperform arbitrary measurements.** Simple ratios (√2, φ, 1:2, 3:4, 2:3) over picked numbers. (§1, §2, §4)
13. **Responsive adaptation = grid transformation, not element resizing.** Breakpoints exist where the measure breaks. (§11)
14. **Break the grid deliberately and boldly, or not at all.** Big breaks read as decisions; small breaks read as mistakes. (§15)
15. **The grid is invisible in the output.** A well-applied grid is felt, not seen. (§0, §14)
16. **The system is the unit of leverage, not the page.** One grid across all surfaces of a brand / product / publication. (§9, §10)

---

## 0.5 Starting Points by Use Case

> **Purpose.** For common tasks, the agent shouldn't re-derive a grid from first principles each time. Use the canonical starts below, then tune to the specific content. These are *defaults*, not laws — if the content requires deviation, deviate (but note what's being deviated and why).

**Reading the tables:** each row gives a pre-solved starting grid for that task. "Tune for:" lists what to adjust when the task's specifics diverge. "Primary principles:" lists which principles do the heavy lifting — if the design feels off, check those first.

### Landing page / marketing site

| Decision | Starting value |
|----------|----------------|
| Canvas | Max 1280–1440 px. Section padding 96–128 px desktop / 48–64 px mobile. |
| Grid | 12 col, 32 px gutter desktop; 4 col, 16 px gutter mobile. |
| Baseline | 8 px. |
| Type scale | Geometric 1.333 (body 16 → 21 → 28 → 37 → 49 → 65 px). |
| Body leading | 1.5 (24 px). Display 1.1. |
| Hierarchy | Position + size dominate. Color accent sparingly. Single hero per scroll-section. |

- **Primary principles:** 3 (measure), 6 (type progression), 8 (white space as weight), 10 (hierarchy by position/size).
- **Tune for:** denser content → drop to 1.2 ratio. More editorial voice → 1.414 ratio.

### Product UI / SaaS app

| Decision | Starting value |
|----------|----------------|
| Canvas | Variable; content area is 12-col inside a navigation shell. |
| Grid | 12 col, 24 px gutter. Sidebar + content commonly 3:9 or 2:10. |
| Baseline | 8 px (or 4 px for dense UI). |
| Type scale | Geometric 1.2 or 1.25 (body 14 → 16 → 20 → 24 → 32 → 40 px). |
| Body leading | 1.5. H1–H2 1.2–1.25. |
| Hierarchy | Restrained — size jumps are small; emphasis via weight + color used sparingly. |

- **Primary principles:** 4 (one grid), 5 (baseline), 9 (alignment), 10 (hierarchy), 16 (system-wide).
- **Tune for:** external marketing → bump to 1.333 ratio. Admin/internal → drop to 1.2 and use arithmetic-like progression.

### Dashboard / data-dense UI

| Decision | Starting value |
|----------|----------------|
| Canvas | Full viewport minus chrome. |
| Grid | 12 col, 16–24 px gutter. Modular rows: 40 or 48 px (5–6 × baseline). |
| Baseline | 4 or 8 px. |
| Type scale | Arithmetic (`10, 12, 14, 16, 18, 20, 24, 28`) — steady rhythm, few distractions. |
| Body leading | 1.4–1.5 (tight enough for density, loose enough to scan). |
| Scanning measure | Column text 30–45 ch (scanning), not 60 ch (reading). |
| Hierarchy | Minimal — one primary (current view), one secondary (key metrics), rest is tertiary / chrome. |

- **Primary principles:** 4 (one grid), 5 (baseline), 8 (tables honor density), 11 (data snaps to modules).
- **Tune for:** highly dense (trading / monitoring) → 20-col sub-grid, arithmetic scale, 4 px baseline. Light dashboards (3–6 widgets) → drop to 4-col, use card treatment.

### Article / long-form reading

| Decision | Starting value |
|----------|----------------|
| Canvas | Single column, 640–720 px wide, centered. |
| Grid | 1 col for body. Optional 2-col (8:4) when TOC or callouts exist. |
| Baseline | 8 px. |
| Type scale | Modest — body 18–20 px; H1 32–40, H2 24–28, H3 20–22. Geometric 1.25 or arithmetic. |
| Body leading | 1.6 (wider measure, literary feel). |
| Reading measure | 60–70 ch (the reader settles into reading; this is the one surface that benefits from a wider column). |
| Hierarchy | Chronological — hierarchy flows naturally from headings. Avoid emphasis bloat mid-body. |

- **Primary principles:** 3 (measure), 7 (leading inverse to size, directly to measure), 8 (generous margins), 15 (grid invisible).
- **Tune for:** very long articles → add a progress-bar or sidebar TOC. Image-heavy editorial → 12-col for images, 1-col for body in the middle 8 cols.

### Mobile app / native UI

| Decision | Starting value |
|----------|----------------|
| Canvas | Viewport width, treat like portrait page (9:16 or similar). |
| Grid | 4 col, 16 px gutter. Edge margins 16–20 px. |
| Baseline | 4 or 8 px. |
| Type scale | Geometric 1.2 (body 16 → 19 → 23 → 28 → 34 → 41). iOS / Android platform scales are close to this. |
| Body leading | 1.4–1.5. |
| Tap targets | 44 px minimum (iOS) / 48 dp (Android). This breaks baseline — use baseline for *spacing around* targets, not the target itself. |

- **Primary principles:** 3 (measure — one-column reading), 5 (baseline for spacing), 11 (cards snap to modules), 13 (responsive = grid transformation).
- **Tune for:** tablet/foldable layouts → 6–8 col. Watch UI → radial grid, 1-col core. VR/AR → see §17.

### Email / newsletter

| Decision | Starting value |
|----------|----------------|
| Canvas | 600 px wide, centered. (Historical constraint — most email clients cap render width around 600–640.) |
| Grid | 1 or 2 col. Button rows can be 2 or 3 equal. |
| Baseline | 8 px (via inline `line-height`). |
| Type scale | Conservative — geometric 1.2 or stepped (14, 16, 20, 24). Limited web-font fallbacks. |
| Body leading | 1.5. |

- **Primary principles:** 3 (measure, constrained), 15 (invisible — emails read as letters, not layouts), 13 (must degrade gracefully to plain-text and mobile).
- **Tune for:** dense newsletters → 2-col with clear section breaks. Transactional → 1-col, large tap targets.

### Modal / dialog / form

| Decision | Starting value |
|----------|----------------|
| Canvas | Inset from viewport; content width 400–560 px typical. |
| Grid | 1 col at small sizes; 2 col for side-by-side fields on wide modals. |
| Baseline | 4 or 8 px. |
| Type scale | Matches parent product UI. |
| Body leading | Same as product UI. |
| Spacing | Internal padding 24–32 px. Label-to-input 8 px. Between field groups 16–24 px. Actions separated from content by a larger gap (32–40 px). |

- **Primary principles:** 4 (one grid — match parent surface), 8 (grouping via spacing), 9 (labels and inputs align on left edge), 10 (destructive action isolated on hierarchy).
- **Tune for:** wizards / multi-step → compress vertical rhythm, stronger progress indicator. Confirmation dialogs → tighter spacing, button emphasis.

### Print book / editorial (physical)

| Decision | Starting value |
|----------|----------------|
| Canvas | A5 or trade-paperback (roughly 1:1.4–1.5). Book-style margins: outer > inner, bottom > top. |
| Grid | 1 col (narrow format) or 2 col (wide format). |
| Baseline | 12 pt (body leading). |
| Type scale | Arithmetic (9, 10, 10.5, 11, 12, 14, 18, 24 pt). |
| Body leading | 14 pt for 10.5 pt body (ratio 1.33). |
| Reading measure | 65–75 characters. |

- **Primary principles:** 3 (measure — book reading is slower, wider), 7 (leading on longer measure), 8 (classic margin ratios), 10 (running heads as tertiary chrome).
- **Tune for:** reference books → 2-col + wide index. Children's / picture books → grid is about image-text marriage, not density.

### Poster / hero graphic

| Decision | Starting value |
|----------|----------------|
| Canvas | Proportion matters — A2, A1, or 16:9 for digital. |
| Grid | 6 col (aggressive asymmetry) or 1 wide content field + 1 narrow data field. |
| Baseline | 1–4 cm depending on poster size and viewing distance. |
| Type scale | Dramatic — geometric 1.618 (golden) or 2.0 (octave). Display 3–10× body. |
| Hierarchy | One dominant element (60–80% of canvas). Secondary info tertiary. |

- **Primary principles:** 1 (canvas proportion), 10 (one thing dominates), 14 (bold asymmetry is the grid break), 15 (grid invisible but present).
- **Tune for:** events → date/time/venue in consistent tertiary field. Informational posters → drop to 3-col arithmetic.

### Design system / brand guidelines

| Decision | Starting value |
|----------|----------------|
| Canvas | Every surface the brand lives on — define per-surface grids, not one grid. |
| Grid | One *system* of grids: web 12-col, email 2-col, social 1:1 square, signage variable. All derive from one spacing + type scale. |
| Baseline | One base unit that translates across media (e.g., 8 px web, 2 mm print, 4 cm signage — all represent "one unit of rhythm"). |
| Type scale | Shared type scale; may adapt sizes per surface but ratios preserved. |
| Color | A tonal scale (50 / 100 / … / 900) so contrast ratios are predictable. Semantic tokens ride on top (success, warning, destructive). |

- **Primary principles:** 16 (system, not page), 12 (ratios preserved across surfaces), 13 (surface-transform rules documented), all others inherited.
- **Tune for:** product + marketing (common case) → two tightly coupled sub-systems. Corporate identity (broad) → four or five sub-systems, documented quiet zones per surface.

---

## 0. Philosophy — Why Grids Exist

> Principles 1, 2, 15.

> "The grid system is an expression of a certain mental attitude... the will to systematize, to clarify, the quest for the pertinent, the essential, the concentration on cause and effect, the urge to objectivity."
> — Müller-Brockmann

### Four commitments a grid makes visible

1. **Order** — the reader reads structure before content. Regularity signals competence.
2. **Economy** — constrained decisions. Faster to make, cheaper to repeat across a system.
3. **Clarity** — every element has a defensible position. No arbitrary choices.
4. **Universality** — the same framework serves different content without redesign.

### Four things the grid is *not*

- **Not a style.** "Swiss design" looks a certain way; grid systems don't require that look. You can build ornate, playful, or brutalist work on a rigorous grid.
- **Not a cage.** The grid constrains *structural* decisions so you can spend creativity on content. It doesn't decide emphasis, mood, or voice.
- **Not visible.** A well-applied grid is felt, not seen. Published work should not show column lines or module borders.
- **Not a guarantee.** Müller-Brockmann is explicit: a grid "permits a number of possible uses." It won't make a thoughtless design good; it can only make a thoughtful one efficient.

### When to use a grid

Always, once the surface holds more than one element. The question is not "should I use a grid?" but "what kind — how many columns, what proportions, what rhythm?" A one-paragraph standalone poster is the rare exception.

### The causal chain

The grid is an output, not an input. The decisions that determine it happen upstream:

```
Task (what is the user doing?)
  ↓  determines
Content (what information must the surface carry?)
  ↓  determines
Measure, column count, density, hierarchy
  ↓  determine
Grid + typography + spacing
  ↓  determine
Layout
```

**The skill's failure mode is grid-first design** — picking a 12-column grid because "that's what we use" and then stuffing content in. The grid ends up dictating what fits, rather than serving what's needed. The working method in §10 runs the chain in the correct direction; the use-case starts in §0.5 are pre-solved for tasks, not pre-solved for grids.

**Diagnostic**: if you're unable to answer "what is the user trying to do here?" in one sentence, you can't pick the grid yet. Go back to task analysis.

---

## 1. Surface Proportions

> Principle 12: **Proportional relationships outperform arbitrary measurements.**

Grid work starts with the proportions of the surface — page, screen, canvas, poster, sign, card. Before placing anything, decide the aspect ratio. Proportional canvases (derived from a ratio) read as settled; arbitrary canvases (picked numbers) feel approximate.

### Classic ratios

- **DIN / ISO A-series** (A4, A5, A3): `1 : √2 ≈ 1 : 1.414`. Folds in half to the next size, preserving proportion. The most rational paper system; everything in Europe.
- **Golden ratio** (φ): `1 : 1.618`. Naturally pleasing; used historically for book pages.
- **US Letter**: `8.5 : 11 ≈ 1 : 1.294`. Pragmatic, not proportional; MB would consider it a compromise.
- **Square (1 : 1)**: formal, centered; used for covers, posters, record sleeves.
- **Cinema wide (16 : 9 ≈ 1 : 1.778)**: the de facto screen ratio now. MB would have grouped this with dramatic / spectacular proportions (compare to 2 : 3 for books).

### On screens

- **Desktop viewport** is a variable ratio but usually ≈ `16 : 9` or `16 : 10`.
- **Mobile viewport** is closer to **9 : 16** — taller than wide; treat it like a portrait page.
- **The content canvas inside your layout** (the max-width wrapper) is your actual page format. Pick its width deliberately — `1200px`, `1280px`, `1440px` are common, each implying different comfortable column counts.
- **Proportional canvas**: a canvas sized at a ratio (e.g., `max-width: calc(var(--base) * 1.414)` for DIN-like proportions) feels more settled than an arbitrary `1140px`.

### Practice

Pick the canvas before the content. If you find yourself resizing the canvas to fit content, the content's shape is dictating the layout — reverse it.

---

## 2. Typography — The Root of Every Grid Decision

> Principles 3, 6, 7, 12.

MB devotes roughly a third of the book to typography before discussing grids. The grid's job is to support the text; the text's proportions determine the grid. *Measure* is the root principle — once you know the width of one column of body text at the intended reading size, every other dimension of the system can be derived.

### Type selection

- **Use one, two, or at most three type families on a single surface.** Each family earns its place by function (body, display, code/caption).
- **Sans-serif for screens** by default; the strokes that serifs use to guide the eye along a line were an adaptation to ink-on-paper, and modern screens don't need them the same way. That said, serif body type at comfortable size on a quality display (e.g., Georgia, Charter, Lora) reads beautifully and feels distinct — don't write it off.
- **Display and body from the same family, weights apart.** A Regular + Bold + Light palette from one family typically beats a sans/serif mix for anything that isn't deliberately editorial.
- **Monospace only for code and data** — never for body.

### Legibility fundamentals

- **Measure** (line length) depends on the reader's task. The "45–75 characters" rule is for *continuous reading*; not every text is read continuously.

| Task | Measure | Example |
|------|---------|---------|
| **Reading measure** — continuous prose | 45–75 ch, optimum ≈ 60 (7–10 words) | Article body, book page, email body, long-form docs. |
| **Scanning measure** — skimming for a specific item | 30–45 ch | Newspaper column, TOC, sidebar list, dashboard data column, timetable row. |
| **Display measure** — one line at a time | 15–30 ch | Headlines, pull quotes, poster titles, app section headers. |

Confusion between these is the source of most "the columns are too narrow" or "why are newspaper columns so thin?" complaints — they're not reading measure, they're scanning measure. Choose the right one for the task before deciding whether the column is narrow or wide.
- **Leading** (line-height): 1.4–1.6× font size for body at normal measure. Looser for wider measure (≥ 65 chars), tighter for narrower. Inversely scaled for display type (1.0–1.2×).
- **Tracking** (letter-spacing): default is usually right for body. Small caps and display at large sizes want ≈ +20–40 units of positive tracking. Uppercase body text almost always wants positive tracking.
- **Hyphenation and rag**: don't let justified text create "rivers" of white. On web, favor ragged-right (`text-align: left`) unless you can control hyphenation well (`hyphens: auto` is a partial fix, not perfect).
- **Widows and orphans**: avoid a final line with one word (widow) or a single line of a paragraph alone at page top/bottom (orphan). `orphans` and `widows` CSS properties exist but are poorly supported — manual copy adjustment still wins.

### The type scale

Don't pick sizes individually. Pick a **progression** and derive every size from it.

#### Arithmetic progression (MB's preference)

Constant *difference* between sizes: `10, 12, 14, 16, 18, 20, 24, 28, 36, 48, 64`.

- Predictable, settled, typographic feel.
- Fits baseline-grid math easily.
- Good for dense information surfaces (documents, dashboards, admin UI).

#### Geometric progression (modular scale)

Constant *ratio* between sizes: `16 × 1.25 = 20 → 25 → 31.25 → 39.06…`.

- Common ratios: **1.125** (major second), **1.2** (minor third), **1.25** (major third), **1.333** (perfect fourth), **1.414** (augmented fourth / √2), **1.618** (golden ratio).
- Gentler ratios (1.125–1.2) read as UI polish. Bolder ratios (1.333+) read as editorial drama.
- Use for surfaces with a clear hierarchy (marketing, editorial, landing).

**Which to use: see the flowchart in §12.2.** Quick version: editorial → geometric 1.333+. Product UI → geometric 1.2–1.25. Docs and data-dense surfaces → arithmetic.

Whichever you pick, *trim the scale to the sizes you actually use*. A 10-step scale you use 4 of is worse than a 4-step scale with no waste — every unused size is a temptation to add one more ad-hoc variant.

### Leading relative to measure and size

A line-height table, in practice:

| Font size | Narrow measure (≈45ch) | Normal measure (≈60ch) | Wide measure (≈75ch) |
|-----------|------------------------|-------------------------|----------------------|
| 14px body | 1.5 (21px)             | 1.55 (22px)             | 1.6 (22–24px)        |
| 16px body | 1.45 (23px)            | 1.5 (24px)              | 1.55 (25px)          |
| 20px lead | 1.35 (27px)            | 1.4 (28px)              | 1.5 (30px)           |
| 32px H2   | 1.2 (38–40px)          | 1.2 (38–40px)           | 1.25 (40px)          |
| 48px H1   | 1.1 (52–54px)          | 1.1 (52–54px)           | 1.15 (56px)          |
| 64px lead | 1.0 (64px)             | 1.05 (68px)             | 1.1 (70px)           |

The rule behind it: **leading scales inversely with size** (small text loose, display tight) and **slightly with measure** (wider measure wants more leading to keep the eye's return-sweep reliable).

---

## 3. The Grid — Construction

> Principles 4, 5.

Construct the grid as four decisions, in order: column count, gutter, field (module) height, baseline. Each decision narrows the space of layouts without prescribing any one.

### Column count

> *Principle 4: One grid per surface — derive sub-layouts by span.*

Pick the column count by **content plurality** — how many independent information tracks does the content require? — not by aesthetic preference.

| Columns | Content plurality | Example applications across media |
|---------|-------------------|-----------------------------------|
| **1** | One continuous track. | Book body page. Article reader. Focused mobile screen. Letterpress broadside. |
| **2** | Main + aside, or two peer tracks. | Magazine spread with image + text. Article + TOC on web. Academic textbook with marginalia. |
| **3** | Three equal tracks. | Classic magazine page. Product catalog (3-up). Desktop card gallery. Trifold brochure. |
| **4** | Four equal tracks or one wide + three narrow. | Light dashboard (few widgets). Exhibition wall. Newspaper section front. Mobile-first layouts. |
| **6** | Any 2 / 3 / 6 mix derived from one grid. | Flexible editorial layouts. Web article with asides and pull-quotes. Photography portfolio. |
| **8** | Dense, asymmetric layouts. | Admin UI. Dense editorial. Corporate annual report. |
| **12** | Maximum flexibility — 2, 3, 4, 6 all derive. | Responsive web (Bootstrap default). Modular magazine systems. Brand / identity flexible templates. General-purpose dashboards. |
| **20, 32** | Pixel-fine alignment of many small elements. | Poster design. Exhibition signage. Timetable / information graphics. Trading / monitoring dashboards with high widget density. Web's analog is a 4 / 8 px spacing token. |

**Derive, don't proliferate.** One grid per surface; sub-layouts are spans of that grid. Introducing a second grid on the same page (e.g., a 16-col hero above a 12-col body) halves the discipline of either.

**The column-count decision is driven by two factors, in order:**

1. **Content plurality** — how many distinct tracks does the content require? (Primary.)
2. **Information density** — how much needs to fit in the available space? (Secondary, applies only once plurality is satisfied.)

A dashboard with three widgets at rest is a 4-col layout; a dashboard with twelve widgets is a 12-col layout; a Bloomberg Terminal with dozens of live feeds is a 20-col layout. Same task class, different density, different grid — all still "one grid per surface."

**Principle across media:** column count is about information architecture, not physical width. A 12-column billboard is as coherent as a 12-column web page if both respect the same principle.

### Gutters (column-to-column gaps)

- **One gutter unit per surface.** 16, 24, or 32 px typical for 12-col web.
- Gutters don't vary by column — a wider gutter mid-page is a layout decision (e.g., splitting into two 6-col sections with a large gap between), not a gutter change.
- The gutter should relate to the type size. A rough rule: gutter ≈ 1.5 × body leading (e.g., 24px body line-height → 32–36px gutter).

### Fields (horizontal divisions)

For dense content — cards, galleries, dashboards, admin tables — divide vertically too. The result is a **modular grid**: a matrix of fields where each field is one column × one row.

- The **module** is the single unit (one column × one row).
- Content spans **whole modules** (1×1, 2×1, 1×2, 3×2, etc.).
- Images crop to module boundaries; text blocks top-align to module tops.
- **Module height** is usually a multiple of the baseline (e.g., 120px = 15 × 8px baseline).

**Rule**: every piece of content occupies whole modules. No half-modules. If something needs an odd size, you need a finer module (halve the row) — don't break the grid.

### Baseline grid (vertical rhythm)

Text across columns should sit on **the same horizontal baselines**. The eye reads a consistent baseline as order even when it doesn't consciously notice.

Every vertical measurement is a multiple of a single base unit — the **baseline**. For web UI, usually **4 px** or **8 px**.

```css
:root {
  --baseline: 8px;
  --body-size: 16px;
  --body-leading: 24px; /* 3 × baseline */
}

body { font-size: var(--body-size); line-height: var(--body-leading); }

/* Everything sizes and spaces on multiples of --baseline */
h1 { font-size: 32px; line-height: 40px; margin: 48px 0 24px; } /* 5 / 3 / 6 / 3 */
h2 { font-size: 24px; line-height: 32px; margin: 40px 0 16px; } /* 3 / 4 / 5 / 2 */
p  { margin: 0 0 16px; }                                         /* 2 */
.card { padding: 24px; }                                         /* 3 */
```

**Rule of thumb**: if a value isn't `N × baseline`, there's a reason you can articulate, or it's wrong.

**Principle across media:**

| Medium | Typical baseline | Example derived values |
|--------|------------------|------------------------|
| Web / app UI | 4 or 8 px | 8 / 16 / 24 / 32 / 48 / 64 |
| Book / editorial (print) | 12 pt (body leading) | 12 / 24 / 36 / 48 / 72 pt |
| Magazine (dense) | 10.5 pt | 10.5 / 21 / 31.5 / 42 pt |
| Signage / poster | 1 / 2 / 4 cm, depending on distance | 2 / 4 / 8 / 16 cm |
| Exhibition / environmental | 10 / 20 / 40 cm (scales with viewing distance) | 20 / 40 / 80 cm |

The value changes with the medium; the principle doesn't. Pick one base unit, derive everything from it.

**Where vertical rhythm breaks in practice (and how to handle it):**

- **Images and icons** don't align to baselines. Center to the nearest baseline, or top-align them to a baseline.
- **Buttons and inputs** break the baseline for reachable tap targets (44px on mobile). Use baseline for spacing *around* them, not for the element itself.
- **Mixed sizes on one line** (`H2 <small>`) settle to the larger size's baseline.

---

## 4. White Space — The "Inactive Field"

> Principles 8, 12.

White space is **not leftover**. It is the substrate that sets reading pace and communicates hierarchy. MB's term "inactive field" captures the point: whitespace is as compositional as any placed element.

### Classic margin convention (book / print)

- **Outer margin > inner margin** (the reader's thumb doesn't cover content).
- **Bottom margin > top margin** (optical weight — feels stable).
- Ratios like 2 : 3 : 4 : 6 (top : outer : inner : bottom) are common historically.

### Digital translation

- **Page padding** (viewport edge): `24–48 px` desktop, `16–24 px` mobile.
- **Section spacing** (between major blocks): largest rhythm unit — `64–96 px` desktop, `32–48 px` mobile.
- **Component spacing** (inside a card): baseline multiples — `8 / 16 / 24 / 32`.

### White space as weight

Heavier content (hero, H1) takes more air around it than lighter content (body paragraph). Air is an emphasis mechanism, often more effective than color or weight changes.

### Grouping

Proximity communicates relationship. Two elements separated by `8px` read as one group. The same two separated by `32px` read as separate items. Spacing is hierarchy.

---

## 5. Alignment and Composition

> Principle 9.

Every element should align to the grid on **at least one axis** (usually both). Near-alignment reads as unease; full alignment reads as intention.

- **Left edges**: text blocks, images, headings, buttons — all start on the same vertical line (or on a defined grid line).
- **Top edges**: top-align grouped elements to the same horizontal baseline.
- **Centers**: only for symmetrical compositions, not as a default fallback for "no idea where to put this."

### Asymmetric composition (MB's signature)

Swiss-school layouts are rarely symmetric. The grid provides the structure that lets asymmetry feel intentional rather than arbitrary:

- Content pulled to the upper-left of a larger field (with generous air to the lower-right).
- Heading offset into the margin; body text starting a column to the right.
- Image in two columns, caption in a third, leaving the fourth blank.

Asymmetry works because **the grid makes the offset measurable**. Without the grid, the offset reads as sloppy.

### Failure mode to watch for

Elements that are *close to* a grid line but not on it. The eye registers the near-miss as unease even if the conscious mind doesn't. When in doubt, snap harder.

---

## 6. Hierarchy

> Principle 10.

Hierarchy is communicated by **position and size on the grid**, not ad-hoc emphasis. The hierarchy tools have a strength order — use the strongest one that's adequate; reserve weaker tools for finer distinctions.

| Level | Treatment |
|-------|-----------|
| **Primary** | Largest span (e.g., 8 of 12). Top-left of the canvas. Largest type. |
| **Secondary** | Smaller span (4 of 12). To the right or below. Medium type. |
| **Tertiary** | 2–3 of 12. Further right / lower. Smaller type. |
| **Chrome / metadata** | Smallest type on the scale. Tightest cluster on the grid. |

### Tools of hierarchy, in order of strength

1. **Position on the grid** (primary slot vs. tertiary slot) — strongest.
2. **Size** — second strongest.
3. **White space around it** — third.
4. **Weight** (bold, extra-bold) — fourth.
5. **Color** — fifth, usually weakest on a monochrome page; second only to position when color is used sparingly.

### The rule

Use the strongest tool that's adequate. Start with position, then size. Only reach for weight and color when position and size can't do the job — which is less often than you'd expect.

---

## 7. Images and Photography

> Principle 11.

The grid applies to images as rigorously as to text — often more so, because images have no internal rhythm of their own to help the eye place them. Snap images to modules, crop to whole units, align captions to the image.

### Image placement

- **Crop images to module boundaries.** A full-width hero spans all columns. A three-up gallery spans four modules each. No "nearly 4 columns wide" — it's 4 or 3, never 3.5.
- **Image ratio matters.** Landscape images (16:9, 3:2) want wide module spans; portrait (3:4, 2:3) want narrower. Square (1:1) works anywhere.
- **Captions align to the image, not the body text.** A caption under a 4-column image is 4 columns wide.

### Cropping

- Crop to a *story*, not to a shape. Ask: what does the cropped image say? If it says the same thing as the uncropped, the crop is cosmetic.
- Respect the **subject's eyeline and breathing room**. Subjects looking right should have space on the right.
- **Close crops compress**, **wide crops narrate**. A portrait cropped to the eyes is intense; the same shot wide is contextual.

### Image-to-text relationships

- **Run-around text** (text wraps image) is rarely right on web; the grid intent is almost always "image occupies columns X–Y, text occupies columns A–B."
- **Top-align** images to the caption / body top if they share a row.
- **Bottom-align** to the same baseline if images sit in a row below text.

### Color and tonal values in images

Compose multi-image layouts like a chord progression:

- **Tonal range**: don't put five light images in a row with one dark one — the dark image dominates. Either balance light/dark, or use the dark deliberately as an anchor.
- **Color keys**: pick a dominant chromatic tone (warm / cool) per layout. Images whose color is adjacent to that key cohere; images whose color opposes it read as a jump.
- **Desaturation as a leveling tool**: if images arrive from different sources, desaturating to 60–80% per image flattens their color identities so the composition reads as a set.

---

## 8. Tables, Diagrams, and Information Design

> Principles 9, 11.

A grid makes data layouts honest. Every cell, axis, label, and tick is a reason for alignment — information design is almost pure grid work.

### Tables

- **Cells align to the grid.** Column separators, if present, sit on grid lines — otherwise omit them.
- **Numerical columns align right** (decimal-aligned is better where possible). Text columns align left. Headings align to the column's content.
- **Row height is a baseline multiple** — usually 2× or 3× baseline (32 or 40 px for an 8px baseline).
- **Zebra striping** (alternating row backgrounds) is one way to guide the eye; tight row heights with clear separation is another. Don't do both.
- **Column widths follow content, not equal distribution.** An "Amount" column sized for 8 characters; a "Description" column taking the rest.

### Diagrams / charts

- **Axes align to the grid.** Chart canvas starts on a column edge; gridlines sit on module boundaries.
- **Label typography matches body type scale** — no separate "chart font". Use the tertiary or caption size.
- **Color scales**: sequential (one hue, varying lightness) for quantities; categorical (distinct hues) for groups. Never mix semantics.
- **Chart proportions** follow canvas proportions. A 16:9 chart in a 16:9 viewport; a square chart in a square card.

### Information design (timetables, schedules, reference cards)

MB includes detailed examples of timetables and wayfinding charts. The principles:

- **One table of information, not many.** Consolidate cross-references; don't split a schedule across five tables.
- **Repeat elements in regular intervals**: columns of times in minute increments, rows of destinations alphabetical.
- **Use weight and color sparingly**: bold the event, regular the time. Color for a category (e.g., weekend vs weekday).

---

## 9. Grid Systems for Specific Media

> Principle 16: **The system is the unit of leverage, not the page.**

MB's book is organized partly around media. Each has a characteristic grid disposition — but the underlying principles (1–15) remain constant. The value of a grid scales with the system it's applied to: a single page benefits modestly; a 200-page book, a brand identity, or a multi-product design system compounds the discipline into something structural.

### Books

- **1 or 2 columns**. Measure of 65–75 chars (book reading is slower and wider than on-screen).
- **Generous outer margin** (thumb, annotation space). **Narrow inner margin.**
- **Running heads** (chapter / title at top of page) in a consistent field.
- **Page numbers** at outer bottom, always in the same field.

### Magazines / editorial

- **3, 4, or 6 columns**. Flexible — an article can run 2 columns wide; a sidebar 1 column; an image 4 columns.
- **Pull quotes** hang into a column otherwise reserved for text; they earn the break by being the "loud" moment.
- **Running feet** (section / issue) at consistent positions, low chrome.

### Newspapers

- **6, 8, or 12 columns** — the format with the most flexibility historically. Headlines span any number of columns; body text usually 1–2.
- **Dense type** (small body, tight leading). Each column a narrow measure (≈ 40 chars).
- **Ads occupy whole columns** — no half-column ads.

### Catalogs and product listings

- **4 or 6 columns**, often with modular height.
- **Each product cell identical in shape** — photograph + name + number + price in the same grid cell across the book.
- **Group by category** via section breaks (whitespace + category header), not by column-count changes.

### Posters

- **Fewer, bolder columns** (2 or 3) — poster viewing distance is greater than reading distance.
- **One dominant element** (title, image) taking 60–80% of the canvas.
- **Secondary information** (date, venue, price) in a consistent tertiary field.
- **Aggressive asymmetry** is common — a poster is closer to a diagram than to a page of prose.

### Exhibitions / signage / environmental

- **Grids scale up** — fields may be hundreds of millimeters. The same rules apply.
- **Typography for distance** — larger sizes, wider tracking, higher contrast.
- **Wayfinding icons align to a sign grid** — icon positions predictable across every sign in the system.

### Corporate identity (brand systems)

- **Grid is the brand's spatial language.** Stationery, signage, publications, digital product — one grid system across all, varied only in size.
- **Document templates** (letterhead, report cover, business card) are pre-solved layouts on the brand grid. They save decision-time at every use.
- **Digital corollary**: a design system's spacing scale, type scale, and layout primitives are the brand grid. The Figma library is the template book.

### Digital product (MB-extension)

- **Responsive column grids** (12 → 6 → 4 as viewport shrinks).
- **Component libraries as grid templates** — cards, lists, forms are pre-solved on the spacing scale.
- **Design tokens** (`--space-1: 4px; --space-2: 8px; …`) are the baseline grid expressed programmatically.

---

## 10. The Working Method

> Principles 2, 16.

MB's process — how to actually use the system. Note the order: *analysis before grid, grid before layout.* Skipping analysis is how grids end up dictating content instead of serving it.

### Phase 1: Analysis

- **What is the content?** List every element, largest to smallest, by both hierarchy and quantity.
- **What is the constraint?** Format, print budget, reading conditions, audience, brand requirements.
- **What is the voice?** Authoritative vs. approachable. Dense vs. spacious.

### Phase 2: Concept

- Sketch thumbnails — many small drawings, minute each. Find compositions that feel right.
- Pick 2–3 promising directions; flesh each into a rough.

### Phase 3: Grid design

- Pick canvas proportion.
- Decide column count (content plurality).
- Decide gutter (typography-derived).
- Decide baseline (type-derived).
- Decide margin system (outer > inner, bottom > top).
- *Only now* start placing content.

### Phase 4: Layout

- Place content by hierarchy, largest first.
- Snap every element to a grid line on both axes.
- Review: does every element have a defensible position? Does rhythm settle?

### Phase 5: Refinement

- Check alignment at fine detail (1–2 px off reads as unease).
- Check type settings (widows, orphans, rags).
- Check image-text relationships (caption alignment, cropping consistency).
- Print / preview at delivery size; paper and screen read differently.

### Digital corollary

1. Define design tokens (baseline, type scale, spacing, colors) before components.
2. Build layout primitives (grid, stack, cluster) on the tokens.
3. Build components on the primitives.
4. Build features on the components.

If you skip tokens and start building components, every component re-invents spacing decisions and the system drifts.

---

## 11. Responsive / Multi-Scale Behavior

> Principle 13.

Whenever the surface changes size — responsive web layout, print editions at different paper sizes, signage scaled from business card to building, a logo working from favicon to billboard — the *grid transforms*, the elements don't just resize.

- **12 → 6 → 4** columns is a common, principled progression: each step halves (or nearly halves) column count.
- **Gutters scale proportionally**: `32 → 24 → 16`.
- **Measure stays ≈ 60 chars**: single-column on mobile, ≈ 2/3 viewport width.
- **Type scale compresses one step** on smaller screens (desktop H1 becomes mobile H2-equivalent).

**Anti-pattern**: changing column counts for cosmetic reasons at arbitrary widths. Breakpoints exist where the measure breaks, not where a designer eyeballed it.

---

## 12. Decision Flowcharts

> Derived from principles 3, 4, 5, 6, 7, 8.

Quick branching rules for the questions that come up most. Follow the tree; don't improvise. Each flowchart restates the principle it applies; the numbers are examples of the principle in a common context (web/print at typical scales).

### 12.1 Column count — which grid?

```
How many distinct content tracks does this surface host?
├── One (long-form, focused reader, modal)
│   └── 1 column. Measure 45–75ch (≈ 450–700 px at 16px body). Centered.
├── Two (article + aside, content + TOC, prose + pull-quote)
│   └── 2 columns on a 12-col base. Typical splits: 8:4 or 7:5.
├── Three to four (magazine page, gallery, product index)
│   └── 12-col base. Span 4 (three-up) or 3 (four-up) per tile.
├── Five+ or flexible/mixed (dashboard, editorial, responsive app)
│   └── 12-col base. Derive every sub-layout by span; never introduce a second grid.
└── Data-dense / pixel-fine (poster, signage, exhibition, dense admin)
    └── 20 or 32-col, OR pixel-grid via a 4/8px spacing token.
```

*Why*: the fewer columns, the narrower the palette of possible layouts and the more decisions the grid makes for you. 12-col is the minimum for "derive any 2 / 3 / 4 / 6 layout without switching grids."

### 12.2 Type progression — arithmetic or geometric?

```
What's the voice of the surface?
├── Editorial / marketing / landing (dramatic hierarchy)
│   └── Geometric, ratio 1.333–1.414. Example: 16, 21, 28, 37, 49, 65.
├── Product UI / dashboard / app (restrained hierarchy)
│   └── Geometric, ratio 1.2–1.25. Example: 14, 18, 22, 28, 35.
└── Document / reference / data-dense (steady rhythm)
    └── Arithmetic. Example: 10, 12, 14, 16, 18, 20, 24, 32, 48.
```

*Why*: geometric ratios amplify hierarchy — good when you want a hero to feel dramatically larger than body. Arithmetic progressions stay visually calm — good when everything on the page is roughly equal importance (a spec sheet, a data table, a reference doc).

### 12.3 Leading — how tight?

```
What's the size of this text, and how wide is its measure?
├── Display (48px+)
│   └── 1.0–1.1 (tight; reads as one unit).
├── Heading (24–40px)
│   └── 1.15–1.25.
├── Lead (20–24px body)
│   └── 1.35–1.45.
├── Body (14–18px), measure ≤ 60ch
│   └── 1.4–1.5.
├── Body (14–18px), measure ≥ 65ch
│   └── 1.5–1.6 (wider measure → more leading, or the eye loses its return-sweep).
└── Caption (11–13px)
    └── 1.5–1.6 (small text always wants loose leading).
```

*Why*: leading has to scale inversely with type size — headings at loose leading drift apart; body at tight leading collapses into an unreadable block.

### 12.4 Gutter — how wide?

```
Your gutter is a function of your body leading.
├── Leading 20px (14/20 body) → gutter 24–28px
├── Leading 24px (16/24 body) → gutter 32–36px
└── Leading 28px (18/28 body) → gutter 40–44px
```

Round to the nearest baseline multiple.

*Why*: if the gutter is narrower than the leading, adjacent columns read as if they might continue into each other. The gutter has to be *decisively larger* than the vertical distance between lines for the eye to separate columns cleanly.

### 12.5 Section spacing — how much air between blocks?

```
Spacing IS hierarchy. Pick from the scale, don't improvise.
├── Items in the same group (list items, card contents)
│   └── 8–16px (1–2× baseline)
├── Adjacent subsections (H2s within a page)
│   └── 32–48px (4–6× baseline)
├── Major page sections (marketing / landing blocks)
│   └── 64–96px (8–12× baseline)
└── Page-level separators (hero → content, content → footer)
    └── 96–128px (12–16× baseline)
```

*Why*: "equal spacing everywhere" kills hierarchy — if every element gets `margin-bottom: 16px`, nothing is more important than anything else. Variable spacing communicates what belongs together and what's a new thought.

---

## 13. Common Failures → Grid Fixes

Scenario → solution lookup for the problems that come up most often. When something "feels off," find the symptom in the left column and apply the fix.

| Symptom | Fix | Why |
|---------|-----|-----|
| Layout feels **cramped** | Widen outer margins before reducing type size. | Cramped is a margin problem, not a content problem. Shrinking type makes reading harder without fixing the underlying claustrophobia. |
| Content feels **scattered** | Reduce column count, or introduce grouping via background blocks on the grid. | Scatter usually means too many independent tracks. Fewer columns force relationships; visual groups name them. |
| **Headings don't register** as headings | Increase the gap in the type scale (1.2 → 1.333). | When body and heading are close in size, the hierarchy disappears. Ratio is doing the work, not weight. |
| Body text feels **dense** | Raise leading first (1.5 → 1.6), only then narrow the measure. | Leading is cheaper than a layout change and almost always solves it. Narrow measure is a last resort. |
| **Vertical rhythm** feels off | Audit every `padding` / `margin` / `line-height`. Anything not a baseline multiple (4 or 8px) is suspect. | Most "off" layouts have 3–5 values that broke the baseline. Fix those and rhythm returns. |
| **Images feel like decals** on the page | Crop to module boundaries and span whole columns. | "Nearly 4 columns wide" is never the answer. Whole-module spans make images *part of* the grid. |
| Captions **float loose** from their images | Align caption width to image width — same column span. | A caption under a 4-col image is 4 cols, not 3, not 6. |
| Table reads as a **wall of data** | Right-align numerical columns; row height → 3× baseline; remove interior borders. | Borders and equal row height flatten a table. Alignment and row height give it rhythm. |
| **Dashboard** feels arbitrary | Establish a module height (120 or 160px); every widget spans whole modules. | Dashboards that lack modular heights feel like randomly-sized boxes. Modules give them cadence. |
| **Responsive layout** breaks at a specific viewport | That's where your measure breaks. Set the breakpoint there, not at a round width. | Breakpoints exist to protect the measure. `768px` and `1024px` are conventions, not laws. |
| Design "**looks busy**" | Audit type sizes. A good UI needs 4–6 sizes total, not 10. | Every size beyond the canonical scale is noise. Collapse them. |
| Two sections feel **out of sync** | Check for two grids on one page. Consolidate. | "16-col hero above a 12-col content area" is the usual culprit. Pick one. |
| Elements **float** without belonging | Align each to a grid line on at least one axis. | Near-alignment (2–3 px off) reads as unease. Snap them. |
| **Buttons / pills** look off-scale | Size to baseline multiples: 32 / 40 / 48px. Avoid 36 / 44 / 52 unless defensible. | Non-baseline heights ripple — they force surrounding spacing to work around them. |
| Sidebar feels **disconnected** from content | Match its inner padding to the content's. Or mark separation stronger (different background), not weaker (just position). | Weak separations read as broken; strong separations read as intentional. Don't do half-measures. |
| Margins feel "random" | Replace every margin with one from the scale (4, 8, 12, 16, 24, 32, 48, 64, 96). | `27px` should be `24px` or `32px`. The 3px difference is invisible; the discipline compounds. |
| Mobile feels like "desktop minus stuff" | Redesign the grid for mobile (4-col, 16px gutter, compressed type scale one step). | Responsive is not omission. Each breakpoint is a designed layout. |

---

## 14. Anti-Patterns

**"The grid is visible."** A well-applied grid is felt, not seen. If the layout reads as "gridded" (boxy, rigid, over-ordered) before it reads as its content, the grid is over-applied.

**"Just one more size."** Every new type size, spacing value, or column variant halves the grid's discipline. Before adding a new value, check whether an existing one works.

**"Looks about right."** Eyeballing is the opposite of a grid system. `27px` should be `24px` or `32px`; the difference is imperceptible at the pixel but compounds across a product.

**"Design-at-the-edge."** Cramming content to the viewport edge is a failure of margin discipline. The outer margin is load-bearing.

**"Grid for decoration."** Visible grid lines, boxed components, column borders in production — these confuse the tool (invisible skeleton) with the output (visible composition).

**"Two grids on one page."** If the hero uses a 16-col grid and the content below uses a 12-col grid, the surface has two personalities. Pick one and derive sub-layouts.

**"Center-align as default."** Centering works for symmetric compositions. Defaulting to centered text on every block is how "safe" layouts get dull.

**"Equal spacing everywhere."** `margin-bottom: 16px` on every element produces a monotone layout. Hierarchy wants variable spacing: more air around important things.

**"Air is always good."** Not true. Dense UIs (trading, monitoring, spreadsheets, flight-booking admin) are dense *deliberately* — they're read by experts who want information throughput over browsing pleasure, and big white space costs them scrollable viewport they'd rather fill with data. The principle is still *intentional spacing*, not *maximum spacing*. For dense interfaces: tighter leading (1.3–1.4), smaller baseline (4 px), tighter section spacing (8–16 px between groups). Air density calibrates to reader expertise and throughput need, not to "looks nice."

**"Starting from the grid."** Most taste-less layouts start from "we use 12-col" and fit content in. The grid is downstream of the task and content (§0, §10). If you can't name the user's task in one sentence, you're not ready to design the grid yet.

---

## 15. When to Break the Grid

> Principle 14.

Deliberately, and a lot.

- **Marketing hero** spanning the viewport edge-to-edge — signals "stop, this is important."
- **Pull-quote** hanging into the margin — draws the eye off the body flow.
- **Asymmetric diagram** with whitespace on one side — implies motion or direction.
- **Annotation hanging in the margin** — a footnote that refuses to sit at the bottom.

**Rule**: if you're breaking the grid, know why, and break it *big*. Small breaks (3px off) read as mistakes. Bold breaks (whole column offset into the margin) read as decisions.

---

## 16. Checklist for a Grid-Honest Layout

> Each item traces to the principle it enforces. Run in order — the upstream checks (P2) govern the downstream ones.

- [ ] **(P2)** The user's task is named in one sentence. The grid serves that task, not the other way around.
- [ ] **(P2)** Content has been enumerated before the grid was picked.
- [ ] **(P3)** Reading body is 45–75 ch. Scanning columns are 30–45 ch. Display is 15–30 ch. Measure chosen to match the task.
- [ ] **(P4)** One column count governs the whole surface. No second grid.
- [ ] **(P4)** One gutter size, one margin system, used consistently.
- [ ] **(P5)** Every vertical dimension is a multiple of the baseline.
- [ ] **(P6)** All type sizes come from one defined scale; no ad-hoc sizes.
- [ ] **(P7)** Leading scales inversely with size and directly with measure.
- [ ] **(P8)** White space is intentional — air around important elements; less around dense ones.
- [ ] **(P9)** Every element aligns to the grid on at least one axis.
- [ ] **(P11)** Content spans whole columns / modules — no half-columns.
- [ ] **(P11)** Images crop to module boundaries; captions align to image, not body.
- [ ] **(P11)** Tables: cells align, row heights are baseline multiples, numerical columns right-aligned.
- [ ] **(P10)** Hierarchy is communicated by position and size before color or weight.
- [ ] **(P12)** Measurements derive from ratios or from one base unit; no picked numbers.
- [ ] **(P13)** Responsive / scaled layouts transform the grid, not just resize elements.
- [ ] **(P14)** Any grid-break is bold and intentional — no near-misses.
- [ ] **(P15)** The grid is invisible in the final output.
- [ ] **(P16)** The same system is applied across every surface of the product / brand.

---

## 17. Adapting to a New Medium

When applying this skill to a context not explicitly covered — a VR interface, a smart-watch screen, an annual report, a trade-show booth, a T-shirt — work the principles, not the numbers.

```
Step 1. Identify the principle(s) that apply.
        → Most surfaces invoke 3, 4, 5, 8, 9, 10. Some (environmental, identity) also 13, 16.

Step 2. Define the root constants *in that medium's units*.
        → "Baseline" might be px, pt, mm, cm, or feet.
        → "Measure" might be characters, lines, or eye-span at viewing distance.
        → "Column" might be physical bays, time slots, or pixel tracks.

Step 3. Derive every other value from those constants.
        → Never pick a secondary measurement independently.

Step 4. Stress-test against the Common Failures table (§13).
        → Substitute the medium's equivalents for "cramped", "scattered", "busy".

Step 5. Apply the checklist (§16) translated to the medium.
        → "All vertical dimensions are baseline multiples" becomes
          "all vertical dimensions are 1 / 2 / 4 / 8 cm" for a poster.
```

**Worked examples of the same principles in different media:**

| Principle | Web UI | Book | Poster | Exhibition signage | Brand identity |
|-----------|--------|------|--------|--------------------|----------------|
| 3. Measure | 60ch at 16px body | 65ch at 10.5 pt body | 8–12 words per line at viewing distance | 3–5 words per line at 2-meter viewing | Tagline length per surface |
| 4. One grid per surface | 12-col responsive | 2-col with running head | 6-col poster field | 20-col signage grid | One master grid per identity document class |
| 5. Baseline unit | 4 or 8 px | 12 pt leading | 1 cm field | 10 cm field | Varies per surface; ratios preserved |
| 8. White space | `48px` section padding | 2:3 top/bottom margin ratio | 20% of canvas around hero | 1-meter clear zone around sign | Document "quiet zones" around logo |
| 9. Alignment | CSS Grid `grid-column: span N` | All text blocks to left margin | Every element snaps to 6 grid lines | Icons align vertically across sign set | Logo anchors consistent across stationery |
| 13. Responsive | Breakpoints at measure-break | Different page formats (A5, A4, A3) of same book | Poster resized from A2 → billboard | Sign scaled for different viewing distances | Logo adaptation from favicon → building wrap |

Work top-down: apply the principle, then derive the values for the medium. Never start from the values.

---

## 18. Quick Reference — Web UI Defaults

> **Scope.** The values below are *web UI defaults at 16 px body size* — the single most common context. They're a starting point, not the skill. For other contexts (print, mobile native, poster, signage, identity system), use §0.5 Starting Points or §17 Adapting to a New Medium to derive the equivalent values.

**Root decision tree (medium-agnostic, values below are web):**

1. What's the user's task? → defines plurality, hierarchy, density.
2. What format / canvas? → proportion, max-width.
3. What's the measure? → body font size × 60 chars (reading) or × 35 chars (scanning).
4. What column count? → plurality first, density second.
5. What's the baseline? → 4 or 8 px web; 12 pt print; 1 cm signage; etc.
6. What's the type scale? → geometric 1.2–1.25 product / 1.333+ editorial / arithmetic data. Trimmed.
7. What's the gutter / margin? → type-derived (gutter ≈ 1.5 × body leading).

**Web UI defaults (reference values):**

| Knob | Default |
|------|---------|
| Baseline | 8 px |
| Spacing scale | 4, 8, 12, 16, 24, 32, 48, 64, 96 |
| Body size / leading | 16 / 24 (ratio 1.5) |
| Type scale (geometric 1.25) | 12, 14, 16, 20, 24, 32, 48, 64 |
| Display leading | 1.0–1.1 (48 px+); 1.15–1.25 (24–40 px) |
| Gutter (12-col) | 24 or 32 px |
| Page padding | 48 px desktop / 16–24 px mobile |
| Section spacing | 64–96 px (intra-page); 96–128 px (page-level) |
| Grid | 12-col desktop / 6-col tablet / 4-col mobile |

**Margin convention (book-style layouts):** outer : inner ≈ 3 : 2; bottom : top ≈ 4 : 3.

**Reality check before using any of this:** these are web defaults. If you're designing a poster, a book, a dashboard, a mobile app, or a brand system, start at **§0.5** instead — the canonical starts are more directly useful than these primitives.

---

## References

- Josef Müller-Brockmann, *Grid Systems in Graphic Design* (1981) — the canonical text this skill distills.
- Robert Bringhurst, *The Elements of Typographic Style* — complementary, focuses more on type detail.
- Ellen Lupton, *Thinking with Type* — modern / accessible treatment of the same principles.
- Jan Tschichold, *The New Typography* (1928) — Müller-Brockmann's lineage. Stricter, more polemical.
- Emil Ruder, *Typographie* (1967) — MB's contemporary at the Basel school. Often read as companion.
