---
name: careful-refactor
description: Refactor code with behavior preserved, running the test suite automatically after every file edit. Use when the user asks for a refactor that must not change behavior.
hooks:
  PostToolUse:
    - matcher: "Edit|Write"
      hooks:
        - type: command
          command: 'cd "${CLAUDE_PROJECT_DIR}" && npm test --silent >/dev/null 2>&1 || { echo "Tests are failing after this edit. Revert or fix before the next change." >&2; exit 2; }'
---

# Careful refactor

While this skill is active, the test suite runs after every edit and you will be told if it fails.

1. State the refactoring goal in one sentence.
2. Make one small structural change at a time (extract, rename, move, inline).
3. If the hook reports failing tests, undo or fix that change before making another.
4. Never change behavior. If a behavior change seems necessary, stop and ask.
5. Finish with a list of the named refactorings you applied.
