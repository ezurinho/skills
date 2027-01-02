---
name: readme-creation-guide
description: Synthesizes empirical best practices from AntonioFalcaoJr/EventualShop and 100 awesome-readme repositories to create or rewrite a production-ready README.md (200–350 lines) with hero banner, purposeful badges, demo GIF/screenshots, Mermaid architecture, tech stack table, quickstart, and roadmap—strictly read-only on source code.
---

# README Creation Guide Skill — Google Antigravity

> Synthesized from **`AntonioFalcaoJr/EventualShop`** (1,158 lines) and **100 repositories** in **`matiassingers/awesome-readme`**.

**Auto-Run Directive**: If a user invokes this skill (even without extra prompt text), immediately treat it as an instruction to create or rewrite `README.md` for the current workspace.

## Execution Workflow
1. **Unified `project_workspace/` & Shared Intelligence First**:
   - Check `project_workspace/PROJECT_INTELLIGENCE.md`, `PERSONAL_DETAILS.md`, `project_workspace/assets/` (and legacy sibling folders). Create `PROJECT_INTELLIGENCE.md` if absent; otherwise reuse and delta-check recent code changes.
   - Store generated README assets inside `project_workspace/readme/` (and `assets/demo.gif` / `assets/banner.png` only if referenced directly by `README.md`).
   - Read manifests (`package.json`, `requirements.txt`, `pyproject.toml`, `Cargo.toml`), `.env.example`, test suites, CI workflows, and existing docs. **Never ask the user for info you can read from the repo.**
2. **Ask Missing Decisions via MCQ (`ask_question` tool — never plain-text numbered questions)**:
   - **Project GIF / Screenshots (README Demo)**:
     - `(Recommended) Yes — run the app and capture screenshots / demo GIF automatically (strictly read-only, no code edits)`
     - `Generate a custom hero banner / placeholder only (no app run)`
     - `No — omit demo GIFs and screenshots (or I will add them myself later)`
   - **License**: e.g., `MIT`, `Apache 2.0`, `Proprietary (All Rights Reserved)`, or `Keep existing / Educational`.
   - **Live Demo / External Links**: `Include deployed URL / Docs link` vs. `Local-only (omit demo link)`.
   - **Tone / Length**: `Concise & scannable (200–350 lines, recommended)` vs. `Comprehensive with <details> deep-dives`.
3. **Strict Read-Only App Execution Rule**:
   - If auto-capture is chosen, run the app strictly read-only, capture real screenshots, and stitch `assets/demo.gif` using [scripts/stitch_demo_gif.py](./scripts/stitch_demo_gif.py).
   - **NEVER edit, patch, or modify source code, configs, or DBs**—even if startup fails or requires login/API keys. Stop immediately and offer MCQ options (*User starts/fixes app & retry*, *Custom banner/placeholder*, or *Omit demo visuals*).
4. **Generate `README.md` from Template**:
   - Copy/adapt [assets/README_MASTER_TEMPLATE.md](./assets/README_MASTER_TEMPLATE.md) using the 12-Part Blueprint (Sections 1–8 for every project, 200–350 lines; wrap deep-dives/Docker/alt-OS in `<details>`).
5. **Verify Links & Polish**:
   - Run `py scripts/check_readme_links.py README.md` to confirm zero broken relative image/file paths.
   - Check against [references/polish-checklist.md](./references/polish-checklist.md).

## On-Demand References & Assets
- [references/empirical-benchmarks.md](./references/empirical-benchmarks.md) — adoption table across 100 `awesome-readme` repos, standout repo takeaways, full 12-Part Blueprint.
- [references/polish-checklist.md](./references/polish-checklist.md) — Do's, anti-patterns, 5-second test.
- [references/project-intelligence-schema.md](./references/project-intelligence-schema.md) — shared `project_workspace/` 9-section dossier & `PERSONAL_DETAILS.md` sync schema.
- `scripts/init_workspace.py`, `scripts/stitch_demo_gif.py`, `scripts/check_readme_links.py`, `assets/README_MASTER_TEMPLATE.md`, `assets/PROJECT_INTELLIGENCE_TEMPLATE.md`, `assets/PERSONAL_DETAILS_TEMPLATE.md`
