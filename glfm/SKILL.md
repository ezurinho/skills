---
name: glfm
description: GitLab-Flavored Markdown (GLFM) syntax reference. Use when writing markdown that will be rendered by GitLab (issues, MRs, wikis, READMEs, documentation).
user-invocable: true
---

# GitLab-Flavored Markdown (GLFM)

When writing markdown for GitLab, use these conventions. GLFM extends CommonMark and GFM with GitLab-specific features.

## Alerts / Callouts

Use blockquote alert syntax (NOT `> **Note:**` style):

```markdown
> [!NOTE]
> Useful information that users should know.

> [!TIP]
> Helpful advice for doing things better.

> [!IMPORTANT]
> Key information users need to know.

> [!WARNING]
> Urgent info that needs immediate attention.

> [!CAUTION]
> Advises about risks or negative outcomes.
```

## Table of Contents

Place `[[_TOC_]]` on its own line to generate a table of contents from headings. Works in issues, MRs, epics — not in comments.

## Task Lists

```markdown
- [x] Completed
- [ ] Incomplete
- [~] Inapplicable (disabled, strikethrough)
```

The `[~]` syntax is GitLab-specific.

## Math (KaTeX)

- Inline: ``$`E = mc^2`$`` — wrap the expression in backticks *inside* the dollar
  signs. Bare `$E = mc^2$` is technically accepted by the GLFM spec but does
  **not** render reliably on GitLab.com (issues, MRs, wikis); always prefer the
  ``$`...`$`` form.
- Block: wrap in `$$` (on its own lines) or use a ```` ```math ```` code block:

````markdown
$$
\int_0^\infty e^{-x^2} dx = \frac{\sqrt{\pi}}{2}
$$

```math
\sum_{i=1}^{n} x_i
```
````

## Mermaid Diagrams

````markdown
```mermaid
graph TD
    A[Start] --> B{Decision}
    B -->|Yes| C[Action]
    B -->|No| D[Other]
```
````

Supported: flowcharts, sequence diagrams, Gantt charts, ER diagrams, class diagrams, state diagrams, git graphs, user journey diagrams.

## Footnotes

```markdown
Text with a footnote.[^1]

[^1]: Footnote content here.
```

## Description Lists

```markdown
Term
: Definition

Another term
: First definition
: Second definition
```

## Multiline Blockquotes

```markdown
>>>
Multiple paragraphs without needing
> on each line.

A second paragraph in the same quote.
>>>
```

## Front Matter

YAML (between `---`) or TOML (between `+++`) at the very start of the file. GitLab renders it in a box.

```markdown
---
title: My Document
author: Name
---
```

## Collapsible Sections

```markdown
<details>
<summary>Click to expand</summary>

Hidden content here. Blank line after `<summary>` tag is required
for markdown inside to render.

</details>
```

## GitLab References

These auto-link when rendered on GitLab:

| Syntax | Links to |
|--------|----------|
| `@username` | User profile |
| `#123` | Issue |
| `!456` | Merge request |
| `%"v1.0"` | Milestone |
| `~"bug"` or `~bug` | Label |
| `&42` | Epic |
| `$789` | Snippet |
| `abc1234` | Commit (short SHA) |
| `group/project#123` | Cross-project issue |
| `group/project!456` | Cross-project MR |

## Tables

Standard GFM pipe tables. Inside a cell, a literal `|` must be escaped as `\|`
or GitLab will treat it as a column separator and break the row. This applies
to anything pipe-like in the cell text: union types (`A \| B`), regex
alternation, shell pipelines, etc.

```markdown
| Expression   | Meaning             |
|--------------|---------------------|
| `A \| B`     | union type A or B   |
| `foo \| bar` | shell pipe foo to bar |
```

Code spans inside a cell do **not** exempt the pipe — escape it even within
backticks.

## Color Chips

Backtick-wrapped color values render as color chips on GitLab:
`` `#FF5733` `` `` `rgb(255, 87, 51)` `` `` `hsl(11, 100%, 60%)` ``

## Common Mistakes to Avoid

- **Don't use `> **Note:**`** — use `> [!NOTE]` alert syntax instead
- **Don't use `[TOC]`** — GitLab uses `[[_TOC_]]`
- **Don't emit bare `$x$` for inline math** — GitLab.com often fails to render
  it. Use ``$`x`$`` (backticks inside the dollars).
- **Don't leave unescaped `|` inside table cells** — escape every literal pipe
  as `\|`, otherwise the row splits at that cell.
- **Don't omit the blank line** after `<summary>` in collapsible sections
- **Don't use indented code blocks** — use fenced (triple backtick) with language identifier
- **Don't assume all HTML works** — GitLab sanitizes HTML; `<details>`, `<summary>`, `<br>`, `<sub>`, `<sup>` are safe
- **Don't use bare URLs for videos** — use `![Video](url)` image syntax for video embeds

## Local Tooling

- **Render locally:** `bin/glfm-render <file.md>` (comrak with all GLFM extensions)
- **Lint:** `markdownlint-cli2 <file.md>` (configured in `.markdownlint-cli2.yaml`)
- **Mermaid to SVG:** `mmdc -i diagram.mmd -o diagram.svg`
- **Emacs preview:** `C-c C-c p` in md-ts-mode or markdown-mode
