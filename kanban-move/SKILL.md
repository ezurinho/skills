---
name: kanban-move
description: Move a task between columns on the markdown-backed kanban board (backlog/next/doing/done) in docs/project/. Use when the user asks to move, advance, start, or finish a task — e.g. moving something from backlog to next, into doing, or marking it done.
---

# Kanban Move

Moves a task line between the four kanban column files under `docs/project/`.

Valid columns, in order: `backlog`, `next`, `doing`, `done` (files `backlog.md`, `next.md`, `doing.md`, `done.md`).

If any target file doesn't exist yet, run the `kanban-init` skill's steps first, then continue.

## Steps

1. Identify the task the user means (a description fragment, e.g. `"Fix login crash"`) and the target column they want it moved to.
2. Search all four files for a checklist line whose description text contains that fragment (case-insensitive substring match is fine).
   - If no line matches, tell the user you couldn't find a matching task and stop — don't guess or create one.
   - If more than one line matches, list the matches (with their current column) and ask the user to clarify which one they mean — don't guess.
3. Remove the matching line from its current (source) file.
4. Append the line to the target file's checklist:
   - If moving **into** `done.md`, change its checkbox from `- [ ]` to `- [x]`.
   - If moving **out of** `done.md` into any earlier column, change its checkbox from `- [x]` back to `- [ ]`.
   - Otherwise leave the checkbox state as-is.
   - Keep the labels and description text unchanged.
5. Write both files back (source with the line removed, target with the line appended), preserving each file's heading/comment.
6. Confirm to the user what moved and between which columns (e.g. "Moved '[BUG] Fix login crash' from backlog → doing").
