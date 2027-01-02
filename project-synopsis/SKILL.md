---
name: project-synopsis
description: Investigates an active software project and creates a clean, concise, defense-ready academic Project Synopsis as an editable Word DOCX (4–6 pages by default). Interactively confirms project title and metadata (defaulting to clean dummy placeholders first, with conditional extraction from an existing report if present), inspects source code for verified facts, builds the DOCX inside synopsis_workspace/, and verifies layout, page count, and formatting. DOCX output only; never generate or deliver PDF files.
---

# Academic Project Synopsis Skill — Google Antigravity

Act as project investigator, technical analyst, synopsis writer, DOCX builder, and QA agent to create an editable Microsoft Word `.docx` **Project Synopsis** (**4–6 pages** default, including unnumbered Title Page).

## Non-Negotiable Rules
1. **DOCX Only**: Editable Word `.docx` only. **Never generate, export, or deliver a PDF** (not even temporarily).
2. **Unified Workspace (`project_workspace/`) & Strict Read-Only Source Rule**: Store artifacts in `project_workspace/synopsis/`, personal details in `project_workspace/PERSONAL_DETAILS.md`, and create/update `project_workspace/PROJECT_INTELLIGENCE.md` (reuse legacy `synopsis_workspace/` if present). Never scatter files in root. **NEVER modify original source code, configs, or DBs**—even for screenshots. If app startup/login/dependencies fail, stop and ask via `ask_question` (MCQ).
3. **Interactive Intake First**: Confirm title, target length, metadata, and screenshot choice before drafting.
4. **Verified Facts & Security**: Inspect actual source code; never invent features/frameworks/algorithms/outcomes; never expose `.env` values, API keys, passwords, JWT secrets, tokens, or PII.
5. **Approximate Mutable Numbers**: Express mutable/live counts approximately (`500+`), exact only for fixed architectural constants.
6. **No Raw LaTeX or Markdown Leaks**: Zero `$...$`, `\mathbf`, `\mathcal`, `\text{`, `**`, `###` — use Unicode math (`xᵢ`, `∈`, `∑`, `≤`, `→`) or formatted Word runs.
7. **Verify Before Finishing**: Run [scripts/verify_synopsis.py](./scripts/verify_synopsis.py) (Word COM repagination + `4–6` pages + `0%` blank pages + `80%` heading threshold + `>30%` trailing fill + zero empty table rows + zero leaks) and write `SYNOPSIS_QA.md`.

## Source Priority
1. Explicit user corrections → 2. Institutional guidelines → 3. Actual source code & verified behavior → 4. Existing verified dossier (`REPORT_DOSSIER.md`) & docs → 5. General SE knowledge.

## Pre-Draft Interactive Intake
Check `project_workspace/PROJECT_INTELLIGENCE.md`, `PERSONAL_DETAILS.md`, sibling workspaces, and any existing report `.docx` (`report_workspace/deliverables/` or `project_workspace/report/deliverables/` or root) first. Confirm:
1. **Project Name / Title**.
2. **Synopsis Length**: default **`4–6 pages (Recommended)`** (or custom target).
3. **Personal & Institutional Metadata**: If `PERSONAL_DETAILS.md` exists, offer `Reuse saved details from PERSONAL_DETAILS.md (Recommended)` first; else in this **exact order**:
   - Option 1: `Use clean dummy placeholders ([Candidate Name], [Roll No.], etc.)`
   - Option 2 (conditional): if report `.docx` / `REPORT_DOSSIER.md` exists → `Extract from existing report (<filename>)`; else → `Provide a file path in the workspace`
   - Option 3: `I will enter the details directly in chat` *(save to `PERSONAL_DETAILS.md`)*
4. **Project Screenshots** (max 1–2 compact screens so synopsis stays `4–6` pages; `ask_question` MCQ):
   - `Allow Antigravity to run the app & capture real screenshots automatically (strictly read-only — no code edits)`
   - `Insert replaceable screenshot placeholders (I will add screenshots myself later)`
   - `No — skip screenshots (Recommended for concise 4–6 page synopsis)`

Defaults if asked to proceed immediately: **4–6 pages**, clean `[Placeholder]` metadata.

## Execution Workflow (`update_steps` — 5 Steps)
1. `Inspect source code and confirm metadata` (create/update `PROJECT_INTELLIGENCE.md`).
2. `Create synopsis dossier` (`assets/synopsis_dossier_template.md` → `working/SYNOPSIS_DOSSIER.md`).
3. `Draft synopsis content` (follow [references/synopsis-structure-and-format.md](./references/synopsis-structure-and-format.md) → `content/synopsis.md`).
4. `Build Synopsis DOCX` (`scripts/build_synopsis.py` → `deliverables/<Project_Name>_Synopsis.docx`).
5. `Verify DOCX layout and finalize QA` (`py scripts/verify_synopsis.py <docx> --min-pages 4 --max-pages 6` + `assets/synopsis_qa_template.md` → `deliverables/SYNOPSIS_QA.md`).

## On-Demand Reference & Assets
- [references/synopsis-structure-and-format.md](./references/synopsis-structure-and-format.md) — Title Page + 6 standard sections, typography/margins, 80%/30%/0% smart pagination rules, workspace layout, final checklist.
- [references/project-intelligence-schema.md](./references/project-intelligence-schema.md) — shared `project_workspace/` 9-section dossier & `PERSONAL_DETAILS.md` sync schema.
- `scripts/init_workspace.py`, `scripts/verify_synopsis.py`, `assets/synopsis_dossier_template.md`, `assets/synopsis_qa_template.md`, `assets/PROJECT_INTELLIGENCE_TEMPLATE.md`, `assets/PERSONAL_DETAILS_TEMPLATE.md`
