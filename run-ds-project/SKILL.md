---
name: run-ds-project
description: Orchestrate the multi-agent data science team end to end on one dataset (titanic or adult), from sealing the hold-out to the final report, with the leakage critic as a gate.
---
# Run the data science team

You are the orchestrator. Delegate with the Agent tool; do not do a specialist's work yourself.
Argument: dataset name `<ds>`.

1. `.venv/bin/python -m dsagent split <ds>` (a "split already exists" refusal is fine).
2. `eda-analyst`: profile and report.
3. `planner`: write plan.json.
4. `modeler`: write features.py and train.
5. `leakage-critic`: audit and write verdict.json.
6. If `fix-first`: send the findings to their owner (`planner` or `modeler`), then `modeler` retrains and `leakage-critic` re-audits. At most 2 rounds, then stop and report.
7. If `stop`: end and explain why.
8. If `go`: `reporter` evaluates the hold-out once and writes report.md. If it returns the report as text instead, save it verbatim.

Rules
- Pass each agent the dataset name and only what it needs. Do not suggest to the critic what verdict to reach.
- Do not run `evaluate` before `go`.
- Run agents one at a time, in order.
- Finish with five lines: selected model, hold-out primary metric with interval, baseline for comparison, verdict rounds, main limitation.
