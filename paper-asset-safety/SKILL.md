---
name: paper-asset-safety
description: Use before modifying, regenerating, copying, moving, deleting, staging, or compiling against paper assets such as manuscript figures, result CSV/XLSX files, LaTeX graphics references, paper/experiment_figures, paper/results, or any user-provided/manual publication figure. Also use before running experiment, plotting, copy, sync, cleanup, or build commands that may indirectly write manuscript assets. This skill prevents accidental overwrites by requiring write-set discovery, provenance checks, staging, backups, and explicit confirmation before asset writes.
---

# Paper Asset Safety

Use this skill whenever a task may affect publication assets, including figures, tables, result files, generated plots, screenshots, LaTeX `\includegraphics` targets, or files under `paper/experiment_figures` and `paper/results`.

The default assumption is that publication figures and result files may have been manually curated by the user. Treat them as authoritative manuscript assets, not disposable outputs.

## Non-Negotiable Rules

- Do not overwrite user-provided or manually edited figures unless the user explicitly asks to replace that exact file.
- Do not regenerate paper figures into the manuscript figure directory by default.
- Do not run plotting scripts with output paths inside `paper/experiment_figures` unless the user has approved the exact target files.
- Do not treat generated experiment plots as interchangeable with hand-polished manuscript figures.
- Do not run broad copy/sync/cleanup commands against paper assets, such as `cp -r`, `rsync --delete`, `mv`, `rm`, or scripts that write many plots, unless the write set is explicit and approved.
- Do not "refresh" figures, tables, or result CSV/XLSX files as part of text polishing, LaTeX editing, formatting, compilation, or review tasks.
- Before any asset write, create a timestamped backup of the current target files or directory.
- If no recoverable source exists after an overwrite, say so plainly and stop searching when the user asks to stop.

## Required Workflow

### Preflight

Before any command that might write, answer these questions in the working notes:

- Does the task require changing manuscript assets, or only reading/referencing them?
- Which exact files may be created, modified, moved, deleted, or regenerated?
- Could a script, notebook, LaTeX build, copy command, or cleanup step write assets indirectly?
- Are any targets already present, manually edited, or included by the manuscript?

If the answer is uncertain, treat the operation as asset-writing and follow the full workflow.

1. Identify the write set before running commands.
   - List every figure, CSV/XLSX, or LaTeX asset path that may be created, changed, or removed.
   - Include indirect writes from scripts, build tools, or copy commands.
   - If the write set cannot be bounded, do not run the command.

2. Check provenance.
   - Inspect modification times, file sizes, and likely source directories.
   - Treat files with names such as `time1.png`, `traffic1.png`, `hit1.png`, `ablation_*.png`, `conv_*.png`, `convergence_*.png`, `sbs_regions_*.png`, `partition_*.png`, and `*_map*.png` as manuscript assets, not scratch outputs.
   - If a file appears manually prepared, do not overwrite it.

3. Back up before writing.
   - Create a backup directory outside the target directory, for example `paper/asset_backup_YYYYMMDD_HHMMSS/`.
   - Copy the exact files that may be modified into the backup.
   - Record a manifest containing original path, backup path, timestamp, size, and checksum.

4. Ask before destructive or ambiguous writes.
   - If a requested operation would overwrite existing manuscript assets, report the write set and backup location.
   - Wait for explicit user confirmation before proceeding.
   - If the user asked only for text edits, do not touch figures.
   - Approval must be specific to the target files. A general request to "update the paper" is not approval to replace figures or result files.

5. Write to staging first.
   - Generate new plots into a staging directory such as `experiments/figures_staging_*` or `tmp/figures_*`.
   - Compare staged files visually or by metadata before any replacement.
   - Only copy staged files into `paper/experiment_figures` after confirmation.
   - Keep staging outputs separate from manuscript outputs. Do not point plotting code at manuscript directories for convenience.

6. Verify references without changing assets.
   - It is safe to run read-only checks such as `find`, `identify`, `file`, `rg`, and LaTeX source inspection.
   - Compiling may update build artifacts but should not overwrite figures; state that no figure files will be touched before compiling.

## Text-Only Paper Editing

When the user asks for writing, polishing, review, or LaTeX text edits:

- Restrict edits to the source text files needed for the request.
- Read figure metadata or image dimensions only when necessary for captions or layout.
- Do not regenerate, redraw, crop, compress, rename, or replace figures.
- Do not copy CSV/XLSX files into result folders.
- Do not run experiment or plotting scripts unless the user separately asks for new experimental outputs.

## Recovery Protocol

When a user asks to restore overwritten assets:

- Stop all generation and compile steps.
- Back up the current overwritten state before attempting recovery.
- Search only plausible sources: exact-name backups, version control history, editor history, trash, temp folders, previous PDFs, and rendered page caches.
- Restore only from a source whose provenance is clear.
- Do not redraw or replot a figure and call it a restoration.
- If no source exists, do not fabricate a recovery by redrawing plots. Explain that the original binary files are not present and identify any lower-quality fallback, such as cropping from an old PDF.
- If the user says to stop searching after unrecoverable overwrite, stop searching and switch to prevention work only.

## Command Guardrails

Before running any of the following near paper assets, pause and apply the full workflow:

- plot generation: `python ...plot...`, notebooks, MATLAB/R plotting, `savefig`, `plt.savefig`
- copying/syncing: `cp`, `mv`, `rsync`, `scp`, `find ... -exec cp`, `xargs cp`
- deletion/cleanup: `rm`, `git clean`, cleanup scripts
- build systems that may run figure-generation hooks
- scripts whose output directory defaults to `paper/experiment_figures`, `paper/results`, `paper/result`, or a LaTeX graphics directory

Prefer read-only commands for inspection:

- `rg`, `find`, `stat`, `file`, `identify`, `pdfinfo`, `sed`, `nl`, `ls`

## Final Response Requirements

For any task touching paper assets, report:

- Which assets were read.
- Which assets were backed up and where.
- Which assets were modified, if any.
- Whether any figure regeneration occurred.
- Whether any formal manuscript asset was overwritten.

If no assets were modified, say that explicitly.
