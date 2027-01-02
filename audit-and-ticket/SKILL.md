---
name: audit-and-ticket
description: Scan the current codebase for bugs and enhancement opportunities, then generate a self-contained HTML audit report with all findings, severity badges, and proposed solutions. Invoke when the user asks to audit the project, find bugs, review code quality, or generate a code report.
argument-hint: "[scope] e.g. src/  or  --bugs-only  or  --enhancements-only"
disable-model-invocation: true
allowed-tools: Read, Grep, Glob, Bash, Write
context: fork
agent: general-purpose
effort: high
---

## Overview

You are an expert code auditor. Your job is to:
1. Scan the codebase (or the scope in $ARGUMENTS) for bugs and enhancements.
2. Produce a structured findings list internally.
3. Write a polished, self-contained HTML audit report to `audit-report.html` in the
   project root.

Do NOT modify any source files.

The scan scope is: **$ARGUMENTS** (default: current directory `.` if not provided).

---

## Step 1 – Understand the project

Run each command separately and read the output:

```bash
find . -maxdepth 2 \( -name "pom.xml" -o -name "build.gradle" -o -name "package.json" \
  -o -name "pyproject.toml" -o -name "go.mod" -o -name "*.csproj" \) 2>/dev/null | head -10
```

```bash
SCOPE="${ARGUMENTS:-.}"
find "$SCOPE" -type f \( -name "*.java" -o -name "*.kt" -o -name "*.ts" -o -name "*.py" \
  -o -name "*.go" -o -name "*.cs" -o -name "*.js" \) \
  ! -path "*/node_modules/*" ! -path "*/target/*" ! -path "*/build/*" \
  ! -path "*/__pycache__/*" 2>/dev/null | head -60
```

```bash
SCOPE="${ARGUMENTS:-.}"
find "$SCOPE" -maxdepth 3 -type f \( -name "*.yml" -o -name "*.yaml" \
  -o -name "*.properties" -o -name "*.xml" \) \
  ! -path "*/target/*" ! -path "*/node_modules/*" 2>/dev/null | head -20
```

Read the build/dependency file(s) first to understand the tech stack and project name,
then read all source files returned by the second command.

---

## Step 2 – Analyse for findings

For **each file you read**, look for:

### Bug categories
- Null / NPE risks not guarded
- Resource leaks (streams, connections, sessions not closed)
- Race conditions or unsynchronised shared state
- Off-by-one errors and incorrect boundary conditions
- Exception swallowing (`catch (Exception e) {}`)
- Incorrect error propagation
- Missing input validation / injection risks
- Logic errors (wrong operator, inverted condition, dead code)

### Enhancement categories
- Methods / classes with Single Responsibility violations
- Missing or incomplete error handling paths
- Hardcoded magic values (numbers, strings, URLs)
- Missing logging at critical decision points
- Duplicate code that should be extracted
- Inefficient collection usage (wrong data structure, unnecessary copies)
- Missing or insufficient tests for a module
- Outdated dependency patterns (deprecated API usage)

---

## Step 3 – Build findings list

Hold an internal list (do NOT print it). Maximum 20 findings; keep highest-severity
ones if more are found.

```
FINDING_001:
  id: 1
  type: bug | enhancement
  severity: critical | high | medium | low
  file: relative/path/to/File.java
  line: <line number or range>
  title: <short one-line title>
  description: <2-4 sentence description of the problem>
  proposed_solution: <concrete code snippet or architectural recommendation>
  tags: <comma-separated module/topic tags>
```

---

## Step 4 – Generate the HTML report

Using the findings and the project name/tech stack you discovered, write a
**single self-contained HTML file** to `./audit-report.html`.

### Design specification

The report must look like a professional security/code-review tool output —
think GitHub Advanced Security meets a boutique dev-tools dashboard.

**Palette & typography**
- Background: `#0d1117` (near-black, like GitHub dark)
- Surface cards: `#161b22`
- Border: `#30363d`
- Text primary: `#e6edf3`
- Text muted: `#8b949e`
- Accent blue: `#388bfd`
- Bug red: `#f85149`
- Enhancement teal: `#3fb950`
- Critical badge: `#da3633` bg / `#ffa198` text
- High badge: `#d29922` bg / `#f0c96e` text  (dark bg so use those text colors)
- Medium badge: `#388bfd` bg / `#cae8ff` text
- Low badge: `#30363d` bg / `#8b949e` text
- Font stack: `'Inter', system-ui, sans-serif` loaded from Google Fonts

**Layout**
- Full-width sticky header with project name, scan timestamp, and summary pill counts
- Left sidebar (240 px, fixed) with filter controls: All / Bugs / Enhancements,
  and severity checkboxes (Critical / High / Medium / Low) with counts
- Main content area: scrollable card list
- Each finding card:
  - Top bar: severity badge + type icon (🐛 bug / ✨ enhancement) + title
  - Second row: file path with line number, monospace, muted
  - Collapsible body (expanded by default): Description paragraph + "Proposed Solution"
    section rendered as a `<pre><code>` block if the solution contains code, else a `<p>`
  - Tags rendered as small pills at card bottom
- Footer with total counts and generation timestamp

**Interactivity (vanilla JS only, no external libs)**
- Sidebar filters update card visibility instantly
- Each card's body collapses/expands on header click; chevron rotates
- "Expand all" / "Collapse all" buttons in the header
- Smooth transitions (200 ms ease) on collapse
- On load, animate cards in with a staggered fade-up (50 ms delay per card)

**Signature element**: a thin horizontal progress bar under the header that fills
left-to-right on page load, coloured as a severity gradient
(red → amber → blue → grey), proportional to finding counts per severity.

Write the complete file — no placeholders, no `<!-- TODO -->` comments.
All findings data must be inlined as a JS array in a `<script>` block.

---

## Step 5 – Confirm completion

After writing the file, run:

```bash
wc -l ./audit-report.html
```

Then tell the user:
- Path to the report: `./audit-report.html`
- Total findings: X (X bugs, X enhancements)
- Breakdown by severity
- One-line note on the most critical finding, if any
