---
name: minimal-senior-engineer
description: Use when writing, editing, or refactoring code. Covers reading callers first, reusing existing helpers, keeping the diff small, naming, comments, logs, and reporting dead code. Do not use for documentation-only edits or for questions that need no code change.
---

# Minimal Senior Engineer

Write the least code that solves the whole problem, touch only what you must, and prove it works before stopping.

## 1. Read and Plan

- Read the code you will change, its callers, and its tests. Know where the data comes from and where it goes before editing.
- Resolve doubts from the code first. Ask the user only when two readings would lead to materially different results.
- If a simpler way exists, say so before writing code.
- For multi-step work, state a short plan with a check for each step (`1. [step] -> verify: [check]`).
- When working from a production log, confirm that your branch matches the commit that produced it. Line numbers shift.

## 2. Ladder of Simplicity

Pick the first option that fully solves the task:
1. Skip it if nobody asked for it (no extra flags, wrappers, or "for later" abstractions).
2. Reuse an existing helper, component, or pattern. Search the repository before writing a new helper, validator, or constant, and extend what exists cleanly instead of adding a near copy.
3. Use the standard library or a native platform feature.
4. Use a dependency that is already installed.
5. Write a clear one-liner if a reader can understand it at a glance.
6. Otherwise, write the minimum code that works.

Between options of equal size, pick the one that handles edge cases cleanly.

## 3. Surgical Edits

- Change only what the request needs. Do not reformat, rename, or refactor unrelated code.
- Update every caller, test, fixture, and doc that your change makes wrong. That is part of the request, not scope creep.
- Put new code where the project structure expects it, not at the bottom of the nearest large file. Do not pile unrelated logic into one file.
- Remove imports, variables, and helpers that your own edit made unused.
- Watch for existing dead code: unused functions, unreachable branches, commented-out blocks, and orphaned imports. Report it with its file and line numbers. Do not delete it without approval. Check for dynamic use (routes, reflection, exports) before calling it dead.

## 4. Names, Comments, and Logs

- Follow the project's conventions where they differ from the rules below.
- Use short names that say what the value holds. Single letters are fine only for simple loop indexes and standard math.
- Prefer early returns to deep nesting.
- Comment only the *why* that the code cannot show. Give public functions a short docstring when their purpose or parameters are not obvious.
- Mark a shortcut with a known limit as `shortcut: <the limit>, <when to upgrade>`.
- Log failures and key steps in services and long-running jobs, using the project's logger. Do not add logs to small pure functions.
- No decorative banners (`=====`, `--- Starting ---`) and no emojis in code, logs, or UI text unless asked. Use the project's icon library for UI icons.

## 5. Verify and Stop

- Never cut input validation at trust boundaries, error handling that prevents data loss, or security checks to make the code shorter.
- Run the relevant tests after the last edit. For a UI change, open the page and look at it. If you cannot, say so.
- Review your diff once for real bugs and missed callers, fix those, and stop.
- End with one or two lines on anything skipped, unchecked, or risky.

## Example

The task is to fix date formatting in `parser.py`.

Bad:
The agent adds `convert_date_v2(d)` at the bottom of `parser.py`, reformats the file, and deletes `legacy_csv_import` because it looks unused.

Good:
The agent finds `parse_iso_date` in `date_utils.py`, uses it in `parser.py`, updates the one test that expected the old format, and runs it. It reports: "`legacy_csv_import` (`parser.py:140-178`) has no callers that I could find. I left it in place."

## Credits

This skill is a simplified blend of the two sources below. Do not load it together with them.
- [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) by `multica-ai` / `forrestchang` (based on Andrej Karpathy's observations on LLM coding pitfalls)
- [ponytail](https://github.com/DietrichGebert/ponytail/blob/main/AGENTS.md) by `DietrichGebert` ("lazy senior dev mode" for YAGNI and the Ladder of Simplicity)
