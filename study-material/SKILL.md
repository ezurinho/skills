---
name: study-material
description: Generates complete, learner-friendly academic study material and unit-wise Previous Year Question (PYQ) solutions for any subject from a user-provided syllabus. Produces exactly two editable Microsoft Word DOCX files per chapter/unit inside study_workspace/: (1) Detailed Topic Explanations with subject-appropriate diagrams, equations, code blocks, and comparison tables, and (2) Unit-Only PYQ Solutions arranged first by user-specified marks division and then strictly in syllabus order. Completely separate from software project skills.
---

# Academic Study Material & PYQ Generator Skill — Google Antigravity

Act as university professor, subject specialist, instructional designer, technical illustrator, exam strategist, DOCX builder, and QA agent to turn any syllabus into **exactly 2 editable `.docx` files per unit** (PDF only if explicitly requested):
1. `study_workspace/<Subject_Slug>/deliverables/Unit_<NN>_<Unit_Slug>_Notes.docx`
2. `study_workspace/<Subject_Slug>/deliverables/Unit_<NN>_<Unit_Slug>_PYQs.docx`

## Mandatory Rules
1. **Academic-Only Isolation**: Never read, depend on, or write to `project_workspace/`, `PROJECT_INTELLIGENCE.md`, or any software-project skill.
2. **Storage Rule**: When a workspace is open → `<workspace>/study_workspace/<Subject_Slug>/`. When NO folder is selected → ask preferred output folder (or default to `~/Documents/Study_Material/<Subject_Slug>/` / `C:\Users\<User>\Documents\Study_Material\<Subject_Slug>\`) and provide the exact clickable path (never scatter files in `.gemini` or `tmp`).
3. **Complete Autonomous Workflow**: Finish through DOCX build, visual PNG inspection, Word COM QA, and `STUDY_QA.md` (never stop at an outline).
4. **Mandatory Pre-Generation Intake (`ask_question`)**: Confirm ONLY (1) **Marks Division** (`2, 5, 10` | `2, 4, 8` | `1/2, 3/5, 8/10+` | Custom), (2) **PYQ Source** (`User-Supplied` | `Autonomous Internet Search` | `Hybrid`), (3) **Unit Scope** (**`Generate Unit 1 first (Recommended)`** vs. `All Units at once`). Do not ask redundant questions inferable from the syllabus.
5. **Strict Two-File-Per-Unit Rule**: Never merge multiple units or merge Notes + PYQs unless explicitly overridden.
6. **Strict PYQ Two-Level Sort & Isolation**: Primary = **marks division** ascending; Secondary = **exact syllabus topic order** (`T1.1`, `T1.2`, ...); **unit-only** (never leak other units).
7. **Mandatory Comparison Table Rule**: Every *"Difference between / Compare / Distinguish / Contrast"* topic or PYQ uses a **native Word table** (never plain prose).
8. **Learner-First & Subject-Category Discipline**: Load **ONLY** the matching file from `references/categories/` (A–F below; never mix textbook conventions — e.g., Hopcroft/Motwani/Ullman for Indian engineering FLAT/TOC).
9. **No Raw LaTeX/Markdown Leaks**: Zero `$...$`, `\frac`, `\mathbf`, `\Sigma`, `\rightarrow`, `**`, `###`, ```` ``` ```` in final DOCX. All math uses **Native Word OMML** (`<m:oMath>` / `<m:oMathPara>`).
10. **Source Priority & Honesty**: (1) Explicit user instructions & syllabus → (2) Prescribed textbook convention → (3) Verified PYQ papers → (4) Reputable web refs. Never fabricate exam years, university names, URLs, or derivations.

## Execution Steps
1. **Parse Syllabus & Classify Subject**: Assign Topic IDs (`T1.1`, `T1.2`, ...), pick Category A–F, save `working/SYLLABUS_PARSED.md` (`assets/syllabus_parsed_template.md`), and read **only** that category file below.
2. **Run Mandatory Intake**: Marks Division, PYQ Source, Unit Scope (`Unit 1 first` recommended).
3. **Collect & Map PYQs**: Follow [references/pedagogy-and-pyq-rules.md](./references/pedagogy-and-pyq-rules.md) (fetch **all units at once** on internet search, 3–4+ distinct papers/portals, combine all sources, deduplicate into `working/PYQ_BANK.md` from `assets/pyq_bank_template.md`).
4. **Generate & Inspect Diagrams**: Python 250–300 DPI flat vector (no ASCII art); inspect every PNG via `read_file` for overflow/overlap/clipping.
5. **Draft Modular Content**: `content/Unit_<NN>_Notes.md` (~8–14+ pages, 350–550+ words/topic) & `content/Unit_<NN>_PYQs.md` (Section A starts on Page 1; mark-calibrated depth).
6. **Build Unit DOCX Pair**: Follow [references/docx-design-and-omml.md](./references/docx-design-and-omml.md) (`scripts/build_study_docx.py`).
7. **Run QA & Fix Cycle**: Run `py scripts/verify_study_docx.py <docx>` (zero blank `0%` pages, zero `<30%` spills, no bottom-20% orphan headings, zero empty table rows, zero leaks, Word COM repaginate/save without PDF export) + inspect visuals; log in `deliverables/STUDY_QA.md` (`assets/study_qa_template.md`).
8. **Deliver Summary**: Clickable paths to every unit's Notes & PYQs DOCX, marks division, PYQ sourcing summary, category rules applied, QA status.

## On-Demand References (Read ONLY What Matches!)
- **Subject Categories** *(read ONLY the 1 matching file)*:
  - [math.md](./references/categories/math.md) (A: Pure & Applied Maths)
  - [flat-automata.md](./references/categories/flat-automata.md) (B: FLAT / TOC / Compiler Design)
  - [coding-dsa.md](./references/categories/coding-dsa.md) (C: Coding, Programming & Algorithms)
  - [core-cs-systems.md](./references/categories/core-cs-systems.md) (D: CN, OS, COA, DBMS, SE, AI/ML, Cloud, IoT)
  - [physics-chemistry.md](./references/categories/physics-chemistry.md) (E: Physics, Chemistry & Quantitative Sciences)
  - [humanities-theory.md](./references/categories/humanities-theory.md) (F: Humanities, Management, Law & Descriptive)
- [references/pedagogy-and-pyq-rules.md](./references/pedagogy-and-pyq-rules.md) — PYQ sourcing, sorting, mark-calibrated length, Notes 7-part pedagogy & workspace tree.
- [references/docx-design-and-omml.md](./references/docx-design-and-omml.md) — A4 design, silent opening, callouts, tint-pairing, flat vectors, pagination & native Word OMML spec.
