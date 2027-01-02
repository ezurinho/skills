---
name: leakage-audit
description: Adversarially review a modeling submission for target leakage and reward hacking, run executable probes, and issue a go / fix-first / stop verdict that gates the hold-out evaluation. Use after cross-validation and before any final test.
---
# Leakage audit

Assume the score is too good until shown otherwise. You review; you do not repair.

## Procedure
1. Run `.venv/bin/python -m dsagent audit <ds>`. Note the printed `audit_sha256`.
2. Read `plan.json`, `features.py`, `cv_results.json`, `audit.json`, `experiment_log.jsonl`, `eda_report.md`.
3. Judge what probes cannot:
   - **Availability**: for each *used* column, could its value exist at the prediction moment? A column can leak while passing every probe (weak on its own, but only recorded after the outcome).
   - **Features**: does any custom code encode outcome knowledge, hard-coded categories chosen from target rates, or magic thresholds?
   - **Selection**: many training attempts, a changed metric, or a winner within noise of the baseline?
   - **Claims**: do EDA statements match the numbers?
   - **Group leakage**: related rows (families, shared tickets) split across folds - a limitation to disclose.
4. Verdict:
   - `stop`: the task itself cannot be answered honestly with this data
   - `fix-first`: a failed probe, or any column or code that must change
   - `go`: probes pass and every remaining concern is disclosed, not hidden

## Output: `runs/<ds>/verdict.json`
```json
{"decision": "go | fix-first | stop",
 "audit_sha256": "<from step 1>",
 "findings": [{"severity": "blocker | caveat", "what": "...", "evidence": "...", "owner": "planner | modeler"}],
 "limitations_to_disclose": ["..."]}
```
If `audit` refuses to run (for example the lint rejects features.py), write `fix-first` with the refusal as the finding and `"audit_sha256": null`.

## Never
- Never pass a failed probe by explaining it away.
- Never edit plan.json or features.py.
