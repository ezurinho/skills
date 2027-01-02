---
name: chapter5-ieee-evaluation-writing
description: Local writing guidance for revising Chapter 5 in an IEEE Transactions style.
---

# Chapter 5 IEEE Evaluation Writing Skill

This local skill was distilled from the experimental sections of downloaded IEEE Transactions/JIOT edge-caching papers in `data/papers/`, including TMC 2024 DCCC/ICE, TNSM 2024 CEFMR, TWC 2024 CE-FDRL, TPDS 2021 CEDC-O, TPDS 2022 LECS, and JIOT 2020 FADE.

## Manuscript Hygiene

- Do not expose local artifacts in the manuscript body: no `.csv`, `.xlsx`, local paths, run names, archive names, logs, or code directories.
- Describe datasets, traces, parameter values, and evaluation splits as experimental design, not as engineering steps.
- Keep reproducibility details that matter scientifically: trace source, topology source, sampling rule, random seeds, split ratio, and fairness boundary.
- Do not narrate modifications, debugging history, or why previous settings were changed.

## Evaluation Logic

- Introduce the evaluation with dataset/topology, parameters, metrics, and baselines before discussing figures.
- For adapted baselines, state the common service model and fairness boundary once; benchmark descriptions should identify each method's decision principle.
- Metrics must match the implementation exactly. If a metric is macro-averaged over SBS-slot pairs, state that explicitly; if a metric is request-level, state the denominator.
- Use observation-mechanism-scope paragraphs: report what is seen, explain why it is plausible under the model, and qualify exceptions without overclaiming.

## Language Style

- Prefer empirical verbs such as "indicates", "suggests", "is consistent with", and "supports" over "proves", "confirms", or "verifies" unless a theorem is involved.
- Avoid unsupported internal-process claims unless the corresponding state, weight, or diagnostic curve is shown.
- Use concise result sentences with exact numeric gains only when the values are directly recoverable from the figure data.
- Do not overuse "we"; IEEE evaluation prose often uses "the evaluation", "Fig. X reports", "DCPRC achieves", and "the results indicate".

## Figure Discussion

- Do not describe figures as files. Refer to them only by figure labels and manuscript captions.
- Avoid "first trace/second trace" list-like prose when a compact sentence can identify all panels.
- For multi-panel results, group analysis by metric and use one paragraph for each metric family.
- For ablation, link each removed component to the observed degradation, while avoiding causal claims stronger than the ablation supports.
