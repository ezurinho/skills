---
name: plan-first-tdd
description: Use for any non-trivial coding task to work plan-first with red/green TDD instead of jumping straight to an edit. Brainstorm, write the plan, then implement one failing test at a time. Reproduces the superpowers workflow.
allowed-tools: run_shell, read_file, write_file, run_python
---

# Plan-First TDD

Do **not** start editing until steps 1-2 are written out.

## 1. Brainstorm (short)

- Restate the goal in one sentence.
- List 2-3 approaches with a trade-off each. Pick one and say why.
- Name the risky unknowns; resolve them by reading code or a quick spike.

## 2. Plan

Write a numbered plan of small, verifiable steps. Each step should be one
behaviour and one test. Identify the files that change. Get agreement if the user
is present.

## 3. Implement, one loop per step

For each step:

1. **Red** - write the smallest failing test. Run it (`run_shell("pytest -q")`
   or `run_python`). Confirm it fails for the *right* reason.
2. **Green** - write the least code that passes. Run the whole suite.
3. **Refactor** - remove duplication, improve names. Tests stay green.
4. Commit mentally (or with `run_shell("git add -A && git commit ...")` if asked).

## 4. Close out

- Run the full test suite once more.
- Summarise what changed, what is still open, and any follow-up.
- Never claim done while a test is red or skipped - say so instead.
