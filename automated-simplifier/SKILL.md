---
name: automated-simplifier
description: "Scans code, commits, or diffs and refactors for simplicity: strips verbose, redundant, or narrating comments; flattens needless indirection; reduces nesting; removes dead code and speculative abstraction — while provably preserving behavior. Trigger when the user asks to \"simplify,\" \"clean up,\" \"declutter,\" \"reduce noise in,\" or \"refactor for readability\" code, asks to remove unnecessary/AI-generated/obvious comments, asks to make code \"more readable\" or \"less verbose,\" or wants recent commits tidied before merge. Also appropriate as a final pass over large AI-generated code the user is about to keep. Do NOT trigger for performance optimization, feature changes, bug fixing, or when the user wants comments/docs ADDED."
---

# Automated Simplifier

Verbose code hides bugs and taxes every future reader. This skill is a behavior-preserving simplification pass: it removes comment noise, dead weight, and needless indirection, and reports every change so the user can verify nothing of value was lost. The prime directive: **the code must do exactly what it did before — only the reading experience changes.**

## Scope of a simplification pass

### 1. Comment triage
Classify every comment, then act:

**Delete:**
- Narration of the obvious: `i += 1  # increment i`, `// loop over users` above `for user in users`
- Restating the signature: `# takes a list and returns a dict` when the type hints already say so
- Zombie code: commented-out blocks (version control remembers them)
- Changelog comments: `// modified 2023-04-01 by JP` (that's what git blame is for)
- Section banners that a blank line or function extraction would replace
- AI-generated filler: `# Here we define the main function`, `# Import necessary libraries`

**Keep (never delete these):**
- **Why** comments: rationale, links to issues/specs, "counterintuitive on purpose because…"
- Warnings about non-obvious hazards: `# order matters: X must run before Y acquires the lock`
- Workaround markers with context: `# upstream bug: https://... — remove when fixed`
- License headers, copyright, linter/type-checker pragmas (`# noqa`, `// eslint-disable` — verify they're still needed before touching)
- Public API docstrings — *trim* them to accurate essentials rather than deleting; keep param/return docs where the signature isn't self-explanatory

**Convert:** a comment explaining *what* a block does is a naming failure — extract the block into a well-named function or rename the variable, then delete the comment. `# check if user is eligible` above six lines becomes `if is_eligible(user):`.

### 2. Structural simplification (behavior-preserving only)
- **Flatten nesting:** guard clauses / early returns instead of arrow-shaped if-pyramids
- **Remove dead weight:** unreachable branches, unused variables/imports/parameters, functions with zero callers (confirm with a search before deleting)
- **Collapse needless indirection:** single-use wrappers that add no meaning, single-implementation interfaces built "for flexibility" no one asked for, config for values that never vary
- **Simplify expressions:** `if x == True:` → `if x:`, `len(xs) > 0` → `xs`, redundant else-after-return, double negatives
- **Deduplicate:** extract genuinely repeated logic — but only when the copies are truly the same concept; near-duplicates that will diverge should stay separate
- **Use idioms** the codebase already uses (comprehensions, early destructuring) — match local convention, don't import your own style

### 3. What this pass never does
- Change behavior, output, error messages, log lines, or public API signatures
- Performance work, feature work, or bug fixing — if you spot a bug, **report it in the notes without fixing it** (fixing changes behavior; the user decides)
- Reformat wholesale or fight the project's established style
- Golf the code: fewer characters is not the goal; fewer things the reader must hold in their head is. If a clever one-liner is harder to read than the three lines it replaced, keep the three lines.

## Procedure

1. **Establish the target.** Files given directly, or — for "clean up my recent commits" — inspect the repo (`git log`, `git diff <range>`) and enumerate the changed files. Confirm scope with the user if it exceeds ~10 files.
2. **Detect the safety net.** Look for tests, type checkers, linters. Note whether they exist and run them *before* changing anything to get a baseline (a pre-existing failure must not be attributed to the simplification).
3. **Simplify file by file**, applying the triage above. Prefer many small obviously-safe edits over one heroic rewrite.
4. **Verify.** Re-run tests/type-checks/linters and compare to baseline. No safety net? Say so explicitly, restrict yourself to the lowest-risk changes (comments, dead imports, formatting-adjacent), and flag riskier candidates as suggestions instead of applying them.
5. **Report.**

```
## Simplification Report

**Files touched:** N   **Lines:** -X / +Y   **Comments removed:** Z

### Changes by category
- Comment noise removed: {count, one representative example}
- Dead code deleted: {what and why it was provably dead}
- Structure flattened: {functions where nesting/indirection dropped}
- Comments converted to names: {examples of extraction/renames}

### Deliberately kept
{comments or oddities that look removable but aren't — with the reason}

### Flagged, not touched
{suspected bugs, risky candidates lacking test coverage, near-duplicates
left un-merged — for the user to decide}

### Verification
{tests/linters run, before vs. after result}
```

## Operating rules

- When deletion confidence is below ~90% for a specific comment or branch, keep it and put it in "Flagged" — asymmetric loss: deleting a load-bearing warning costs far more than leaving one stale comment.
- Respect domain gravity: in crypto, concurrency, financial rounding, and datetime handling, "weird" code is often load-bearing. Simplify around it, not through it, unless you can prove equivalence.
- Work on a copy or a branch when operating in a git repo; never destroy the original state.
