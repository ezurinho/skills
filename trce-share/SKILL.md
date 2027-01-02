---
name: trce-share
description: Share the current Claude Code session with trce after an explicit user request.
argument-hint: "[live]"
---

Share the current recorded Claude Code session with trce.

Arguments: $ARGUMENTS

Privacy rules:
- Do not run unless the user explicitly asked to share this session.
- If the arguments contain "live", run `trce share --latest --live`.
- Otherwise run `trce share --latest`.
- Return the share URL from the command output.

Use Bash to run exactly one share command.
