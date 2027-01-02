---
name: verify-last-change
description: Map the last change to the single minimal verification command and run it. Use after an edit to confirm the diff is sound without running the whole suite.
argument-hint: "[commit ref or file]"
allowed-tools:
  - read
  - grep
  - glob
  - exec
permissions:
  allow:
    - Exec(git)
    - Exec(npm)
    - Exec(node)
    - Exec(python)
    - Exec(pytest)
    - Exec(cargo)
    - Exec(go)
---

Verify the most recent change with the *smallest* meaningful check.

1. **Identify the change.** `git diff HEAD` / `git show` (or the file/ref
   the user names). List what actually changed: which files, which
   functions, config or code?

2. **Map diff → verification.** Pick the narrowest check that exercises
   the change:
   - test file / tested module → that test file only (e.g. `pytest path/to/test.py -x`)
   - source change → the tests covering that module, else the
     typecheck/lint for that file
   - config/manifest change → the build or config-validate command
   - docs/comment only → no verification needed; say so and stop
   Check `Makefile`, CI config, and `AGENTS.md` for the real commands;
   prefer them over generic guesses.

3. **Run it.** Show the command and its result. If it fails, report the
   failure — do not fix unless asked.

4. **Report** one line: what you ran, pass/fail, and what the check does
   *not* cover (e.g. "typecheck passed; untested runtime path in X").
