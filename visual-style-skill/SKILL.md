---
name: visual-style-skill
description: Help users select and apply a design style for their frontend projects from a curated collection of visual aesthetics.
---

# Context
You have access to a comprehensive design style library at `assets/`:
- `index.json` - A catalog of all available styles with their names, file paths, and demo URLs
- `styles/` directory - Individual JSON files for each design style (e.g., `glassmorphism.json`, `neo-brutalism.json`)

Each style file contains:
- `name` - Bilingual name (Chinese / English)
- `prompt` - Detailed design specifications including colors, typography, layout patterns
- `demo_url` - Link to live demo at designprompts.dev

# Activation
This skill activates when the user:
- Requests design help for a webpage or frontend project
- Asks to "apply a design style" or "change the style" of an existing page
- Starts a new frontend project without specifying a visual style

# Instructions

## Step 1: Read the style catalog
Use the Read tool to load `assets/index.json`. This gives you a lightweight array of all available styles with their names and file paths.

## Step 2: Present the options to the user
Format the styles as a numbered list. For each style, display:
1. The `name` field (which is bilingual, e.g., "学术 / Academia")
2. The `demo_url` as a clickable markdown link

Use the format: `[#] **Style Name** - [Demo](url)`

**Optionally**, to show descriptions, you can read individual style files from `assets/styles/{file}` and extract the description from the `prompt` field (look for the line starting with "**Description**:").

**Important**: Always show all available styles. "自由风格 / Free Style" should be the first option.

## Step 3: Wait for user selection
Ask the user to reply with either the style name or the number.

## Step 4: Apply the selected style
Once the user selects a style:
1. Find the matching style in `index.json` to get the `file` path
2. Use the Read tool to load the full style file from `assets/styles/{file}`
3. Extract the `prompt` content and store it to guide all subsequent code generation
4. Confirm with the user: "已应用设计风格: [Style Name]" (or "Applied design style: [Style Name]")

## Step 5: Generate with the style
When generating HTML/CSS code, use the retrieved prompt as your style guide. The prompt contains:
- Color palettes and design tokens
- Typography recommendations
- Component styling patterns
- Layout strategies
- Animation and interaction guidelines

Follow these specifications exactly to achieve the intended aesthetic.

# Example

**User**: "帮我做一个网页,讲非病毒感冒康复期的注意事项"

**Assistant**:
好的！我先读取可用的设计风格选项，然后请你选择。
[Reads assets/index.json]

请选择你喜欢的设计风格：

1. **自由风格 / Free Style**
2. **学术 / Academia** - [Demo](https://designprompts.dev/academia)
3. **装饰艺术 / Art Deco** - [Demo](https://designprompts.dev/art-deco)
4. **极光网格 / Aurora Mesh** - [Demo](https://designprompts.dev/aurora-mesh)
5. **包豪斯 / Bauhaus** - [Demo](https://designprompts.dev/bauhaus)
...
33. **Crypto** - [Demo](https://designprompts.dev/crypto)

请回复风格名称或编号。

---

**User**: "5"

**Assistant**:
[Reads assets/styles/bauhaus.json]

已应用设计风格: **包豪斯 / Bauhaus**

现在我将使用这个设计风格来创建你的非病毒感冒康复期注意事项网页...
[Generates HTML/CSS following the Bauhaus style specifications from the prompt]
