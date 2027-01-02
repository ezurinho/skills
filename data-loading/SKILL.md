---
name: data-loading
description: Load a tabular dataset reproducibly, validate it against a declared schema, and lock away a stratified hold-out set before anyone looks at the data.
version: 1.0
agent: LoaderAgent
checks:
  - {id: LOAD_CHECKSUM, severity: STOP, rule: "Raw file SHA-256 matches the value pinned in data/raw/SHA256SUMS"}
  - {id: LOAD_SCHEMA_MATCH, severity: STOP, rule: "Every declared column is present; no unexpected columns"}
  - {id: LOAD_TARGET_BINARY, severity: STOP, rule: "Target exists, has exactly 2 classes after mapping, and has no missing values"}
  - {id: SPLIT_STRATIFIED, severity: FIX, rule: "Positive-class rate in train and test differs by less than 1 percentage point"}
  - {id: SPLIT_DISJOINT, severity: STOP, rule: "Train and test row indices do not overlap"}
  - {id: HOLDOUT_LOCKED, severity: STOP, rule: "Test set is handed to the HoldoutVault and its content hash is recorded"}
---

# Skill: data-loading

## Why this skill exists
Most "too good to be true" results start here: the analyst looks at the whole
dataset, makes choices that quietly fit the test rows, and only *then* splits.
This skill makes the split the **first** thing that happens after loading, so
every later decision (EDA, cleaning rules, feature ideas, model choice) is made
on training data only.

## Inputs
- A dataset config (`configs/<name>.json`): file path, column names, target,
  positive label, missing-value markers, seed, test fraction.

## Procedure
1. Verify the raw file checksum. If it changed, STOP — results would not be reproducible.
2. Read with the declared `na_values` (e.g. `?` in Adult) and `skipinitialspace`.
3. Validate the schema: declared columns present, nothing extra.
4. Map the target to `{0,1}` using the declared positive label. Strip stray
   characters (Adult has both `>50K` and `>50K.`). Confirm exactly two classes.
5. Report exact duplicate rows (count only — do not drop yet; that is a cleaning decision).
6. **Stratified split** with a fixed seed (`train_test_split(stratify=y)`).
7. Put `X_test, y_test` into the `HoldoutVault`. Record its SHA-256. From now on
   no agent except the EvaluatorAgent may open it, and only once.

## Outputs
- `01_load/load_report.json` — shape, dtypes, duplicates, class balance, checksum.
- `01_load/split_manifest.json` — seed, sizes, class rates per split, hold-out hash.

## Must not
- Must not compute any statistic (mean, mode, category list) on the full dataset.
- Must not drop or reorder rows based on the target before splitting.
- Must not re-split with a different seed because the first split "looked bad".

## Verdict
- **GO** — all checks pass.
- **FIX-FIRST** — split is not stratified within tolerance → re-split with `stratify=y`.
- **STOP** — checksum, schema, target or overlap failure.
