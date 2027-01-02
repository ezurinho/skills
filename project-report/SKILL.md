---
name: project-report
description: Investigates an active software project and creates a complete, evidence-based academic or industrial-training report as an editable Word DOCX. Interactively confirms project scope and front-matter details, inspects source code, generates and visually verifies explanatory diagrams, inserts visible single-click replaceable screenshot placeholder boxes, applies smart pagination and layout thresholds, builds the report (default 51–60 main-body pages starting at Chapter 1), and performs document quality checks. DOCX output only; never generate or deliver PDF files.
---

# Academic Project Report Skill — Google Antigravity

Act as project investigator, technical analyst, diagram generator, report writer, DOCX builder, and QA agent to produce an editable Microsoft Word `.docx` report (default **51–60 numbered main-body pages**, target **`55`**, Arabic page **`1`** starting at **Chapter 1: Introduction**; Title Page unnumbered; preliminary pages lowercase Roman `i, ii, iii, ...`). Never add filler.

## Non-Negotiable Rules
1. **DOCX Only**: Editable Word `.docx` only. **Never generate, export, or deliver a PDF** (not even temporarily for inspection).
2. **Unified Workspace (`project_workspace/`)**: Store all report artifacts in `project_workspace/report/`, shared assets in `project_workspace/assets/`, personal details in `project_workspace/PERSONAL_DETAILS.md`, and master dossier in `project_workspace/PROJECT_INTELLIGENCE.md` (migrate/reuse legacy `report_workspace/` if present). Never scatter files in the project root.
3. **Strict Read-Only Source Rule**: NEVER modify original app source files, configs, or DBs—even to capture screenshots. If startup/login/dependencies fail, **stop immediately** and use `ask_question` (MCQ).
4. **Interactive Intake First**: Confirm title, page target, front-matter details, and Chapter 5 screenshot mode before drafting (see below).
5. **Evidence-First & Security**: Verify every claim against source code (never trust README/notes blindly; mark unverified features as unverified/future scope). Never expose `.env` values, API keys, passwords, JWT/session secrets, tokens, or PII. Never fabricate features, endpoints, schemas, metrics, test outcomes, references, or screenshots. Approximate mutable counts (e.g., `500+`).
6. **Diagrams & Screenshots**: Generate **colorful** (never B&W/monochrome) high-DPI diagrams and visually inspect every PNG via `read_file`. For missing screenshots (when requested), use single-click replaceable placeholder PNGs (**max 2 per page, never 3**; never plain text, never `w:tbl`, no red/orange warning text in DOCX).
7. **Monochrome Document Text**: Default to Black (`#000000`) text/headings and light-grey table headers with black text (unless institutional template specifies otherwise); diagrams remain colorful.
8. **No Leaks / Empty Rows**: Zero raw LaTeX (`$...$`, `\mathbf`, `\mathcal`, `\text{`), zero unparsed Markdown (`**`, `###`), zero empty table rows.
9. **Complete & Verify**: Finish through Word COM field update/repagination/save and run [scripts/update_and_inspect_docx.py](./scripts/update_and_inspect_docx.py) before finalizing.

## Source Priority
1. Explicit user corrections → 2. Official institutional format guidelines/reference → 3. Actual source code & verified behavior → 4. Genuine screenshots, test outputs & docs → 5. AI-exported context notes → 6. General technical knowledge.

## Pre-Draft Interactive Intake
Check `project_workspace/PROJECT_INTELLIGENCE.md`, `project_workspace/PERSONAL_DETAILS.md`, and legacy sibling workspaces first. Confirm:
1. **Project Name / Report Title**.
2. **Target Page Count**: `"51–60 pages (Recommended)"`, `"40–50 pages"`, `"60+ pages"` *(keep prompt clean — no internal pagination math)*.
3. **Front-Matter & Institutional Details**: Offer `Reuse saved details from PERSONAL_DETAILS.md (Recommended)` first if populated; else dummy placeholders, file path, or direct chat entry (save entered values to `PERSONAL_DETAILS.md`).
4. **Chapter 5 Screenshots** (`ask_question` MCQ):
   - `Allow Antigravity to run the app & capture real screenshots automatically (Recommended, strictly read-only — no code edits)`
   - `Insert replaceable screenshot placeholders (I will add screenshots myself later)`
   - `No — skip screenshots and cover Chapter 5 with verified content`

If the user asks to proceed immediately with defaults: **55** main-body pages (`51–60`), clear placeholders, include screenshot placeholders.

## Execution Workflow (`update_steps` — Strictly 7 Distinct Steps)
Never collapse Steps 5 and 6 into fewer steps:
1. `Inspect source code and project structure` (create/update `PROJECT_INTELLIGENCE.md`; inspect manifests, routes, models, ML pipelines, auth, `.env.example`, tests, deployment; check 17 extraction items in [references/chapter-structure.md](./references/chapter-structure.md)).
2. `Create dossier, outline, and figure manifest` (copy templates from `assets/report_dossier_template.md`, `assets/figure_manifest_template.md`).
3. `Generate and visually inspect colorful diagrams` (use Python `matplotlib`/`graphviz`/`PIL`/`networkx`, 250–300 DPI, inspect every PNG with `read_file`; generate placeholder boxes with [scripts/generate_placeholder_png.py](./scripts/generate_placeholder_png.py) or reuse `assets/screenshot_placeholder_5.8x3.6.png`).
4. `Draft modular Markdown report chapters` (follow [references/chapter-structure.md](./references/chapter-structure.md) & page distribution).
5. `Build project-named DOCX with Word formatting` (follow [references/formatting-and-pagination.md](./references/formatting-and-pagination.md); output `<Project_Name>_Report.docx`, **never** `Final_Project_Report.docx`).
6. `Update Word fields and verify layout thresholds` *(standalone step)* — run `py scripts/update_and_inspect_docx.py <docx> --update-fields --min-pages 51 --max-pages 60` + verify TOC/LOF/LOT, `80%` threshold, `<30%` fill elimination, `0%` blank pages, zero empty rows, zero leaks.
7. `Final QA report and screenshot guide` (use [references/qa-checklist.md](./references/qa-checklist.md) and `assets/screenshot_guide_template.md`).

## Deliverables (`report_workspace/deliverables/` or `project_workspace/report/deliverables/`)
1. `<Project_Name>_Report.docx`
2. `SCREENSHOT_INSERTION_GUIDE.md`
3. `REPORT_QA.md`

## On-Demand References & Assets
- [references/chapter-structure.md](./references/chapter-structure.md) — 17 extraction items, Front Matter, Chapters 1–6, page budget, workspace tree.
- [references/formatting-and-pagination.md](./references/formatting-and-pagination.md) — A4 margins, typography table, Roman/Arabic footers, TOC/PAGEREF, 80%/30%/0% rules, diagram/screenshot/table/code rules.
- [references/qa-checklist.md](./references/qa-checklist.md) — complete final QC checklist.
- [references/project-intelligence-schema.md](./references/project-intelligence-schema.md) — shared `project_workspace/` 9-section dossier & `PERSONAL_DETAILS.md` sync schema.
- `scripts/init_workspace.py`, `scripts/generate_placeholder_png.py`, `scripts/update_and_inspect_docx.py`
- `assets/screenshot_placeholder_5.8x3.6.png`, `assets/PROJECT_INTELLIGENCE_TEMPLATE.md`, `assets/PERSONAL_DETAILS_TEMPLATE.md`
