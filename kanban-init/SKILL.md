---
name: kanban-init
description: Initialize the markdown-backed kanban board at docs/project/ (backlog.md, next.md, doing.md, done.md). Use when the user asks to set up, initialize, or reset the project kanban board, or when another kanban-* skill needs the board to exist first.
---

# Kanban Init

Creates the four kanban column files under `docs/project/` if they don't already exist. Idempotent: never overwrite a file that already exists, even if its content looks different from the template below.

## Files and format

Create `docs/project/backlog.md`, `docs/project/next.md`, `docs/project/doing.md`, `docs/project/done.md`. Each file:

1. Starts with a top-level heading matching the column name (`# Backlog`, `# Next`, `# Doing`, `# Done`).
2. Followed by an HTML comment documenting the convention:
   ```
   <!--
   Kanban task file. One task per line, GitHub-flavored checklist:
     - [ ] [LABEL] [LABEL] Task description
   Labels are freeform bracketed tags (e.g. [BUG], [STUCK], [v0.5.6]) — zero or more,
   immediately after the checkbox. Tasks move backlog -> next -> doing -> done.
   See .claude/skills/kanban-* for skills that manage this board.
   -->
   ```
   (For `done.md`, the example checkbox in the comment should be `- [x]` instead of `- [ ]`, and the second line reads "Tasks land here checked off once complete." instead of the move-order sentence.)
3. A blank line, then the checklist items go below (empty on first init).

## Steps

1. Check whether `docs/project/` exists; create it if not.
2. For each of the four files, check if it already exists. If it exists, leave it untouched and note that it was already present. If it doesn't exist, write it with the template above.
3. Report back which files were created and which already existed.
