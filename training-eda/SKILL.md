---
name: training-eda
description: Explore the training split only and report data quality problems, leakage suspects and modeling hypotheses. Use after the hold-out is sealed and before choosing features.
---
# Training-split EDA

## Procedure
1. Run `.venv/bin/python -m dsagent eda <ds>`.
2. Read `runs/<ds>/eda_profile.md`.
3. Write `runs/<ds>/eda_report.md` with these sections, each claim backed by a number from the profile:
   - **Shape and balance**
   - **Data quality**: missingness, high cardinality, odd or sentinel values (for example 99999)
   - **Leakage suspects**: columns whose values or missingness track the target implausibly well, with why
   - **Redundancy**
   - **Hypotheses** for features, each testable by cross-validation
4. End with `Open questions` for anything the profile cannot settle.

## Never
- Never quote a number you did not read from a file.
- Never look at the hold-out or raw download. The profile is built from train.csv alone.
