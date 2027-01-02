---
name: holdout-evaluation
description: Score the CV-selected model and the baselines on the sealed hold-out exactly once, with bootstrap confidence intervals. Use only after a go verdict.
---
# Hold-out evaluation

## Procedure
1. Check `runs/<ds>/verdict.json` says `go`.
2. Run `.venv/bin/python -m dsagent evaluate <ds>`.
3. The harness refuses if the verdict is not `go`, if anything changed after the audit, or if the hold-out was already used. A refusal is final: report it, do not work around it.

## After the number is known
No more changes to features, columns, metric or threshold. A disappointing result is the result.
