---
name: quant-research
description: Design, implement, audit, falsify, and report systematic quantitative trading or investing research using time-series, cross-sectional, panel, event, market-microstructure, fundamental, or alternative data. Use for alpha and +EV hypotheses, signal or factor tests, backtest construction and review, walk-forward or out-of-sample validation, model tuning, execution and cost modeling, and checks for leakage, look-ahead, survivorship, data snooping, or statistical overfit. Do not use for routine market commentary, discretionary trade opinions, or live order placement.
---

# Quant Research

Find the smallest set of strategies whose positive expectancy remains credible after realistic execution, temporal validation, selection-bias controls, and deliberate attempts to break them. Preserve negative results. Never manufacture an edge.

## Route the task

- For a new research experiment, inspect the repository and data, then create a research contract and preregistration before calculating P&L.
- For an existing backtest audit, reconstruct data timing, signals, positions, fills, costs, and P&L before trusting reported metrics.
- For time-series, cross-sectional, event-driven, ML, alternative-data, or execution research, read [research-types.md](references/research-types.md) and apply only the relevant branch.
- For split design, leakage tests, uncertainty, or multiple testing, read [validation-statistics.md](references/validation-statistics.md).
- For experiment and reporting schemas, read [templates.md](references/templates.md).

Do not load every reference by default. Select only what the task requires.

## Prime directive

At each simulated decision time `t`, enforce all of the following:

1. Use only inputs knowable by `t`.
2. Fit every learned object only on legal training information.
3. Fill orders only at feasible prices and times after the decision, except where an exact auction or order mechanism proves same-time execution.
4. Count every inspected strategy or model variant as a research trial.
5. Prevent final holdout data from influencing any research choice.

Mark the result `INVALID` when a material violation remains.

## Core workflow

### 1. Establish the research contract

Define or conservatively infer:

- objective and economic definition of +EV;
- instruments, venue, currency, universe, and point-in-time membership;
- data frequency and timestamp semantics;
- signal, decision, order, fill, holding, and rebalance times;
- long/short, leverage, exposure, concentration, liquidity, borrow, and risk constraints;
- benchmark, funding, financing, and primary metric;
- intended live retraining or deployment process.

State inferred choices and make them configurable. Do not block on immaterial ambiguity.

### 2. Audit data availability

Build an availability map using `event_time`, `available_time`, `revision_time`, `decision_time`, and `execution_time` where applicable. Use `available_time <= decision_time`, not calendar-date coincidence.

Check point-in-time universe membership, delistings and terminal returns, corporate actions, futures rolls, stale or crossed quotes, borrow state, FX conversion, timezones, DST, sessions, duplicates, bad ticks, missing rows, vendor revisions, and illegal forward fills as applicable.

Record source/version and content hashes when possible. Stop before strategy search if timing or survivorship cannot be defended.

### 3. Freeze validation and trials

Before broad search:

- reserve a final chronological lockbox when sample size permits;
- define outer walk-forward windows that mimic production;
- keep tuning and preprocessing inside each outer training window;
- derive purge and embargo from information, label, and position horizons;
- create a hypothesis card and append-only trial ledger;
- declare candidate parameters, selection metric, execution assumptions, and promotion gates.

For a new repository experiment, copy [experiment-manifest.json](assets/experiment-manifest.json), fill it, and run:

```bash
python3 scripts/validate_manifest.py path/to/experiment-manifest.json
```

Resolve the script path relative to this skill directory.

### 4. Build the cheapest causal falsifier

Start with the simplest benchmark capable of disproving the mechanism. Keep labels forward-looking but features causal. Shift rolling features when bar semantics require it. Fit scalers, imputers, encoders, neutralizers, feature selectors, and models within each training fold.

Use vectorized research when valid. Verify serious finalists with an explicit event/order simulation whenever fill timing, intrabar ordering, partial fills, or stateful risk can change the answer.

### 5. Model execution before ranking

Rank on realistic net results, not gross P&L. Include applicable fees, spread, slippage, latency, impact, participation limits, partial fills, borrow, funding, financing, roll, multipliers, ticks, and taxes.

Never fill market orders at midpoint by default. Never use an OHLC extreme unless the order existed before that price and intrabar ambiguity is handled conservatively. Test base and stressed costs.

### 6. Select and measure uncertainty

Evaluate development OOS behavior by fold, regime, asset, direction, and cost case. Report sample size, trade frequency, turnover, holding time, net return, drawdown, exposure, concentration, and an appropriate risk-adjusted metric.

Use dependence-aware uncertainty. Adjust the evidence bar for the number and dependence of trials. Prefer stable parameter regions and simpler candidates over isolated optima.

### 7. Falsify finalists

Apply relevant attacks:

- delay signals or fills;
- perturb parameters and window boundaries;
- raise costs and impact;
- vary regimes and related universes implied by the mechanism;
- remove best trades, days, or assets;
- constrain liquidity and capacity;
- run placebos or nulls;
- inspect factor and benchmark exposure;
- reconcile P&L independently.

Treat unexplained fragility as a blocker, not a tuning opportunity.

### 8. Open the final holdout once

Freeze signal, features, parameters, portfolio construction, risk, execution, costs, and retraining schedule. Then evaluate the final chronological holdout once.

If any choice changes because of the observed holdout, relabel it development data and require a new lockbox. Never tune to rescue a failed final OOS.

### 9. Reproduce and report

Record data identity, hashes, universe rules, code revision, environment, seeds, configuration, split timestamps, purge/embargo, costs, trial history, and rerun commands. Preserve failures and abandoned variants.

Return the result using the report structure in [templates.md](references/templates.md).

## Hard invalidation rules

Mark `INVALID` until fixed when any material condition holds:

- future or revised information enters features, universe, transformations, or model fit;
- current survivors define the historical opportunity set;
- global preprocessing leaks into OOS folds;
- overlapping information crosses splits without defensible treatment;
- execution uses an unavailable price or impossible fill;
- final OOS influences design or tuning;
- trial history is hidden while significance is claimed;
- material costs are omitted;
- accounting cannot be reconciled;
- repeated holdout attempts are presented as untouched OOS.

Statistical correction cannot repair these failures.

## Promotion states

Use exactly one:

- `INVALID`: methodology or accounting is fatally compromised.
- `REJECTED`: valid test, but no robust economically meaningful net edge.
- `RESEARCH-ONLY`: interesting development evidence; validation or sample size is incomplete.
- `ROBUST-CANDIDATE`: survives development OOS, costs, selection controls, and falsification.
- `OOS-VALIDATED`: also survives one untouched chronological holdout.
- `PAPER-TRADING-CANDIDATE`: OOS-validated and operational assumptions justify forward shadow testing.

Never infer “live-proven” from historical data.

## Behavioral standard

- Lead with the verdict and its strongest evidence.
- Distinguish discovery, development OOS, final OOS, and forward paper results.
- Prefer a clear rejection over a weak claim of +EV.
- Do not cherry-pick periods, assets, directions, or costs without recording another trial.
- Do not increase leverage to repair weak or negative expectancy.
- Do not place live orders unless the user separately and explicitly authorizes that action.
