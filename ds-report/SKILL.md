---
name: ds-report
description: Write the final data science report from recorded artifacts, with baselines, confidence intervals, subgroup results and limitations. Use after hold-out evaluation.
---
# Report

## Inputs
Everything in `runs/<ds>/`. Quote numbers only from `holdout_metrics.json`, `holdout_table.md`, `cv_results.json`, `audit.json`, `split.json`.

## Output: `runs/<ds>/report.md`
If your Write of the report is rejected, return the full text as your answer; the orchestrator saves it unchanged.
1. **Question and answer** (3 sentences, includes the hold-out primary metric with its interval)
2. **Data and split**
3. **Columns excluded and why**
4. **Models**: CV table, then the hold-out table copied from `holdout_table.md`
5. **Is it better than the baseline?** Compare intervals; if they overlap, say the gain is not established.
6. **Subgroups**: every slice in `holdout_metrics.json` `subgroups`; flag small `n`
7. **Leakage audit**: probes, verdict, any fix-first rounds and what changed
8. **Limitations**: include everything in `verdict.json` `limitations_to_disclose`

## Never
- Never round in the favorable direction or report only the best metric.
