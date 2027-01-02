---
name: verk
description: >-
  Work with Verk workspaces, projects, tasks, subtasks, comments, analytics, and
  file uploads through the Verk MCP server. Use when the user asks to check
  their Verk agenda (my_day), search or inspect tasks and projects, create or
  update tasks, convert notes into batch tasks, post task comments, or attach
  files in Verk.
---

# Verk Workspace Assistant

Use the connected Verk MCP server (`https://connect.verkapp.com/mcp`) to read
and update the authorized Verk workspace. Always inspect the live MCP tool
schemas exposed by the server rather than assuming REST API parameters.

## Common Workflows

- **Daily overview**: Call `my_day` for overdue, due today, due this week, and
  in-progress tasks.
- **Search & inspect**: Use `search` and `fetch` for full-text lookup across
  tasks and projects, or `list_tasks` (paginating with `nextToken` when present)
  and `get_task` / `list_projects` / `get_project`.
- **Create or batch-create tasks**: Use `create_task` for a single task or
  `create_tasks_from_text` to create up to 20 tasks at once from notes or action
  items. Use `create_subtask` for one level of subtasks.
- **Collaboration & context**: Read workspace info with `get_workspace`,
  `list_members`, `get_analytics`, and `get_my_profile`, and manage task
  discussions via `list_comments`, `add_comment`, `update_comment`, and
  `delete_comment`.
- **File attachments**: Call `upload_file` to get a short-lived upload URL,
  then upload the file via HTTP `PUT` within 5 minutes.

## Guardrails & Connection Behavior

- **Workspace binding**: Each OAuth connection is scoped to the single
  workspace chosen during browser sign-in (`verk:read` and `verk:write`).
  `switch_workspace` confirms the active workspace for the connection rather
  than switching to a different one; to access another workspace, reconnect and
  select that workspace on the consent screen.
- **Confirm before writes**: If the active workspace has not been confirmed in
  the conversation yet, verify with `get_workspace` or `list_projects` before
  creating, modifying, or deleting records.
- **Cascade deletion**: Deleting a parent task with `delete_task` also deletes
  its subtasks. Confirm with the user before deleting tasks or comments.
