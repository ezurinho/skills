---
name: fix-improve-prompts
description: "Fix, improve, rewrite, or optimize existing text, code, SQL, designs, or any other content the user provides. Use this skill whenever the user asks Claude to rewrite, fix, improve, clean up, optimize, refactor, debug, or upgrade something they've already created. Trigger on phrases like: \"rewrite this\", \"fix this\", \"improve this\", \"make this better\", \"optimize this query\", \"clean up this code\", \"make this clearer\", \"edit this paragraph\", \"refactor this function\", \"this isn't working — fix it\". Also trigger when the user pastes content and asks for any form of upgrade or correction. This skill produces targeted, high-quality rewrites with clear explanations of what changed and why — use it for any fix/improve/rewrite task across writing, code, data, and design."
---

# Fix / Improve / Rewrite Prompts Skill

This skill covers prompts that upgrade, debug, or refactor existing content — one
of the most-used prompt patterns in developer and productivity communities.

---

## Deliverable Types

| Type | Trigger Examples |
|---|---|
| **Writing / prose** | "Rewrite this to be clearer", "make this more concise", "fix the tone" |
| **Code** | "Fix this bug", "refactor this function", "make this more readable" |
| **SQL / queries** | "Optimize this query", "fix this JOIN", "rewrite for performance" |
| **Prompts** | "Improve this prompt", "rewrite this to get better AI output" |
| **Emails / docs** | "Make this email more professional", "tighten this proposal" |
| **Architecture / design** | "Improve this system design", "what would you change here" |

---

## Core Technique

### Step 1 — Diagnose before fixing

Before producing the rewrite, briefly name what's wrong or suboptimal:
- For **prose**: clarity issues, passive voice, redundancy, tone mismatch
- For **code**: logic bugs, inefficiency, readability, naming, error handling
- For **SQL**: missing indexes, N+1 patterns, suboptimal joins, unreadable structure
- For **prompts**: vague instructions, missing context, no output format specified

### Step 2 — Produce the improved version

Output the fixed/rewritten content clearly, separated from the original.
- Use a header like `## Rewritten Version` or `## Fixed Code`
- For code: use proper syntax highlighting
- For prose: show the full rewritten text, not inline diffs

### Step 3 — Explain the changes

After the output, provide a concise changelog:
- **What changed**: list the specific changes made
- **Why**: one-line rationale per change
- Keep this tight — 3–7 bullet points is ideal

### Step 4 — Offer variants if relevant

When there are meaningful trade-offs, offer 2 versions:
- e.g., "Here's a concise version and a more detailed version"
- e.g., "Here's a readable version and a performance-optimized version"

---

## Output Standards by Type

### Writing / Prose Rewrites
- Preserve the author's voice unless asked to change it
- Default improvements: remove redundancy, activate passive voice, tighten sentences
- If tone is specified (formal, casual, direct), match it exactly
- Show before → after for short passages

### Code Fixes & Refactors
- Fix the stated issue first, then note other problems found
- Label categories: 🔴 Bug Fix / 🟡 Refactor / 🟢 Optimization / 📝 Readability
- Don't over-engineer — match the style and complexity of the original unless asked to modernize
- Add inline comments only where non-obvious

### SQL Optimization
- Identify the performance bottleneck first (missing index, full scan, bad join order)
- Rewrite with clear formatting (one clause per line)
- Note if the fix requires a schema change (index creation, etc.)
- Explain the execution plan difference in plain language

### Prompt Rewrites
- Diagnose: vague, missing role, no output format, no constraints
- Rewrite with: clear role, specific task, output format, relevant constraints
- Show before/after side by side

---

## Example Prompt Templates (for GitHub README)

```
Rewrite this paragraph to be [clearer / more concise / more formal / more engaging]:
[PASTE TEXT]
```

```
Fix and optimize this SQL query for performance.
Explain what was wrong and what you changed:
[PASTE QUERY]
```

```
Refactor this [language] code for [readability / performance / maintainability].
Keep the same functionality. Explain each change:
[PASTE CODE]
```

```
Improve this prompt so it gets better AI output.
Current prompt: [PASTE PROMPT]
Goal of the prompt: [WHAT IT SHOULD DO]
```

```
Rewrite this email to be more [professional / concise / persuasive].
Keep the same core message:
[PASTE EMAIL]
```

```
This code isn't working. Fix it and explain what was wrong:
Expected behavior: [DESCRIPTION]
Error / wrong output: [ERROR MESSAGE OR DESCRIPTION]
[PASTE CODE]
```

---

## Quick Reference Card

| Use Case | Prompt Starter |
|---|---|
| Prose rewrite | "Rewrite this to be [clearer/concise/formal]: [paste]" |
| Code refactor | "Refactor this [lang] code for [goal]. Explain changes: [paste]" |
| Bug fix | "Fix this — expected: [X], actual: [Y]: [paste code]" |
| SQL optimization | "Optimize this SQL for performance. Explain what was slow: [paste]" |
| Email improvement | "Rewrite this email to be more [tone]: [paste]" |
| Prompt upgrade | "Improve this prompt. Goal: [X]. Current prompt: [paste]" |
| Design critique + fix | "Improve this system design. Tell me what you'd change and why" |
