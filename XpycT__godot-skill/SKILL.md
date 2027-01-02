---
name: XpycT__godot-skill
description: Use for Godot 4.7.2 projects. Implement, review, debug, and validate GDScript, scenes, resources, shaders, editor tooling, procedural generation, CLI runs, tests, exports, and worktrees while enforcing 4.7.2 API compatibility.
version: 1.1.0
author: XpycT
license: MIT
metadata:
  hermes:
    tags: [godot, godot-4, godot-4.7, gdscript, game-development]
    related_skills: []
---

# Godot 4.7.2

## Overview

Use Godot 4.7.2 semantics and the versioned 4.7 documentation. Treat the exact project, platform, renderer, plugins, and export target as part of correctness.

## When to use

Use this skill for a project that targets Godot 4.7.2 stable, especially when changing `project.godot`, GDScript, scenes, resources, shaders, imports, addons, editor tools, procedural generation, tests, exports, or worktree-based development.

Do not use it as proof that a newer or older Godot API is compatible. For a project pinned to another engine version, use that version's documentation and validation binary instead.

## Establish the project contract

1. Locate the intended `project.godot` and repository/worktree root.
2. Read repository instructions before editing. Preserve the project's architecture, naming, typedness, renderer, addons, and test framework unless the task asks to change them.
3. Resolve the Godot executable from repository instructions or the user. Prefer that exact path over a different `godot` on `PATH`. On the user's Windows environment, search `D:\Games\Godot` before concluding that Godot is unavailable. The bundled Python tools perform this discovery and still reject any version other than 4.7.2 stable.
4. Run `<godot> --version` and require a `4.7.2.stable` build. Report a mismatch instead of silently validating with another version.
5. Identify affected scenes, resources, autoloads, input actions, plugins, and export targets before making changes.

## Use canonical documentation

Versioned **4.7 docs only** — never `/stable/`, `/latest/`, or master-branch examples as proof of 4.7.2 API existence. Full link index: [references/docs-links.md](references/docs-links.md).

Key entry points:
- [Godot 4.7 documentation](https://docs.godotengine.org/en/4.7/)
- [Class reference](https://docs.godotengine.org/en/4.7/classes/)
- [GDScript](https://docs.godotengine.org/en/4.7/tutorials/scripting/gdscript/index.html)
- [Upgrading from 4.6 to 4.7](https://docs.godotengine.org/en/4.7/tutorials/migrating/upgrading_to_godot_4.7.html)

Open the exact 4.7 class page before using an unfamiliar method, property, signal, annotation, enum, CLI flag, or project setting.

Read [references/gdscript-scenes-and-resources.md](references/gdscript-scenes-and-resources.md) when authoring public GDScript APIs, custom resources, scene ownership, runtime instantiation, or manually serialized files.

Read [references/automation.md](references/automation.md) before using the bundled executable resolver, import wrapper, whole-project validator, structured log parser, bounded runner, scenario runner, or GUT/GdUnit4 wrapper.

Read [references/debugging.md](references/debugging.md) when diagnosing Godot runtime, parse, resource, shader, timeout, or structured-log failures.

Read [references/runtime-patterns-3d.md](references/runtime-patterns-3d.md) when implementing 3D pools, one-shot particles, VFX recycling, or Resource schema validation.

Read [references/space-systems.md](references/space-systems.md) when implementing physics queries, sector streaming, seeded generation, performance budgets, signal architecture, or layered tests for a 3D simulation.

Read [references/localization.md](references/localization.md) when adding locales, translation files, translated UI, pluralization, font fallbacks, or RTL/CJK checks.

Read [references/tween.md](references/tween.md) when adding code-driven punches, fades, shakes, UI motion, delayed callbacks, or other runtime-only animation. Copy `assets/templates/runtime/safe_tween.gd` for retriggerable single-owner Tween state.

Read [references/vfx_2d.md](references/vfx_2d.md) when adding 2D particles, lights, shadows, trails, parallax, tile layers, blend modes, or canvas effects.

Read [references/grid-shader.md](references/grid-shader.md) when adding a world-space 3D tactical grid, sensor-radius fade, intersection points, asteroid depth occlusion, or shader-driven map overlays.

## Follow the implementation workflow

1. Inspect neighboring code and serialized files before choosing a pattern.
2. Prefer the smallest coherent change. Avoid unrelated scene re-saves, import churn, UID churn, or formatting sweeps.
3. Keep reusable data in `Resource` classes and runtime hierarchy/lifecycle behavior in `Node` or `SceneTree` classes.
4. Keep procedural generation split into pure data generation and main-thread scene application. Make seeds explicit and store generation parameters in a resource. Read [references/procedural-generation.md](references/procedural-generation.md) for generation, threading, streaming, or reproducibility work.
5. Copy and adapt templates from `assets/templates/` when starting a new scene, custom resource, or deterministic generator. Read [references/templates.md](references/templates.md) first.
6. Validate at the narrowest useful level, then run the affected scene or project. Read [references/commands-and-validation.md](references/commands-and-validation.md) before running CLI checks. Prefer the bundled JSON-emitting scripts when shell access and Python are available.
7. Report the executable/version, commands, exit codes, meaningful diagnostics, untested behaviors, and any manual checks still required.

## Choose the authoring surface

- Edit `.gd` directly for code and edit simple, understood `.tscn`/`.tres` structures as text when ownership, resources, connections, and UIDs are clear.
- Prefer runtime generation for large procedural worlds. Keep a small authored scene shell and instantiate reusable `PackedScene` templates or nodes from generated data.
- Prefer a checked-in `@tool` script or editor plugin when deterministic editor-time generation must be repeatable by other developers.
- Use the Godot editor or an editor MCP for visual placement, animations, imported assets, skeletons, navigation data, visual shaders, and opaque subresource graphs. MCP is optional for ordinary code and simple scene creation.
- Never let an editor/MCP operate on a different checkout or worktree than the files being edited.

## Apply GDScript conventions

- Preserve local conventions when they are consistent; otherwise follow the official 4.7 style guide.
- Use UTF-8 without BOM, LF line endings, tabs for indentation, and one final newline.
- Use `snake_case` for files, functions, variables, and signals; `PascalCase` for classes and nodes; `CONSTANT_CASE` for constants and enum members.
- Match a `class_name` to its `snake_case.gd` filename.
- Prefer static types for public APIs, exported data, collections with a stable element type, and non-obvious return values. Do not mass-convert unrelated dynamic code.
- Order declarations consistently with the official style guide and neighboring scripts. Keep engine callbacks in lifecycle order.
- Use signals for decoupled notifications. Use direct typed calls where ownership is clear; avoid stringly typed `call()`, `get()`, and `set()` unless dynamic dispatch is intentional.
- Use `@export` for designer-controlled values and `@onready` for scene references that exist after entering the tree. Validate required exported references explicitly.
- Do not suppress warnings without a narrow annotation and a reason. Do not globally weaken warning settings to make a change pass.
- Avoid work in `_process()` or `_physics_process()` when an event, timer, signal, or dirty flag is sufficient.

## Enforce compatibility

- Target Godot 4.7.2 stable. Do not assume Godot 3.x compatibility.
- Do not introduce Godot 4.8+, `latest`, or master-only APIs without explicit approval and a version migration plan.
- Treat experimental, platform-specific, renderer-specific, editor-only, low-level server, threading, native-extension, and third-party addon APIs as gated.
- Read [references/compatibility-and-api-gates.md](references/compatibility-and-api-gates.md) whenever a task touches migration, rendering, physics, XR, audio, editor plugins, threads, GDExtension, C#, Web, mobile, or an unfamiliar API.
- Preserve existing resource formats and renderer settings unless changing them is part of the request.
- Never infer runtime compatibility from parsing alone.

## Protect worktrees and editor state

- Resolve and display the active worktree root before running Godot or editing project files. Pass its absolute path with `--path`.
- Use one Godot Editor process per worktree path. Never open or validate the source checkout when the requested work belongs to another worktree.
- Keep `.godot/` worktree-local and untracked. Never copy or commit its import cache, editor state, shader cache, or generated metadata.
- Remember that worktrees with the same project name normally share the same OS-level `user://` directory. Back up saves and isolate test data before running destructive migrations, save-format tests, or multiple instances.
- Do not switch branches, move a worktree, or rewrite many project files while its editor is open. Close the editor first.
- Do not hand-edit a `.tscn` or `.tres` that has unsaved changes in the editor. Avoid concurrent text and editor saves.
- Prefer text edits for small, understood scene/resource changes. Use the editor for complex animations, imported assets, skeletons, navigation data, visual shaders, or opaque subresource graphs.
- Launch the GUI editor only when the user requested it or visual/editor-only validation is necessary. Opening the editor can import assets and modify local editor state.
- Treat `@tool` scripts and `EditorPlugin` code as state-changing code. Inspect them before importing or opening the project.
- Resolve scene/resource merge conflicts structurally. Do not blindly choose one side of UID, node ownership, connection, or subresource conflicts.

## Require headless validation

Run headless validation after modifying scripts, scenes, resources, shaders, `project.godot`, addons, import settings, or export settings, unless the environment cannot run the required 4.7.2 binary. If blocked, show the attempted command and exact blocker.

For a trusted project, `python scripts/validate_project.py <project> --pretty` performs a whole-project load pass. Use `python scripts/run_project.py <project> --scene res://path/to/scene.tscn --pretty` for a bounded runtime smoke test and `python scripts/run_scenario.py <project> <scenario.json> --pretty` for focused runtime assertions. These tools do not isolate `user://` and do not replace visual, platform, or export testing.

At minimum:

1. Verify the engine version.
2. Import changed dependencies when imports may be stale.
3. Parse each directly changed GDScript where practical.
4. Launch every directly affected scene for a bounded number of frames.
5. Build C# solutions with the matching Mono executable before running, validating, or testing a project with a root `.csproj`.
6. Run the project's existing automated tests without substituting a different framework, and require evidence that at least one test executed.
7. Inspect complete stdout and stderr; an exit code of zero or a clean truncated tail alone is insufficient.

Use `--rendering-method gl_compatibility --audio-driver Dummy --disable-crash-handler --quit-after 2` as a diagnostic fallback when the default headless renderer is unreliable, but report that fallback and still require target-renderer testing for renderer-sensitive work. Test a requested Windows console executable separately from the ordinary executable and report their results separately.

Headless success proves only that the exercised path loaded and ran for the tested frames. It does not prove input, focus, windowing, audio output, GPU/renderer visuals, timing-sensitive behavior, network peers, exports, or full gameplay. Require targeted automation or a manual editor/game run for those behaviors.

## Common pitfalls

1. **Wrong documentation branch:** `/stable/` or `/latest/` may describe 4.8+. Re-open the same page under `/en/4.7/`.
2. **Wrong worktree:** an editor or MCP attached to the main checkout will not see changes in a feature worktree. Compare absolute project paths before editing or running.
3. **Shared resources:** loaded `Resource` instances are cached and may be shared. Duplicate intentionally when per-instance mutable state is required.
4. **False determinism:** a fixed seed is not enough if iteration order, global randomness, floating point, threading, or engine versions differ.
5. **Text serialization damage:** do not hand-edit complex ownership, animation, imported-resource, or subresource graphs without focused load validation.
7. **Parse-only confidence:** `--check-only` does not prove scene wiring, resource paths, runtime behavior, visuals, or exports.
8. **Simulating input in GdUnit tests (4.7):** `Input.action_press()` does not flip the action's physics state, so `Input.is_action_just_pressed()` stays false inside `_physics_process`. Use `Input.parse_input_event(InputEventKey)` + an immediate `Input.flush_buffered_events()` (GdUnit's test loop does not flush buffered events between ticks). Also `SceneTree.physics_frame` is emitted BEFORE node `_physics_process`, so an assertion placed right after `await get_tree().physics_frame` runs before the controller processed that tick — wait an extra tick when press/release straddle the assertion.
7. **Automation side effects:** import and resource loading can execute enabled plugins, importers, `@tool` code, or native extensions. Inspect unfamiliar project code before invoking automated import or validation.

## Verification checklist

- [ ] The exact `project.godot`, repository root, and worktree were identified.
- [ ] The executable reports Godot 4.7.2 stable.
- [ ] Unfamiliar APIs and CLI flags were checked in the 4.7 documentation or local `--help`.
- [ ] Modified scripts parse and modified scenes/resources load.
- [ ] Existing project tests execute at least one test and pass with failures returning a non-zero exit code.
- [ ] Logs contain no new parser, script, UID, resource, shader, addon, or import errors.
- [ ] Renderer-, editor-, input-, audio-, network-, platform-, or export-sensitive behavior received the required non-headless check.
- [ ] The final report names all commands, results, fallbacks, and untested behavior.
