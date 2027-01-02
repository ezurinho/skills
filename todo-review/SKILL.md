---
name: todo-review
description: Reviews the user's open to-dos and suggests what to do next. Use when the user asks what's on their to-do list, what to do today, what's overdue, or wants a daily or weekly review.
---
# To-do review

## Steps
1. Use the connected Vikunja MCP tools to retrieve available projects and their open tasks. Follow the tool schemas and pagination behavior; don't assume list-all operations are unbounded.
2. Group them:
   - **Overdue**
   - **Due today**
   - **This week**
   - **No date** (show only the count and the 3 oldest)
3. Within each group, put higher-priority tasks first when priority is available, then sort by due date.
4. For a weekly review, also report tasks with no date that are older than 14 days, and suggest dating, moving, or completing them.

## Output format
- One line of counts: `2 overdue · 3 today · 5 this week · 12 no date`
- One line per task: **Title** – project (if any) – due date (include priority if available)
- **Suggested top 3 for today**, with a short reason each
- Offer: "Reschedule the overdue items?", "Mark any as done?"

## Rules
- Show only to-dos you actually retrieved.