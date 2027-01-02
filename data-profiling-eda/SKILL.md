---
name: data-profiling-eda
description: Profile and explore the TRAINING split only — missingness, class balance, distributions, cardinality and target relationships — and flag columns that look like identifiers or leaks.
version: 1.0
agent: ProfilerAgent
checks:
  - {id: EDA_TRAIN_ONLY, severity: STOP, rule: "Profiled rows are a subset of train indices; zero overlap with the hold-out"}
  - {id: EDA_MISSINGNESS_REPORTED, severity: FIX, rule: "Missing-value rate reported for every column"}
  - {id: EDA_CLASS_BALANCE_REPORTED, severity: FIX, rule: "Target class balance reported"}
  - {id: EDA_ID_COLUMNS_FLAGGED, severity: FIX, rule: "Columns with >90% unique values (or named like an ID) are flagged as identifier candidates"}
---

# Skill: data-profiling-eda

## Why this skill exists
EDA is where humans (and agents) form opinions — which features matter, which
values are "outliers", how to bin a variable. If those opinions are formed on
the hold-out rows, the final score is no longer an honest estimate. So EDA runs
on **train only**, and the agent says so in its output.

## Procedure
1. Confirm the frame you received is the training split (index check against the split manifest).
2. Column inventory: dtype, # unique, % unique, % missing, example values.
3. Target balance (counts and rate). Note if the minority class is < 30% — that
   changes which metrics matter (PR-AUC, balanced accuracy).
4. Numeric columns: summary stats + distribution plots split by target.
5. Categorical columns: top levels, rare levels (< 1%), target rate per level.
6. **Identifier probe:** flag a column if it is > 90% unique, or its name looks
   like an ID (`id`, `name`, `ticket`, `uuid`). Identifiers memorise rows and
   do not generalise.
7. **Redundancy probe:** flag pairs of columns that map 1-to-1 (e.g. Adult's
   `education` ↔ `education-num`).
8. Write findings as *hypotheses*, not conclusions — they will be tested by
   cross-validation, never by peeking at the hold-out.

## Outputs
- `02_eda/profile.json` (machine-readable) and `02_eda/*.png` plots.

## Must not
- Must not load or plot the hold-out set.
- Must not pick features by looking at per-feature test-set performance.

## Verdict
- **GO** — profile complete on train only.
- **FIX-FIRST** — a required section (missingness, balance, ID flags) is absent.
- **STOP** — profiled frame overlaps the hold-out.
