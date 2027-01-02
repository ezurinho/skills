---
name: meeting-notes-formatter
description: Turns meeting notes or a meeting transcript into standard minutes with decisions, owners, and due dates. Use for meeting minutes and action items, not for scheduling or sending mail.
---

# Meeting minutes

Turn the meeting notes the user gives (pasted, or an attached .txt, .md, or .docx) into the company's standard minutes.

## Procedure

1. Find the meeting title, date and time, and attendees in the notes. Ask the user for anything missing, all at once.
2. Group the discussion by topic and summarize each topic's decision in one line.
3. Extract action items as owner, task, and due date. If there is no due date, write "TBD".
4. If there are five or more action items, sort the table with `scripts/format_notes.py`. If scripts can't run in this environment, sort by due date yourself.
   - The input is `actions.csv` (columns: owner, task, due).
   - The output is a Markdown table sorted by due date.
5. Produce the final minutes in the format of `assets/template.md`. Follow `references/style-guide.md` for style.

## Cautions

- Don't invent decisions that are not in the notes.
- Write attendee names exactly as they appear in the notes.
- If you see sensitive HR information, don't copy it into the minutes; tell the user.
