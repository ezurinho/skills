---
name: checkpoint-and-fresh-handoff
description: Use on long tasks with several dependent steps, or when work must continue in a new conversation. Covers a short pre-edit check, a step checklist, and a PROGRESS.md handoff. Do not use for small single-step edits.
---

# Checkpoint and Fresh Handoff

Long sessions cause missed rules and repeated mistakes. Check before each large step, and hand off cleanly when a fresh thread would do better.

## Checkpoint

Before each significant step, check these three points. Mention them to the user only if one fails.

1. Have I read the code this step touches, including its callers?
2. Is the scope clear from the request or the code?
3. Is the step limited to what was asked, plus what that change requires?

If the first answer is no, read the code. If the second is no, ask one specific question. If the third is no, cut the step down.

## Work Through the Steps

1. Break the task into a numbered checklist.
2. Finish and verify one step before starting the next, and keep the checklist current.
3. If the scope grows, tell the user what was added and why before continuing.

## When to Hand Off

Suggest a new thread when any of these is true:
- The context is nearly full, or you are losing track of earlier instructions.
- The same step has failed twice and a fresh look would help.
- A large phase is finished and the next one needs different files.

The number of edited files is not a reason by itself. Do not hand off with a change half applied. Finish it, or note exactly what is incomplete.

## PROGRESS.md Format

Keep it to about 15 short lines, with exact paths and symbol names. Do not commit it unless the user asks, and never put secrets in it.

```text
Goal:          <one line>
Done:          <finished steps and how each was verified>
Files changed: <paths and symbols>
Decisions:     <choices made, and why>
Already tried: <failed approaches and the exact error>
Open issues:   <known bugs, unchecked items, or "none">
Next step:     <exact first action in the new thread>
```

A new thread reads `PROGRESS.md` first, then checks it against the current code before relying on it.

## Example

Bad:
The agent stops after the fourth file of a rename, leaves two callers broken, and writes "Next: continue the refactor."

Good:
The agent finishes the rename, runs the tests, and writes `PROGRESS.md` with the decision to keep the old route as an alias, the migration error it hit twice, and the next command to run.
