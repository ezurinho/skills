---
name: gametest
description: Write and run Godot 4 regression tests, scene checks and import checks. Use for a reproduced bug, test coverage for gameplay logic, a failing test suite, or verification before a milestone. Does not replace visual playtesting or performance profiling.
argument-hint: "[plan | run import|scenes|script | regression <bug>]"
allowed-tools: Read Glob Grep Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/scripts/run-tests.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/install-template.mjs *)
---

# Godot tests

!`node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs gametest || echo GATE_UNAVAILABLE`

`NO_CONFIG` needs devinit; `CONFIG_ERROR` needs policy repair. Preserve the installed test framework. Read its local runner/help before choosing flags; do not install or switch frameworks merely to add a test.

For a regression, reproduce the player's failure, choose the smallest observable assertion, run it against the broken behavior, fix the cause, and run it again. Test an outcome such as restored health or an emitted event, rather than the spelling of the implementation. For a small reversible presentation edit, a runtime check can be sufficient.

## Run checks

- Import: `node ${CLAUDE_SKILL_DIR}/scripts/run-tests.mjs import`.
- Scenes: `node ${CLAUDE_SKILL_DIR}/scripts/run-tests.mjs scenes res://levels/example.tscn`. Install `stopgen/templates/verify_scenes.gd` at `<project_dir>/tools/verify_scenes.gd` if absent; never overwrite a project version.
- Standalone suite: `node ${CLAUDE_SKILL_DIR}/scripts/run-tests.mjs script res://tests/suite.gd`. The suite emits exactly one `GAME_TEST_RESULT: N passed, M failed`, with N greater than zero and M zero. The runner also rejects non-zero exits, engine errors and timeouts.
- Installed GUT/GdUnit4: use its confirmed local command and inspect its test count, skips, failures and exit code. The standalone runner's marker is not a wrapper for those frameworks.

When there is no framework, [templates/test_runner.gd](templates/test_runner.gd) provides a small `SceneTree` suite. Override `_run()`, call `check()` for actual behavior, then `finish()`. The unfilled template deliberately fails with zero tests. Async tests must await completion before `finish()`; release temporary nodes and resources.

Use deterministic inputs/seeds where appropriate. Keep player saves isolated through the project's supported test-data path. Do not execute destructive save tests against the user's real data.

Report the command, engine version, tested behavior, counts and failures. A scene-load check does not run `_ready()`; a headless test does not establish visual correctness, controller usability or fun. Keep unavailable checks marked `NOT VERIFIED`. The external reviewer belongs to `evilvideogamenerd`, measured profiling to `gameperf`.
