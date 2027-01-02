---
name: kanban-show
description: Display the current markdown-backed kanban board (backlog/next/doing/done) from docs/project/, as a card-based HTML board opened in the browser (default) or as text in chat. Use when the user asks to see, show, view, display, print, or open the kanban board, project status, or task board. Accepts an optional web|console argument.
---

# Kanban Show

Renders the current state of the kanban board from `docs/project/backlog.md`, `next.md`, `doing.md`, `done.md`.

If any of the four files don't exist yet, run the `kanban-init` skill's steps first (create them empty), then continue.

## Parsing

For each file, read it and extract checklist lines matching `- [ ]` or `- [x]` at the start of a line (ignore the heading and HTML comment). For each line:
- Note whether it's checked.
- Extract all leading `[...]` bracket tokens as labels (there may be zero, one, or several, e.g. `[BUG] [v0.5.6]`).
- The remaining text after the labels is the task description.

## Choosing a mode: web or console

Determine the mode in this priority order:
1. An explicit `web` or `console` argument passed to the skill invocation.
2. Natural-language cues in the request: words like "text", "console", "print", "in chat" mean console; words like "visual", "web", "browser", "open" mean web.
3. Otherwise, default to **web**.

The two modes are mutually exclusive — run only one per invocation.

## console mode: terminal text board

Print a compact 4-column view, one section per column in order Backlog, Next, Doing, Done. For each column, list its tasks with labels inline, e.g.:

```
BACKLOG
- [BUG] [v0.5.6] Fix login crash on Safari
- [STUCK] Waiting on API key from vendor

NEXT
(none)

DOING
- [v0.6.0] Add dark mode toggle

DONE
- [x] Set up repo scaffolding
```

If a column has no tasks, print `(none)` under its heading instead of an empty list. Don't generate or touch `docs/project/board.html` in this mode.

## web mode: card-based HTML board

1. Read the template at `references/board-template.html` (relative to this skill).
2. Build a JSON array of the parsed tasks, one entry per task, in this shape:
   ```json
   [{ "column": "backlog", "checked": false, "labels": ["BUG", "v0.5.6"], "text": "Fix login crash on Safari" }]
   ```
   `column` is one of `backlog`/`next`/`doing`/`done` (lowercase); `checked` mirrors `- [x]`; `labels` are the bracket tokens with brackets stripped; `text` is the remaining description.
3. In the template, replace the placeholder line
   ```
   const BOARD_DATA = /*BOARD_DATA*/[]/*BOARD_DATA*/;
   ```
   with the same line but the JSON array substituted for `[]` (keep the `/*BOARD_DATA*/` markers so future regeneration can find the line again). Do not touch anything else in the template — it's a self-contained single-file page (no CDN, no external fetches) with its own search behavior already wired up.
4. Write the result to the fixed path `docs/project/board.html`, overwriting it if it already exists.
5. **First time in this conversation the file is created/opened:** open it in the user's default browser with a shell command appropriate to their OS (`xdg-open docs/project/board.html` on Linux, `open docs/project/board.html` on macOS, `start docs/project/board.html` on Windows).
6. **On later regenerations in the same session:** don't re-open a new tab — tell the user the file was regenerated and to hard-refresh the already-open tab to see the new state.
7. In chat, reply with one short confirmation line only — e.g. "Board opened in browser — 5 tasks across 4 columns." — not the full text board.
8. Mention that `docs/project/board.html` is a generated snapshot, not source of truth — safe to `.gitignore` if they don't want it tracked in version control.
