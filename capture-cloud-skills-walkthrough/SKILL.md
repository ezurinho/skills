---
name: capture-cloud-skills-walkthrough
description: Captures the customer-facing Cloud Agents custom-skills screenshot walkthrough for Granite using browser/computer tools. Use when producing screenshots 01–06, running docs/cloud-skills-walkthrough, or verifying cloud skill access.
---

# Capture cloud skills walkthrough

## Goal

Produce the ordered screenshot set proving Cloud Agents can access repository skills. Do **not** invent demo values — read `docs/cloud-skills-walkthrough/config.json`.

## Before you start

1. Read:
   - `docs/cloud-skills-walkthrough/config.json`
   - `docs/cloud-skills-walkthrough/RUNBOOK.md`
   - `docs/cloud-skills-walkthrough/READY_PROMPT.md`
2. Confirm target skill exists at `.cursor/skills/cloud-skill-access/SKILL.md`.
3. Create output files only under `docs/cloud-skills-walkthrough/screenshots/` and update `captions.md`.

## Constraints (non-negotiable)

- Use browser/computer tools for UI capture.
- Do not modify dashboard settings.
- Do not install plugins.
- Do not commit code.
- Do not expose credentials, emails, org members, or customer data.
- If auth/permissions block a frame, stop that frame and report which screenshot failed.

## Capture order

1. `01-repository-skill.png` — GitHub file on `main`
2. `02-customize-skills.png` — Cursor Customize → Skills (workspace)
3. `03-cloud-agent-repository.png` — cursor.com/agents with repo + branch
4. `04-cloud-skill-verification.png` — Cloud Agent confirms loaded `SKILL.md`
5. `05-team-plugin-settings.png` — only if `pluginName` is set
6. `06-installed-team-plugin.png` — only if `pluginName` is set

## Verification prompt for screenshot 4

Send exactly:

```text
Use the cloud-skill-access skill and confirm which SKILL.md file you loaded.
```

Success means the reply cites `.cursor/skills/cloud-skill-access/SKILL.md` and preferably the proof sentence from that skill.

## Finish

1. Fill one-sentence captions in `captions.md`.
2. Return screenshots in order.
3. Summarize what each image proves.
4. If 05/06 skipped, state that `pluginName` is null / team marketplace unavailable.
