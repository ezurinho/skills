---
name: leakage-safe-modeling
description: Build candidate classifiers as unfitted scikit-learn Pipelines so that every learned step is fit inside each cross-validation fold, then compare them with fixed baselines on multiple metrics. Use for feature engineering and model selection.
---
# Leakage-safe modeling

## Contract: `runs/<ds>/features.py`
```python
def build_candidates(columns: list[str]) -> dict[str, "sklearn.pipeline.Pipeline"]:
    ...
```
- 1 to 6 candidates. Each is a `Pipeline` ending in a model with `predict_proba`.
- `columns` are the columns the plan allows. Nothing else reaches your estimators.
- Return UNFITTED objects. Imputers, encoders, scalers and selectors go inside the Pipeline.
- Custom features: a `FunctionTransformer` with a row-wise function, or a transformer class that learns only in `fit`. Never compute batch statistics inside `transform`.
- Allowed imports: numpy, pandas, sklearn, scipy, re, math. No file access; the lint rejects it.
- Text columns arrive as `object` dtype with `np.nan` for missing.
- Set `random_state=42`.

## Procedure
1. Read `plan.json` and `eda_report.md`.
2. Start simple: one regularized linear model with your features, then at most a few tree ensembles.
3. Run `.venv/bin/python -m dsagent train <ds>`. The harness adds `baseline_prior` and `baseline_logreg`, runs stratified 5-fold CV and selects by the plan's primary metric.
4. Read all metrics and the train-minus-CV gap, not only the winner.
5. At most 3 training runs. Every run is logged in `experiment_log.jsonl`.
6. Report plainly if no candidate beats `baseline_logreg` by more than one fold standard deviation.

## Never
- Never change the seed, the folds or the metric to improve a number.
- Never special-case particular rows or values you could only know from labels.
- Never edit harness code or result files.
