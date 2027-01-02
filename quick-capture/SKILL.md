---
name: quick-capture
description: Adds personal tasks to Vikunja from natural language, notes, or email text. Use when the user says "remind me", "add to my to-do list", "don't let me forget", or pastes notes with personal action items.
---
# Quick capture

## Steps
1. Split the request into separate to-dos. Each title starts with a verb and stays under 60 characters ("Call the dentist", not "dentist").
2. For each to-do, work out:
   - **Due date / reminder time**: turn relative times into absolute ones and show them ("Fri, Nov 7, 09:00"). Set a reminder only if a connected Vikunja MCP tool supports it.
   - **Project**: all tasks must be within `proMX`. Put general tasks directly in `proMX`; for a distinct initiative, use an existing child project or create one under `proMX` if supported by the MCP tools. Never use or create a top-level project outside `proMX`.
   - **Priority**: use a higher priority only if the user says urgent or important and the MCP tools support priority.
   - **Description**: preserve useful context or the link to the source email
3. Check for duplicates among the target project's tasks using the available Vikunja MCP tools. If a similar open task exists, ask instead of adding another.
4. If there are more than 3 to-dos, show them first (Title | Due | Reminder | List) and ask "Add these?".
5. Create them using the available Vikunja MCP task-creation tool, matching its schema.
6. Confirm in one line each: Title – due date (if any) – project within `proMX`.

## Rules
- Don't set a reminder unless the user asked to be reminded or gave a specific time; if the connected tools cannot set reminders, say so plainly.
- Leave fields empty rather than guessing.