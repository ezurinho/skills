---
name: incident-report
description: Create an incident report from the team template, filled from the user's notes, alert timestamps and chat logs. Use when the user asks for an incident report, outage write-up or postmortem document.
---

# Incident report

1. Copy the template: read [assets/incident-template.md](assets/incident-template.md) and create `docs/incidents/YYYY-MM-DD-<short-slug>.md` from it.
2. Fill every section from the information the user gave you. Keep the headings and their order exactly as in the template; reviewers rely on them.
3. For anything you cannot fill from the facts provided, write `UNKNOWN - ask <role>` rather than guessing.
4. Compute the duration from the start and end timestamps; state the timezone.
5. Severity must be one of the levels defined in [assets/severity-levels.md](assets/severity-levels.md). Quote the definition you matched.
6. Show the user the sections that still contain `UNKNOWN`.
