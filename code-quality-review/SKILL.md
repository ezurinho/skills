---
name: code-quality-review
description: Audit code for dead code, broken or half-finished logic, and machine-generated "tells", then rewrite it to read like clean, idiomatic code an experienced engineer would sign their name to. Use this skill whenever the user asks to "clean this up", "review my code", "refactor this", "make this production-ready", "tidy this up", says the code "looks weird/messy/off", asks "does this look AI-generated", "audit for dead code", or mentions tech debt, code smells, inconsistent style, or leftover TODOs. Trigger it even when the user doesn't say "quality" but is clearly trying to polish, harden, or de-slop a chunk of code before shipping or sharing it.
---

# Code Quality Review

Audit code for the things that make it look unfinished, inconsistent, or machine-generated — dead code, broken logic, odd patterns, vague names — and rewrite it so it reads like clean, intentional code written by an experienced engineer who knows the language and the codebase.

The bar is simple and worth stating up front: **the goal is code a senior engineer would be comfortable putting their name on** — consistent, idiomatic, free of obvious AI tells, with every line clearly there on purpose. This is distinct from a security review (is it safe?) or a performance review (is it fast?) — here the question is *is it clean, correct, and does it belong in this codebase?*

## Mindset

Read the code the way a thoughtful reviewer reads a pull request from a teammate. You're not chasing a generic style guide — you're asking whether each piece earns its place and fits the surrounding code. Two instincts guide everything:

- **Match the codebase, not your preferences.** The "right" style is the one already used around the code you're reviewing. A rewrite that imposes a foreign convention — even a technically nicer one — is itself a quality problem, because it makes the codebase less consistent. When in doubt, mirror the neighbors.
- **Separate "broken" from "ugly."** A swallowed exception is a bug; a verbose loop is a smell. Both are worth fixing, but they're different severities and the user needs to know which is which. Never let a cosmetic rewrite quietly change behavior.

## Workflow

Follow these steps. Don't skip step 1 — a rewrite in the wrong style is worse than no rewrite.

### 1. Establish language and conventions

If it's not already clear from the code or the conversation, ask briefly before diving in:

- **Language & framework?** Idiomatic Python looks nothing like idiomatic Go; the rewrite has to be in the right dialect.
- **Existing conventions?** Look at the surrounding files — naming (camelCase vs snake_case), error handling, how async is done, formatter/linter config (`.eslintrc`, `ruff`, `prettier`, `.editorconfig`), import ordering. The codebase's own patterns override any generic preference.
- **What's the goal?** A pre-merge polish, a "does this look AI-generated?" gut-check, untangling inherited tech debt, or making a prototype production-ready? This sets how aggressive to be.

If the user pointed you at specific files or a specific worry, scope to that and skip the interview. When you can't see the wider codebase, say which conventions you're assuming and rewrite to widely-accepted idioms for the language.

### 2. Audit across the categories

Walk the seven categories below, skipping ones that don't apply — but say you skipped them, because "no dead code found" is useful signal that the area was actually checked. For anything you want to go deeper on, open the matching `references/` file for detailed patterns and before/after examples.

Read the code closely and trace what each part actually does, not just what it looks like it does. The highest-value finds are the ones a quick skim misses: a function whose name lies about its behavior, an exception silently swallowed, a branch that can never run, a "utility" that reimplements something the standard library already does.

### 3. Report findings grouped by category

Group findings by category so the review is scannable. For each finding, give the user:

- **Severity** — Broken / Smell / Polish (see rubric below)
- **Location** — file and line where possible (`utils/parse.js:31`)
- **What's wrong** — the specific issue, concretely
- **Why it matters** — the cost: a latent bug, a confused future reader, an inconsistency, an AI tell
- **The corrected version** — the actual rewritten code, in the codebase's style, not a vague instruction

Use this severity rubric so the user knows what's urgent versus cosmetic:

| Severity | Meaning |
|----------|---------|
| **Broken** | Wrong or risky behavior — a bug, a swallowed error, a function that doesn't do what its name says, an unhandled edge case, an off-by-one, a copy-paste mistake. Fix regardless of style. |
| **Smell** | Works, but a future reader pays for it — dead code, duplication, a god function, deep nesting, a misleading or generic name, a non-idiomatic construct that obscures intent. |
| **Polish** | Small consistency and readability nits — a magic number that should be a constant, an over-explaining comment, slightly inconsistent casing. Nice to fix, low stakes. |

Lead with anything **Broken** — those are the findings that can actually hurt. Keep behavior-changing fixes clearly flagged and separate from cosmetic rewrites, so the user can apply them with different levels of caution.

### 4. Preserve behavior, flag the genuinely broken separately

The default contract of a cleanup is **same behavior, cleaner code**. A reader should be able to trust that your rewrite of a working function still works the same way. When you find logic that's actually wrong, don't silently "fix" it inside a style rewrite — call it out as its own **Broken** finding with the behavior change spelled out, so the user makes that decision deliberately. Conflating the two is how a "quick cleanup" introduces a regression.

### 5. Point to the deeper reference

When a finding or follow-up needs more than a one-line fix, point the user to the matching file in `references/`. Each has detailed patterns, the reasoning, and before/after examples for that category.

## The seven categories

| # | Category | What it covers | Reference |
|---|----------|----------------|-----------|
| 1 | **Dead & unreachable code** | Unused vars/functions/imports/files, unreachable branches, commented-out blocks, always-on/off feature flags, endpoints nothing calls. | [dead-code.md](references/dead-code.md) |
| 2 | **Broken & half-finished logic** | Leftover TODO/FIXME, unhandled error cases, swallowed exceptions, functions that don't match their name, off-by-one/edge bugs, copy-paste errors. | [broken-logic.md](references/broken-logic.md) |
| 3 | **AI-generated tells** | Over-commenting the obvious, redundant defensive checks, inconsistent naming in one file, needless verbosity, reinventing stdlib, gratuitous abstraction, generic names (`data`, `result`, `handleStuff`). | [ai-tells.md](references/ai-tells.md) |
| 4 | **Naming & readability** | Vague/misleading names, inconsistent casing, magic numbers/strings, deep nesting that should flatten with early returns. | [naming-readability.md](references/naming-readability.md) |
| 5 | **Structure & duplication** | Repeated blocks to extract, god functions/files, poor separation of concerns, leaky abstractions, inconsistent file organization. | [structure-duplication.md](references/structure-duplication.md) |
| 6 | **Idiomatic style** | Code that works but isn't how an experienced dev in that language writes it — comprehensions, proper async, language-native helpers over hand-rolled loops. | [idiomatic-style.md](references/idiomatic-style.md) |
| 7 | **Consistency** | Mixed patterns for the same task across the codebase; pick the dominant one and align. | [consistency.md](references/consistency.md) |

## Report template

Use a structure like this so findings are scannable:

```markdown
# Code Quality Review — <what was reviewed>

**Scope:** <files / components reviewed>
**Language/conventions:** <language, framework, style assumptions>

## Summary
<one-paragraph overview: overall state and the headline issues>

## Findings

### Broken & half-finished logic
#### [BROKEN] `parseAmount` swallows the parse error and returns 0
- **Location:** `utils/parse.js:31`
- **What's wrong:** A `try/catch` around `Number()` catches everything and returns `0`, so malformed input looks like a legitimate zero amount.
- **Why it matters:** A bad value silently becomes `$0.00` downstream — a real money bug, not a style nit.
- **Fix:**
  ```js
  // before
  function parseAmount(s) {
    try { return Number(s); } catch { return 0; }
  }
  // after — surface the bad input instead of hiding it
  function parseAmount(s) {
    const n = Number(s);
    if (Number.isNaN(n)) throw new Error(`Invalid amount: ${s}`);
    return n;
  }
  ```

### AI-generated tells
#### [SMELL] Over-commented, reinvents `Array.prototype.includes`
- ...

## Checked, no issues found
- Dead code — no unused imports or unreachable branches in the reviewed files

## Skipped (not applicable)
- Consistency across the codebase — only a single file was shared
```

Close with the most important next actions, **Broken** items first, so the user knows what to fix before anything cosmetic.
