---
name: kanban-add
description: Add a new task to the markdown-backed kanban board (docs/project/). Use when the user asks to add, create, or log a new task, bug, or item to the backlog (or to another column if they say so explicitly).
---

# Kanban Add

Appends a new checklist task line to a kanban column file under `docs/project/`.

If the target file doesn't exist yet, run the `kanban-init` skill's steps first, then continue.

## Determining target and content

- **Target column**: `backlog.md` by default. Only use a different column (`next.md`, `doing.md`, `done.md`) if the user explicitly says so (e.g. "add this to doing").
- **Labels**: any `[LABEL]` tokens the user included in their request, preserved verbatim and in the order given (e.g. `[BUG]`, `[v0.5.6]`). Zero labels is fine.
- **Description**: the remaining free text describing the task.

## Steps

1. Parse the user's request into labels + description as above.
2. Read the target file.
3. Append a new line at the end of the checklist section: `- [ ] [LABEL] [LABEL] Description` (checked `- [x]` only if the target is `done.md`).
4. Write the file back, keeping the existing heading/comment/content unchanged, with the new line as the last checklist item (preserve a trailing blank line at end of file if one was already there).
5. Confirm to the user what was added and to which column.
