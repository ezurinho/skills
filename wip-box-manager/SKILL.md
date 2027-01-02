---
name: wip-box-manager
description: Use this skill when tracking multiple ongoing tasks in Obsidian across sessions and harnesses (Codex, Gemini CLI, Claude Code). It manages WIP registration, list view, handoff updates, resume context, and task closure/drop using TASKS/WIP, TASKS/DONE, and TASKS/DROPPED with YAML frontmatter plus Markdown. Do not use it for single-session ad-hoc notes or generic todo lists without handoff/resume needs.
---

# WIP Box Manager

Use this skill when the user wants durable multi-task tracking with session-to-session handoff.

## Trigger Scope

Use this skill for:

- adding current work into an active task list
- saving current progress so the next session can resume immediately
- listing all ongoing tasks (WIP BOX)
- completing a task and removing it from WIP
- dropping a task and removing it from WIP
- resuming a task from saved context

Do not use this skill for:

- one-off scratch notes without resume intent
- daily planning that does not require persistent task cards
- issue tracker-only updates with no Obsidian task state

## Inputs Required

- task title
- task working directory
- goals list

Preferred:

- done list
- todo list
- handoff summary
- next actions

## Workflow

1. Normalize user intent to canonical commands:
   - `wip add`
   - `wip list`
   - `wip handoff`
   - `wip resume`
   - `wip done`
   - `wip drop`
   - Korean phrase mapping:
     - "진행중일에 넣기" -> `wip add`
     - "하고 있던일 모두 보기", "WIP BOX" -> `wip list`
     - "handoff 저장" -> `wip handoff`
     - "이어하기", "재개" -> `wip resume`
     - "완료하기", "DONE BOX로 이동" -> `wip done`
     - "중단하기", "DROPPED BOX로 이동" -> `wip drop`
2. Resolve vault root from `OBSIDIAN_VAULT_PATH`.
3. Use `TASKS` as the task root under the vault.
4. Ensure directories exist:
   - `TASKS/WIP`
   - `TASKS/DONE`
   - `TASKS/DROPPED`
5. For `wip add`, create `TASKS/WIP/<task_id>.md` from the template in `references/task-template.md`.
6. For `wip handoff`, update the existing WIP file:
   - refresh `done`, `todo`, `last_updated`
   - update `## Handoff` and `## Next Actions`
7. For `wip list`, read all markdown files in `TASKS/WIP` and return a concise WIP BOX summary.
8. For `wip resume`, read one task file and return immediate restart context from frontmatter + handoff sections.
9. For `wip done` or `wip drop`, move the file out of `TASKS/WIP` into the target folder and update:
   - `status`
   - `last_updated`

## Output Contract

Produce:

- command result in one short paragraph or up to 3 bullets
- task id and file path
- updated status (`WIP`, `DONE`, `DROPPED`)
- for list: WIP BOX entries with title, workdir, last_updated
- for resume: goals, done, todo, and next actions

## Constraints

- keep task storage format as YAML frontmatter + Markdown body
- task id format: `slug-YYYY-MM-DD`
- status values are only `WIP`, `DONE`, `DROPPED`
- use Asia/Seoul date (`YYYY-MM-DD`) for `start_date` and `last_updated`
- never leave ambiguous status after move operations
- if target file is missing, report explicitly instead of guessing

## Fallback Behavior

- if `OBSIDIAN_VAULT_PATH` is unavailable, ask for vault path before proceeding
- if a task file is malformed, preserve original content and report which required fields are missing
- if duplicate `task_id` exists on add, append a numeric suffix (`-2`, `-3`, ...)

## References

- `references/task-template.md`
