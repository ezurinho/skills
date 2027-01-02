---
name: modeling
description: Train baselines first, then stronger models, compare them with stratified cross-validation on train only, and pick the winner by a metric declared before training.
version: 1.0
agent: ModelerAgent
checks:
  - {id: MODEL_BASELINES_FIRST, severity: STOP, rule: "A DummyClassifier and a LogisticRegression are evaluated before any other model"}
  - {id: MODEL_CV_STRATIFIED, severity: STOP, rule: "Model comparison uses StratifiedKFold with a fixed seed"}
  - {id: MODEL_PRIMARY_METRIC_PREDECLARED, severity: STOP, rule: "Selection metric comes from the config, written before any model was trained"}
  - {id: MODEL_NO_HOLDOUT_ACCESS, severity: STOP, rule: "The HoldoutVault was not opened during modeling"}
  - {id: MODEL_THRESHOLD_FROM_OOF, severity: FIX, rule: "Any decision threshold is tuned on out-of-fold train predictions, not the hold-out"}
---

# Skill: modeling

## Procedure
1. **Pre-registration.** Read `primary_metric` from the config (e.g. `roc_auc`).
   It is fixed before training so we cannot shop for the metric that looks best.
2. **Baselines.**
   - `DummyClassifier(strategy="most_frequent")` — the score you get for free.
   - `LogisticRegression` on the full Pipeline — the simple, interpretable bar.
3. **Candidates.** A small, fixed list (Random Forest, HistGradientBoosting).
   Keep the list short and declared up front: trying 500 configurations and
   reporting the best one is itself a form of overfitting to the CV folds.
4. **Cross-validation.** `StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)`,
   `cross_validate` with several scorers. Report mean ± std for each.
5. **Selection.** Highest mean primary metric. If the winner beats logistic
   regression by less than one CV standard deviation, say so — the simpler
   model may be the better choice.
6. **Threshold.** If a threshold other than 0.5 is used, choose it on
   out-of-fold predictions (`cross_val_predict`) from train only.
7. Refit the selected Pipeline on the full training split.

## Outputs
- `05_model/cv_results.csv`, `05_model/selection.json`, `05_model/model.joblib`.

## Must not
- Must not open the hold-out.
- Must not change the primary metric after seeing results.
- Must not drop folds or seeds that "look unlucky".

## Verdict
- **GO** — baselines present, stratified CV, declared metric, vault sealed.
- **FIX-FIRST** — threshold tuned on the wrong data.
- **STOP** — no baselines, unstratified CV, or hold-out touched.
