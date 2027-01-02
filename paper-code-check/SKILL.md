---
name: paper-code-check
description: "Claim-by-claim check that a research project's code does what the paper says it does: sample rules, variable definitions, parameters, estimation, clustering and inference, figure and table construction. Static: reads the paper and the code, never runs code or needs data. Use when the user says \"check the code against the paper\", \"does my code match the paper\", \"paper-code check\", \"code-paper consistency\", \"does the paper describe what the code does\", \"pre-submission code check\", or is refereeing or replicating a paper with a replication package, even if they don't name this skill. Not for file and registry drift (code-sweep) or code quality on its own terms (code-audit)."
---

# Paper-Code Check

Finds places where the code does something other than what the paper says.
Built on Huber, Seidel, Seyfi & Vihriälä (2026), "Code-Paper Consistency in
Economics and Finance". In 1,820 papers from the top five economics and top
three finance journals (2022–2025), 10% of checkable claims did not match the
code, and half the papers had at least one serious mismatch feeding a headline
result. Reproducibility checks miss these: the code reproduces the published
numbers, but computes something other than what the text describes.

The paper's text is the benchmark. A mismatch does not say which side is
wrong: the fix may go in the code or in the text, and the user decides.

## Invocation

- `/paper-code-check`: full check (all steps)
- `/paper-code-check --quick`: only claims feeding high-centrality exhibits; skips step 3
- `/paper-code-check --section <file or label>`: one section or exhibit only
- `/paper-code-check --recheck`: re-verify the mismatches in the latest ledger after fixes
- `/paper-code-check --impact`: Phase 2 below; needs the user's explicit go-ahead

A trigger phrase without qualifiers means a full check.

## Hard rules

- **Read-only until step 9.** Never edit code or paper during the check. Never run code in Phase 1.
- **Keep extraction blind.** Claims come from a subagent that sees only the paper. The code description comes from a subagent that sees only the code. Do not read the code yourself before step 1 returns. Do not pass step 2 verdicts into step 3. This is what stops one side being read in light of the other.
- **Evidence is executing code.** Comments, variable names, file names, README text and registry `purpose:` lines never establish a match or a mismatch.
- **Differences in form only are matches:** an omitted reference category, an algebraically identical parameterisation, or the same estimator in different syntax.
- **When in doubt, no conclusion, not mismatch.** Missing code (a WRDS pull outside the repo, upstream processed data) gives `no_conclusion` with a reason.
- **Every verdict cites both sides:** paper `file:line` with a verbatim quote from the `.tex` source, and code `file:start-end`. A row that fails the validator is never reported as a finding.
- **Describe, don't accuse.** Write "the text says X; the code does Y". Never "error", "bug" or anything implying intent.

Rubric (claim types, verdict rules, severity, centrality, ledger columns):
`references/claim-rubric.md`. Where mismatches cluster, with patterns to
check: `references/hotspots.md`. Subagent briefs: `references/agent-briefs.md`.
Report layout: `references/report-template.md`.

## Step 0: Scope

1. Read the project `CLAUDE.md` for paths. Defaults (same as `code-sweep`): paper `Paper/main.tex`, code `Code/`, outputs `Output/`. Outside that layout (e.g. refereeing someone else's package), ask for the paper (`.tex` preferred; a PDF works but its quotes can't be machine-checked) and the code folder.
2. **Paper set:** follow `\input` and `\include` from the main file, skipping commented lines. Include the appendix unless `--quick`.
3. **Code set:** every readable script (`.R .Rmd .do .ado .py .ipynb .m .jl .sas`), the README, `Code/REGISTRY.md` and the pipeline orchestrator. Exclude `_Archive/`, data, logs, outputs and binaries.
4. Tell the user in one line: number of `.tex` files, number of code files, mode. Then proceed.

Write outputs to `Output/` (or the working directory if there is none):
`paper_code_check_YYYY-MM-DD_ledger.tsv` and `paper_code_check_YYYY-MM-DD.md`.

## Step 1: Blind extraction (two subagents, launched together)

Use the briefs in `references/agent-briefs.md` word for word, filling in the paths.

- **1a Claims (paper only):** returns the claims table (id, category, precision, paper_ref, quote, exhibits) and a centrality rating for every exhibit. Expect 40–80 claims for a full paper. Table notes, figure notes and footnotes held a quarter of all claims in the source study, so the brief insists on them.
- **1b Code (code only):** returns the run order, implementation steps with `code_ref`, and an output map showing which script writes which table or figure and with which command.

## Step 2: Claim-by-claim comparison (you)

For each claim, find the matching steps in the 1b list, **open the actual lines**,
and decide match / mismatch / no_conclusion using the rubric. If the linked lines
are not enough, search the whole code set before giving up. Keep
`references/hotspots.md` open while comparing. Write each claim to the ledger
with `stage = extract`.

With more than ~60 claims, split them by category across 2–3 parallel
subagents using the comparison brief. You still own the ledger.

## Step 3: Discrepancy search (fresh subagent; skipped on `--quick`)

One fresh subagent gets the paper set, the code set, the claims list and the 1b
description, but **not** your verdicts. It looks for mismatches step 2 missed,
including statements the extraction missed. New claims go in with
`stage = search`. In the source study this pass added many findings but also
the most false positives: adversarial review cut its flags by ~40%, against 5%
for step 2. So everything it flags goes through step 4.

## Step 4: Adversarial review (fresh subagent)

Batch every mismatch, plus every claim where steps 2 and 3 disagree, into one
subagent (two if there are more than 30). Its job is to disprove each one: the
restriction applied elsewhere, an equivalent calculation, the variable recoded
upstream, dead code that isn't on the output path, or the text read too
literally. Each item comes back `confirmed`, `overturned` (becomes match) or
`insufficient` (becomes no_conclusion). Record this in `adversarial`.

## Step 5: Adjudicate (you)

Where step 4 disagrees with the earlier verdict, or step 2 and step 3
disagree, re-read both sides and decide, with one line saying why. Do not
default to the earlier verdict. To keep a mismatch that step 4 overturned or
found undecidable, leave its verdict in `adversarial` and start the
explanation with `Adjudicated:` and the reason; the validator then warns
instead of failing. Treat claims with one shared cause the same way.

## Step 6: Classify

For each mismatch that survives, set `family`, `severity`, `centrality` and
`linked` per the rubric. A claim's centrality is the highest rating among the
exhibits it feeds (from 1a). `linked` comes from the 1b output map plus the
paper's `\input` and `\includegraphics` lines.

## Step 7: Validate

```bash
Rscript "<skill dir>/scripts/validate_ledger.R" "<ledger.tsv>" "<project root>"
```

If `Rscript` isn't on PATH (Git Bash on Windows), use the full path, found with
`ls "/c/Program Files/R/"*/bin/Rscript.exe`. The script checks that each paper
quote appears at its cited line, that each code range exists, and that every
field uses an allowed value. It writes `valid` and `validation_note` back into
the ledger, prints the summary statistics, and exits 1 if any row fails. Fix
the citation, or demote the row to `no_conclusion` with reason
`validation_failed`, then rerun until it exits 0.

## Step 8: Report

Fill in `references/report-template.md` using the validator's summary, and save
it next to the ledger. Show the user the summary table and the serious, central
findings. Paper-internal inconsistencies and package problems go in their own
sections: the source study excluded them, but an author still wants them fixed.
List `no_conclusion` claims grouped by reason. They are blind spots, not a
clean bill of health.

## Step 9: Resolve (one at a time)

Present findings one at a time, serious and central first. For each, ask:
**"Fix the code / fix the text / not a mismatch / defer / explain?"**

- Apply only the edit the user chose. Record it in the ledger's `resolution` column and the report's resolution log.
- A code fix changes results. Never rerun the pipeline. Name the outputs affected, from the output map.
- `not a mismatch`: record the user's one-line reason. `defer`: append to `PINBOARD.md` in its existing format.

## Phase 2: Impact check (`--impact`, explicit approval only)

For serious mismatches whose data are available: copy the affected script to
`Code/_Claude Scripts/`, change the copy to match the text, and rerun on a
sample first, then on the full data only if the user says so (the `code-audit`
Phase 2 rules). Compare the central estimate before and after: % change, sign,
and significance at 5%. Never overwrite `Output/`. In the source study's pilot,
the central estimate moved less than 10% in most papers, but about 12% of them
lost significance or flipped sign.

## Limits (say these in the report)

- **No ground truth.** Verdicts are model judgements: leads for the author to confirm. The source pipeline found 16 of 20 planted bugs, and its misses were in variable construction spread across files.
- **One model family throughout.** Fresh subagent contexts reduce anchoring but not shared blind spots.
- **No data.** If a variable is coded differently in a data file, this check cannot see it.
- **Code outside the repo** (WRDS SAS pulls, cloud notebooks) gives `no_conclusion`. A clean report with many no-conclusion claims is weak evidence.

## Related skills

- `code-sweep`: does `fig_3.pdf` exist, and does a registered script produce it? Run it first. This skill then checks what the scripts compute.
- `code-audit`: is the code sound on its own terms (merges, clustering choice, seeds)?
- `edmans-audit`: contribution, execution and exposition of the paper as a whole.
