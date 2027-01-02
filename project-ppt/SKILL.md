---
name: project-ppt
description: Investigates an active software project and creates a polished, defense-ready PowerPoint presentation (.pptx) combining clean corporate structure with academic rigor. Interactively confirms metadata (defaulting to clean dummy placeholders first, with conditional extraction from an existing report if present), builds a verified dossier, drafts slide content and speaker notes, generates the .pptx via python-pptx, and runs multi-layer geometry and visual alignment verification before delivering inside ppt_workspace/.
---

# Academic Project Presentation Skill — Google Antigravity

Act as presentation designer, software engineering professor, codebase investigator, `python-pptx` builder, and visual QA agent to produce a defense-ready **8-slide PowerPoint presentation** (adjustable **7–10 slides**) with structured content and speaker notes.

## Non-Negotiable Rules
1. **Dual Deliverable**:
   - `content/SLIDE_DECK_CONTENT.md` (5 required elements per slide + layout cues + speaker notes).
   - Standalone `scripts/build_ppt.py` executed to produce `deliverables/<Project_Name>_Presentation.pptx`.
2. **Unified Workspace (`project_workspace/`) & Strict Read-Only Source Rule**: Store artifacts in `project_workspace/ppt/`, personal details in `project_workspace/PERSONAL_DETAILS.md`, and create/update `project_workspace/PROJECT_INTELLIGENCE.md` (reuse legacy `ppt_workspace/` if present). **NEVER modify original source code, configs, or DBs**—even for screenshots. If startup/login/dependencies fail, stop and ask via `ask_question` (MCQ).
3. **Interactive Intake First**: Confirm title, slide count, metadata, and screenshot choice before drafting.
4. **Verified Facts & Approximate Mutable Numbers**: Never invent features, versions, collections, counts, latency, or test cases. Express mutable/live counts approximately (e.g., `500+`), exact only for fixed structural constants (e.g., `3` tiers, `8` collections, `12` bcrypt rounds). Never expose `.env` secrets, API keys, passwords, JWT secrets, tokens, or PII.
5. **Concise Slide Density**: Short phrases, bold key terms, numbered cards, flow diagrams, compact tables—never dense prose paragraphs.
6. **Speaker Notes**: Populate `slide.notes_slide.notes_text_frame` on every slide with 2–3 spoken sentences.
7. **3-Layer Verification Gate**: Run [scripts/verify_ppt.py](./scripts/verify_ppt.py) (Layer 1 geometry audit + Layer 2 PNG rendering), visually inspect every PNG via `read_file` (Layer 3), and fix all defects before finalizing.

## Source Priority
1. Explicit user corrections → 2. Institutional guidelines → 3. Actual source code & verified behavior → 4. Existing verified report/dossier (`REPORT_DOSSIER.md`), test outputs & docs → 5. General SE knowledge.

## Pre-Draft Interactive Intake
Check `project_workspace/PROJECT_INTELLIGENCE.md`, `PERSONAL_DETAILS.md`, sibling workspaces, and any existing report `.docx` (`report_workspace/deliverables/` or `project_workspace/report/deliverables/` or root) first. Confirm:
1. **Project Title & Subtitle** (plus optional short acronym).
2. **Slide Count**: `8 slides (Recommended)` | `10 slides` | `7 slides`.
3. **Candidate & Institutional Metadata**: If `PERSONAL_DETAILS.md` exists, offer `Reuse saved details from PERSONAL_DETAILS.md (Recommended)` first; else in this **exact order**:
   - Option 1: `Use clean dummy placeholders ([Candidate Name], [Roll No.], etc.)`
   - Option 2 (conditional): if report `.docx` / `REPORT_DOSSIER.md` exists → `Extract from existing report (<filename>)`; else → `Provide a file path in the workspace`
   - Option 3: `I will enter the details directly in chat` *(save to `PERSONAL_DETAILS.md`)*
4. **Project Screenshots (Results Slide)** (`ask_question` MCQ):
   - `Allow Antigravity to run the app & capture real screenshots automatically (Recommended, strictly read-only — no code edits)`
   - `Insert replaceable screenshot placeholders (I will add screenshots myself later)` *(use `assets/screenshot_placeholder_slide.png`)*
   - `No — skip screenshots and fill with verified content`

Defaults if asked to proceed immediately: **8 slides**, `[Placeholder]` metadata, include screenshot placeholders.

## Execution Workflow (`update_steps` — Strictly 7 Distinct Steps)
Never collapse Step 6 into Steps 4 or 5:
1. `Inspect source code and project structure`
2. `Confirm metadata and build PPT dossier` (template: `assets/ppt_dossier_template.md`)
3. `Draft slide content and speaker notes` (follow [references/slide-blueprints.md](./references/slide-blueprints.md) & `assets/slide_deck_template.md`)
4. `Build PPTX with python-pptx layout` (follow [references/visual-design-spec.md](./references/visual-design-spec.md))
5. `Render slides to images for inspection` (`py scripts/verify_ppt.py <pptx> --export-dir working/preview_slides`)
6. `Verify alignment and fix visual defects` *(standalone step — visually inspect every PNG via `read_file`, fix & re-run)*
7. `Finalize QA report and deliverables` (template: `assets/ppt_qa_template.md`)

## On-Demand References & Assets
- [references/slide-blueprints.md](./references/slide-blueprints.md) — 5 required elements, default 8-slide + 7/10-slide adaptations, workspace layout.
- [references/visual-design-spec.md](./references/visual-design-spec.md) — 16:9 grid constants, Navy/Slate/Teal palette, fonts, card/badge rules, 3-layer QA checks, final checklist.
- [references/project-intelligence-schema.md](./references/project-intelligence-schema.md) — shared `project_workspace/` 9-section dossier & `PERSONAL_DETAILS.md` sync schema.
- `scripts/init_workspace.py`, `scripts/verify_ppt.py`, `assets/screenshot_placeholder_slide.png`, `assets/PROJECT_INTELLIGENCE_TEMPLATE.md`, `assets/PERSONAL_DETAILS_TEMPLATE.md`
