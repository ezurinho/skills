---
name: paper-experiment-reproduction
description: Use when reproducing, repairing, auditing, rerunning, tuning, or extending paper experiment code for this project, especially DCPRC/HPRCC experiments, MovieLens-EUA trace construction, MEC caching benchmarks, sensitivity/convergence/ablation studies, metric alignment, result caching, or paper-table/figure consistency. This skill captures the hard-won reproduction workflow and common pitfalls from the completed experiment implementation.
---

# Paper Experiment Reproduction

Use this skill before changing or running paper experiment code, benchmark implementations, dataset construction, metric definitions, parameter sweeps, convergence/ablation scripts, or result-generation workflows.

If the task may write manuscript figures or result assets, first use `codex-skills/paper-asset-safety/SKILL.md`.

## Core Principle

The experiment must reproduce the paper, not a convenient simulator. Every code path should be traceable to one of these sources:

- the paper's method, algorithms, equations, metrics, or Table 2 parameters;
- the cited benchmark paper's decision rule or objective;
- the real dataset constraints, with any adaptation explicitly bounded and documented;
- an engineering surrogate required because source code or side information is unavailable.

Do not silently invent easier algorithms, proxy datasets, or metric variants.

## Required Workflow

1. Lock the scientific contract before coding.
   - Read the relevant paper sections and `paper/TCE.tex` before modifying code.
   - Identify fixed experimental constants such as `l`, `G`, `n`, slot size, cache capacity defaults, link parameters, seeds, and trace splits.
   - Separate fixed scenario parameters from tunable algorithmic parameters. Do not tune `l`, `G`, `n`, slot size, or dataset scope merely to improve results.

2. Build the real trace faithfully.
   - Use MovieLens-25M for chronological content requests and EUA Melbourne sites for SBS topology.
   - Select SBSs inside the configured Melbourne deployment region, not across all Australia.
   - Preserve MovieLens temporal ordering after sampling; sampling may cap workload size, but it must not collapse evaluation onto early timestamps only.
   - For catalog-size sweeps, sample from the full content population with popularity-stratified buckets; do not use only top-`n` contents unless the paper says so.
   - Treat `e_i` as a fixed storage capacity in GB, not as a percentage of catalog size.
   - If raw user points are too sparse, use the documented SBS-balanced virtual UE expansion so each selected SBS can receive ingress requests.

3. Implement the paper's own structure first.
   - Use the demand-aware SBS graph partition, region-local ownership, owner shards, proactive active-inference refresh, and MASBL reactive update for DCPRC.
   - MASBL experts must be explicit and recorded in Table 2; the validated default is Double DQN plus Dueling DQN.
   - Convergence instrumentation must record the paper quantities, not ad hoc rewards or diagnostics. If a plotted quantity is a proxy, label and explain it as such.
   - Keep proactive and reactive time scales consistent. For example, 900 slots with a 30-slot proactive interval yields 30 proactive updates; do not mix slot-level and round-level x-axes without stating it.

4. Reproduce benchmarks conservatively.
   - Keep benchmark names fixed once selected; do not replace a benchmark just because it is hard to implement.
   - Reproduce the cited paper's placement/update principle as closely as the common MovieLens-EUA setting permits.
   - If a paper requires unavailable traces, deployment software, or side information, implement a bounded engineering surrogate and document the boundary in `experiments/BENCHMARK_AUDIT.md`.
   - Use the same request stream, topology, cache budget, cooperative lookup model, link model, and metrics for all methods.
   - Compare cooperative caching methods under cooperative service; avoid making baselines ingress-only unless the cited method is inherently non-cooperative and that limitation is intended.

5. Keep metric semantics exact.
   - ARD and ABT are SBS-slot macro averages with idle SBS-slot pairs contributing zero in the current paper.
   - AHR is request-level: total edge-hit requests divided by total evaluated requests.
   - Do not change a metric in code without updating the LaTeX definition, CSV outputs, and figure interpretation.
   - When `l` varies, explain ARD/ABT carefully because their denominators include all SBS-slot pairs.

6. Validate with smoke runs before full sweeps.
   - Start with one default point (`l/G=1000/34`, `n=10000`, `e_i=4 GB`) and inspect ARD, ABT, AHR, request count, SBS-load distribution, and partition balance.
   - Check that hit rates are plausible under cache capacity and catalog size; very high hit rates for every method usually indicate an overly easy cache scope, request distribution, or benchmark lookup bug.
   - Check that DCPRC is competitive overall, but do not force every single point to be best if the paper can explain a small exception.
   - Only after smoke results are plausible should sensitivity, convergence, and ablation sweeps run.

7. Use caches deliberately.
   - Reuse trace caches for algorithm-only sweeps such as cache capacity, expert choice, or learning parameters.
   - Invalidate trace caches after changing trace-defining parameters, schema, dataset validation, content sampling, deployment city/radius, request expansion, partitioning, or ownership.
   - Use a new output directory or result-cache namespace after metric, benchmark, trace, or algorithm-semantics changes. Never mix old and new CSVs in a figure.
   - Parallel workers must use seed- or expert-specific result-cache files to avoid concurrent writes.

8. Protect manuscript assets.
   - Generate plots and CSVs into staging or experiment output directories first.
   - Do not write directly into `paper/experiment_figures`, `paper/results`, or `paper/result` unless the user approves exact target replacement and a backup exists.
   - Never overwrite user-polished figures while trying to "refresh" results.

## Reproduction Gates

Before accepting a run as paper-grade, check these gates:

- Dataset gate: MovieLens archive and EUA CSVs validate; deployment is Melbourne-centered; selected SBS count matches `l`; every region is non-empty.
- Trace gate: request count, slot count, warm-up/validation/test split, chronological ordering, and content sampling mode match the paper.
- Partition gate: region count equals `G`; region sizes are plausible; map visualization uses all active SBSs.
- Metric gate: code formulas match the LaTeX metric definitions and plotted CSV columns.
- Benchmark gate: every baseline has an audit note tying implementation to the cited paper and listing any surrogate boundary.
- Sensitivity gate: one variable changes at a time, except the coupled `l/G` sweep; default values are held fixed elsewhere.
- Convergence gate: x-axis semantics match the recorded quantity; slot-level curves and proactive-round curves are not conflated.
- Ablation gate: each variant removes exactly the named module and keeps all unrelated settings unchanged.
- Asset gate: generated figures and CSVs are staged or backed up before manuscript replacement.

## Common Failure Modes

- Using a convenient public dataset instead of the paper's intended MovieLens-EUA setting.
- Selecting SBSs over the whole country instead of a realistic city-scale MEC deployment.
- Assigning too few user/request points, leaving most SBSs idle and distorting macro-averaged metrics.
- Treating cache capacity as a percentage of catalog size, which breaks controlled `n` sweeps.
- Computing AHR as a macro-average when the paper defines global hit requests divided by total requests.
- Allowing every benchmark to search the same global cache scope, making all hit rates unrealistically high.
- Replacing hard benchmarks with unrelated easier baselines instead of implementing bounded surrogates.
- Recording convergence over rounds in one plot and slots in another without clear alignment.
- Smoothing convergence curves so heavily that the real trend is hidden.
- Reusing stale result caches after metric or trace semantics changed.
- Regenerating manuscript figures over user-polished files.

## Useful Local Files

- `experiments/README.md`: current commands, dataset setup, default parameters, cache notes.
- `experiments/BENCHMARK_AUDIT.md`: benchmark fidelity and surrogate boundaries.
- `experiments/config.py`: fixed and tunable parameters.
- `experiments/real_data.py`: MovieLens-EUA trace generation and validation.
- `experiments/partition.py`: demand-aware graph partitioning.
- `experiments/metrics.py`: ARD/ABT/AHR implementation.
- `experiments/runner.py`: trace/result cache keys and parallel execution.
- `experiments/sensitivity.py`: `l/G`, `n`, and `e_i` sweeps.
- `experiments/convergence.py`: convergence instrumentation.
- `experiments/ablation.py`: ablated DCPRC variants.
- `experiments/select_experts.py`: MASBL expert-pool validation.

## Final Reporting

When finishing an experiment reproduction task, report:

- dataset and topology used;
- fixed parameters and changed parameters;
- benchmarks and any surrogate boundaries;
- metric definitions used by code;
- output locations for CSVs and figures;
- whether result caches were reused or invalidated;
- whether any manuscript assets were modified.
