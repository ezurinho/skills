---
name: YandiKL__LLM-Skills
description: "Create professional presentations in the LeitnerLeitner Advisory corporate design. Use this skill whenever the user asks to create a presentation, slide deck, or report in the LeitnerLeitner style or template, or references this skill by name. Also trigger when creating slides that should follow a specific 9-type slide catalog (Type 1 through Type 9). The skill produces .pptx files using pptxgenjs with exact colors (#F08050 orange, #303AB2 blue, Verdana font), logo placement, footer, and layout matching the LeitnerLeitner Advisory template. Each slide type has a named layout (e.g., 'Two-Column Text', 'Chart + Info Box + Fazit', 'Financial Table + Description') that the user references when specifying content."
license: Alexander Klement - LeinterLeitner
---

# LeitnerLeitner Advisory Presentation Skill

## Overview

This skill creates .pptx presentations that exactly replicate the LeitnerLeitner Advisory corporate design. The template defines **9 slide types** that the user selects per slide when requesting a presentation.

**Before writing any code**, read:
1. `references/design-spec.md` — global colors, fonts, positions, common elements
2. `references/slide-types.md` — exact layout for each of the 9 types

The logo file is at `assets/logo.png`.

## Slide Type Quick Reference

| Type | Name | Use Case |
|------|------|----------|
| **1** | Two-Column Text | Text-heavy intro, methodology, background |
| **2** | Two Charts + Fazit | Dual chart comparison with conclusion |
| **3** | Chart + Info Box + Fazit | Single chart with side commentary panel + conclusion |
| **4** | Chart + Text Panel + Fazit | Chart with larger text panel + footnotes + conclusion |
| **5** | Text + Diagram | Overview text with diagram/schematic on right |
| **6** | Financial Table + Description | DCF/valuation table with description column |
| **7** | Large Table + Description | P&L / business plan with description column |
| **8** | Text + Callout + Chart + Table | Valuation bridge: text & callout left, chart & table right |
| **9** | Two Stacked Sections + Description | Multiplier tables stacked left, long description right |

## Workflow

### Step 1: Understand the Request

The user will specify:
- Overall presentation title and metadata (report name for footer, date)
- For each slide: which **Type** (1–9) to use, and the content to place in each zone

If the user doesn't specify types, recommend types based on their content.

### Step 2: Read Reference Files

```bash
cat /path/to/skill/references/design-spec.md
cat /path/to/skill/references/slide-types.md
```

### Step 3: Generate the Presentation

Use pptxgenjs (Node.js). Read the pptx SKILL.md at `/mnt/skills/public/pptx/SKILL.md` and specifically `/mnt/skills/public/pptx/pptxgenjs.md` for the API reference.

#### Setup

```javascript
const pptxgen = require("pptxgenjs");
const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10" x 5.625"
```

#### Define the Slide Master

Define a master that handles all common elements so each slide only needs its unique content:

```javascript
pres.defineSlideMaster({
  title: "LL_MASTER",
  background: { color: "FFFFFF" },
  objects: [
    // Logo (top right)
    { image: { path: "/path/to/skill/assets/logo.png", x: 8.76, y: 0.29, w: 0.85, h: 0.23 } },
    // Footer separator line
    { shape: {
      type: pres.shapes.LINE,
      x: 0.39, y: 5.13, w: 9.21, h: 0,
      line: { color: "F08050", width: 1 }
    }},
    // Footer text placeholder (report name)
    { text: {
      text: [{ text: "Wettbewerber Landschaft", options: { fontSize: 6, fontFace: "Verdana", color: "F08050" } }],
      options: { x: 0.27, y: 5.16, w: 6.07, h: 0.24, margin: 0 }
    }},
  ],
  slideNumber: { x: 9.11, y: 5.16, w: 0.61, h: 0.23, fontSize: 6, fontFace: "Verdana", color: "F08050" }
});
```

**Note**: Since pptxgenjs master placeholders are limited, add the footer text, date, and some elements per-slide using helper functions.

#### Helper Functions

Create reusable functions for common elements:

```javascript
function addTitle(slide, text) {
  slide.addText(text, {
    x: 0.27, y: 0.46, w: 9.33, h: 0.45,
    fontSize: 22, fontFace: "Verdana", color: "F08050",
    margin: 0, valign: "top"
  });
}

function addSubtitle(slide, text, x, w, unitText, customY) {
  // Subtitle text (with optional unit annotation)
  const yPos = customY || 1.11;
  const textArr = [{ text: text, options: { fontSize: 12, fontFace: "Verdana", color: "2E2E38", bold: false } }];
  if (unitText) {
    textArr.push({ text: " " + unitText, options: { fontSize: 8, fontFace: "Verdana", color: "2E2E38" } });
  }
  slide.addText(textArr, { x, y: yPos, w, h: 0.28, margin: 0, valign: "top" });
  
  // Separator line below
  slide.addShape(pres.shapes.LINE, {
    x, y: yPos + 0.28, w, h: 0,
    line: { color: "F08050", width: 1.5 }
  });
}

function addFooter(slide, reportName, dateStr) {
  // Footer line
  slide.addShape(pres.shapes.LINE, {
    x: 0.39, y: 5.13, w: 9.21, h: 0,
    line: { color: "F08050", width: 1 }
  });
  // Report name (left)
  slide.addText(reportName, {
    x: 0.27, y: 5.16, w: 6.07, h: 0.24,
    fontSize: 6, fontFace: "Verdana", color: "F08050",
    bold: true, margin: 0
  });
  // Date (right of center)
  slide.addText(dateStr, {
    x: 7.47, y: 5.16, w: 1.61, h: 0.23,
    fontSize: 6, fontFace: "Verdana", color: "F08050",
    align: "right", margin: 0
  });
  // Page number (far right) — uses pptxgenjs slide number placeholder
  slide.slideNumber = {
    x: 9.11, y: 5.16, w: 0.61, h: 0.23,
    fontSize: 6, fontFace: "Verdana", color: "F08050"
  };
}

function addLogo(slide, logoPath) {
  slide.addImage({ path: logoPath, x: 8.76, y: 0.29, w: 0.85, h: 0.23 });
}

function addFazit(slide, fazitText, yOffset = 0) {
  const baseY = 3.86 + yOffset;
  // "Fazit" label — sits above the body text
  slide.addText("Fazit", {
    x: 0.39, y: baseY, w: 1.0, h: 0.22,
    fontSize: 12, fontFace: "Open Sans", color: "F08050",
    bold: true, margin: 0, valign: "bottom"
  });
  // Decorative chevrons — left margin, vertically centered with body text
  // Orange chevron (large, behind)
  slide.addShape(pres.shapes.CHEVRON, {
    x: 0.27, y: baseY + 0.28, w: 0.17, h: 0.46,
    fill: { color: "F08050" }, line: { type: "none" }
  });
  // Gray chevron (small, overlapping in front)
  slide.addShape(pres.shapes.CHEVRON, {
    x: 0.22, y: baseY + 0.34, w: 0.11, h: 0.35,
    fill: { color: "A5A5A5" }, line: { type: "none" }
  });
  // Fazit body text — starts below the label, indented past chevrons
  slide.addText(fazitText, {
    x: 0.50, y: baseY + 0.26, w: 9.11, h: 0.72,
    fontSize: 7, fontFace: "Verdana", color: "000000",
    margin: 0, valign: "top", align: "left",
    shrinkText: true  // prevent text overflow
  });
}

function addSource(slide, sourceText) {
  slide.addText(sourceText, {
    x: 0.39, y: 4.95, w: 9.21, h: 0.2,
    fontSize: 5, fontFace: "Verdana", color: "000000",
    italic: true, align: "right", margin: 0
  });
}

function addInfoBox(slide, text, x, y, w, h) {
  // Background
  slide.addShape(pres.shapes.RECTANGLE, {
    x, y, w, h,
    fill: { color: "F0EDEB" }, line: { type: "none" }
  });
  // L-bracket: top-left vertical bar
  const bracketW = 0.06;
  const bracketLen = Math.min(0.5, h * 0.4);
  slide.addShape(pres.shapes.RECTANGLE, {
    x, y, w: bracketW, h: bracketLen,
    fill: { color: "E3DFDA" }, line: { type: "none" }
  });
  // L-bracket: top-left horizontal bar
  slide.addShape(pres.shapes.RECTANGLE, {
    x, y, w: Math.min(0.5, w * 0.15), h: bracketW,
    fill: { color: "E3DFDA" }, line: { type: "none" }
  });
  // L-bracket: bottom-right vertical bar
  slide.addShape(pres.shapes.RECTANGLE, {
    x: x + w - bracketW, y: y + h - bracketLen, w: bracketW, h: bracketLen,
    fill: { color: "E3DFDA" }, line: { type: "none" }
  });
  // L-bracket: bottom-right horizontal bar
  slide.addShape(pres.shapes.RECTANGLE, {
    x: x + w - Math.min(0.5, w * 0.15), y: y + h - bracketW, w: Math.min(0.5, w * 0.15), h: bracketW,
    fill: { color: "E3DFDA" }, line: { type: "none" }
  });
  // Text
  slide.addText(text, {
    x: x + 0.12, y: y + 0.1, w: w - 0.24, h: h - 0.2,
    fontSize: 7, fontFace: "Verdana", color: "000000",
    margin: 0, valign: "top", align: "left",
    shrinkText: true
  });
}
```

### Step 4: Build Each Slide by Type

For each slide the user requests, call the appropriate type function. Reference `slide-types.md` for exact positions.

### Step 5: QA

Follow the standard pptx QA process:
1. Convert to PDF + images
2. Visually inspect each slide
3. Verify: logo present, footer correct, colors match, text fits, no overlap
4. Fix issues and re-verify

## Important Notes

- **Font**: Always use **Verdana**. Exception: "Fazit" label uses **Open Sans** 12pt bold, color `F08050`.
- **Font QA caveat**: Verdana and Open Sans are **not installed** in the LibreOffice QA environment. The preview renders with substitute fonts that have different character widths. Always add `shrinkText: true` on text-heavy boxes and size containers with ~10% extra slack. Don't trust pixel-perfect text-fit in QA for these fonts.
- **Text overflow protection**: Always set `shrinkText: true` on body text boxes, info boxes, description columns, and Fazit text. For very long content, consider splitting across two slides rather than shrinking below 6pt.
- **Text justification**: Body text uses `align: "justify"` where possible.
- **Colors**: Never deviate from the palette. The orange `F08050` is the brand color.
- **Slide size**: Always 10" × 5.625" (LAYOUT_16x9).
- **Tables**: For financial data, use native pptxgenjs tables with the specified header/row coloring. Always set `fontFace: "Verdana"` on the table options. If the data is very complex, consider rendering as an image.
- **Charts**: Use native pptxgenjs charts with `chartColors: ["F08050", "303AB2"]` as the primary series colors.
  - For **bar charts**: use `dataLabelPosition: "outEnd"` and `dataLabelFontSize: 5`.
  - For **line charts with close values**: avoid `showValue: true` (data labels overlap). Use a legend (`showLegend: true, legendPos: "b"`) instead, or set `dataLabelPosition: "t"` with reduced font size.
  - Always set `catGridLine: { style: "none" }` and `valGridLine: { color: "D9D9D9", size: 0.5 }`.
- **L-bracket decoration**: Do **not** use `pres.shapes.CORNER` for L-brackets — it renders as a filled triangle, not an L-shape. Instead, build L-brackets from two thin `RECTANGLE` shapes (one vertical, one horizontal) at each corner. The `addInfoBox` helper implements this correctly.
- **Fazit chevrons**: The decorative chevrons sit to the **left** of the Fazit body text, vertically centered. The "Fazit" label sits above the body text. The `addFazit` helper implements this correctly.
- **The user references types by number or name** — e.g., "Use Type 6 for the DCF slide" or "Make slide 3 a Chart + Info Box layout."
- **Logo**: Must appear on every slide at the exact position specified.
- **Footer**: Must appear on every slide with the report name, date, and page number. The `addFooter` helper sets the `slideNumber` property automatically.
