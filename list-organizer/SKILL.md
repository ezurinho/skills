---
name: list-organizer
description: Organizes Vikunja projects and tasks by regrouping tasks and cleaning up old or finished items. Use when the user asks to organize, tidy, clean up, group, or create a project.
---
# List organizer

## Steps
1. Retrieve the projects and relevant open tasks using the connected Vikunja MCP tools.
2. Propose changes as a table (Task | From project | To project / Action). Possible actions:
   - Group related tasks into an existing child project of `proMX`, or create one beneath `proMX` for a distinct initiative when supported by the MCP tools
   - Keep all other tasks directly in `proMX`; never create or move tasks into a top-level project outside `proMX`
   - Mark tasks as completed only when the user asks
   - Flag stale tasks (no due date, older than 30 days) for review
3. Ask for confirmation before applying any change.
4. Apply approved changes with the available Vikunja MCP tools. If moving a task is unsupported, explain that before proposing a recreate-and-delete workaround; never delete the original without explicit confirmation.
5. Summarize what changed.

## Rules
- Never delete projects or tasks without explicit confirmation.
- Don't rename or merge the user's existing projects unless asked.