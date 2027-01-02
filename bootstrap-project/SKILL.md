---
name: bootstrap-project
description: Guides first-time setup after copying the agents/ folder—sync to .cursor, project-facts from examples, INDEX rows, validate. Use for bootstrap, new repo, first run, setup agents, or @bootstrap-project.
---

# Bootstrap project

Read when: the user is **setting up the `agents/` folder** in a repo for the first time or asks to bootstrap / finish agent docs setup.

## Your job

Walk them through setup in order. Keep steps short; run commands when you have shell access.

## Steps

1. **Deploy** — `node agents/scripts/sync-to-cursor.mjs`  
   Source: `agents/cursor/`. Target: `.cursor/` at project root. Re-run after rule/skill changes.

2. **Project facts** — Copy `agents/memories/project-facts/_examples/*.md` → `agents/memories/project-facts/` (not into `_examples/`). Fill placeholders; env var **names** only, never values.

3. **INDEX** — Add one row per new fact file in `agents/memories/INDEX.md` with signal keywords.

4. **Validate** — `node agents/scripts/validate-agent-docs.mjs`  
   Exit 0 required. If warnings mention `.cursor/` out of sync, run sync again.

5. **Optional** — Suggest `.cursorignore` at project root for large build dirs (see `agents/README.md`).

## Do not

- Commit `.env` or secret values into memories
- Duplicate always-on habits into `project-facts/` (those live in rules)
- Skip sync and edit only `.cursor/` (source must stay `agents/cursor/`)

## Reference

Full checklist: [memories/maintainer-patterns/bootstrap-checklist.md](../../../memories/maintainer-patterns/bootstrap-checklist.md)
