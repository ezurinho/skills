---
name: gameperf
description: >-
  Performance work for Godot 4 games, driven by measurement: budgets for frame time, memory and load times on the target hardware, profiling with Godot's profiler, monitors and a benchmark runner, a log of before/after measurements, and an optimization catalog applied only where a measurement points. Modes: budget, profile, bench, optimize, audit.
when_to_use: >-
  "the game is slow/stutters/lags", "optimize", "will it run on <hardware>", "frame rate", "memory", "loading takes long", setting performance budgets, before alpha and release gates.
argument-hint: "[budget | profile <scene> | bench [scene] | optimize <problem> | audit]"
allowed-tools: Read Glob Grep Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/scripts/perf-audit.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/install-template.mjs *)
---

# GAMEPERF — measure first, then optimize

## Performance settings (live)

!`node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs gameperf || echo GATE_UNAVAILABLE`

- `NO_CONFIG` → stop and run the devinit skill first.
- `CONFIG_ERROR` → repair and validate the policy before continuing; do not substitute defaults.
- Copy a template into the project with `node ${CLAUDE_SKILL_DIR}/../../scripts/install-template.mjs <skill>/templates/<file> <destination>` (it never overwrites). Templates with `{{placeholders}}` are read, filled and written instead.

## Modes (`$ARGUMENTS`)

| Argument | What to do |
|---|---|
| `budget` | Agree the budgets with the user: target hardware (`min_spec`), target FPS → frame budget (1000 / fps ms), split for script, physics and rendering if useful, memory, boot and level load times. Write them to `docs/perf/log.md` (template `templates/perf-log.md`). Changing the config is the user's confirmation |
| `profile <scene>` | Profiling procedure below; report what dominates the frame |
| `bench [scene]` | Install `templates/bench_runner.gd` as `<project_dir>/tools/perf/bench_runner.gd` (user OK), make or pick a benchmark scene, and give the user the command to run on the target hardware. Record the CSV in the log |
| `optimize <problem>` | The optimization loop below |
| `audit` | Run `node ${CLAUDE_SKILL_DIR}/scripts/perf-audit.mjs`; list smells by likely impact. They are hints where to measure, not findings |

## Rules

1. **No optimization without a measurement** that shows a budget is exceeded, on stated hardware with a stated build type. "Feels slow" starts a profile, not a refactor.
2. **Frame time percentiles** (p50/p95/p99, worst frames), never average FPS alone.
3. **Biggest measured cost first.** Identify CPU vs GPU and the dominant item before choosing a fix ([references/optimization-catalog.md](references/optimization-catalog.md)).
4. **Before and after**, same scene, same hardware, same build type, logged in `docs/perf/log.md`. Keep the change only if the gain is real; revert otherwise.
5. **No premature tricks.** No pools, caches, threads, Servers API or native code without a measurement that justifies them and, for architectural changes, the user's approval (ecspowerup).
6. **Claims need numbers.** "It runs at 60 FPS" means a logged measurement on the named hardware; otherwise `NOT VERIFIED`. An agent without access to the target hardware says so and gives the user the exact command to run.

## Profiling procedure

1. Reproduce the problem in a repeatable way (a benchmark scene, a fixed camera path or a recorded input sequence).
2. Read the monitors: frame time vs process time vs physics time; draw calls and objects; memory and orphan nodes.
3. CPU-bound (high process or physics time) → the Profiler: the top functions by self time.
   GPU-bound (low CPU times, high frame time) → the Visual Profiler, then GPU tools.
   Stutter (spikes) → pipeline compilation monitors, loading on the main thread, GC-like spikes from mass freeing.
4. Write down the hypothesis: "X costs Y ms of the 16.6 ms budget because Z."
5. Change one thing; re-measure; log it.

Tools and numbers: [references/profiling.md](references/profiling.md).

## Optimization loop

`measure → hypothesis → one change → re-measure → log → keep or revert`, repeated until the budget is met. Stop when it is met. Cleaner code beats micro-gains that nobody needs.

## Gates

At `strict` rigor the alpha gate wants a performance baseline in `docs/perf/`; the release-candidate gate asks the user to confirm budgets were met on `gameperf.min_spec` (antislop-game `gate`).
