---
name: problem-framing
description: Turn a tabular classification task into a written plan before any modeling - target, primary metric, and a use/exclude decision for every column based on whether it exists at prediction time. Use at the start of a data science project.
---
# Problem framing

Decide what "honest" means for this problem before seeing any model score.

## Inputs
- `datasets/<ds>.json`: task statement and column descriptions
- `runs/<ds>/split.json`: sizes and class balance
- `runs/<ds>/eda_profile.md`: training-split profile

## Procedure
1. State the prediction moment: what is known *at that instant*?
2. For each column ask, in this order:
   - Is the value created after, or because of, the outcome? Exclude.
   - Is its *missingness* explained by the outcome? Check "positive rate when missing". Exclude if so.
   - Is it a sampling or bookkeeping field with no causal meaning for the target? Exclude or justify.
   - Is it redundant with another column? Keep one.
   - Is it sensitive (sex, race, origin)? You may keep it, but say so and require a subgroup check.
3. Pick ONE primary metric from `roc_auc`, `average_precision`, `balanced_accuracy`, `neg_log_loss`, with a reason tied to class balance and use. It cannot change after training starts.

## Output: `runs/<ds>/plan.json`
```json
{
  "prediction_moment": "...",
  "primary_metric": "roc_auc",
  "primary_metric_reason": "...",
  "columns": {"<every column>": {"use": true, "reason": "..."}},
  "risks": ["..."]
}
```
Every column in the dataset config needs an entry. The harness refuses an incomplete plan.

## Never
- Never decide to keep a column because it raises the score.
- Never open anything under `data/`.
