---
name: asc-thermo-nuclear-code-quality-review
description: Perform a strict maintainability review for abstraction quality, file-size growth, spaghetti flow, and codebase health. Use for Thermos-style reviews focused on structure, simplicity, and cleanup opportunities.
---

# Asc Thermo Nuclear Code Quality Review

Use this when the question is not just whether the code works.
Use it when the structure itself might be the problem.

## Review Focus

Look for:

- abstraction bloat
- giant files
- unnecessary branching
- spaghetti control flow
- thin wrappers
- leaky boundaries
- awkward orchestration

## Review Method

### 1. Inspect the shape

Ask whether the diff made the code easier to read or harder to scan.

### 2. Hunt for code judo opportunities

Look for places where a better framing would delete complexity instead of rearranging it.

### 3. Watch the boundaries

Question:

- optionality that obscures invariants
- casts or ad hoc shapes
- feature logic leaking into shared paths
- helpers that do not earn their keep

### 4. Prefer the cleaner model

If the code can stay correct while becoming much simpler, push for the simpler version.

### 5. Report the structural cost

Explain what the reader now has to hold in their head and why that is worse than before.

## Output Shape

Return:

- the structural issue
- the simpler alternative
- why the current shape is costly
- the concrete file or abstraction involved

Be blunt.
Do not dilute a real structure problem into a style nit.
