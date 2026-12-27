---
name: ecspowerup
description: >-
  Architecture and code-quality rules for Godot 4 GDScript. Use whenever writing, changing or reviewing game code — new features, systems, components, refactors, bug fixes. Enforces the project's entity model (node composition, ECS-lite or GECS), proven game patterns (components, signal up / call down, event bus, Resource data, state machines, service autoloads, input actions, testable logic, versioned saves), search-before-writing reuse, static typing, no Godot 3 APIs, and verification before "done". Modes: (default) apply to the current task, audit, review, patterns, configure.
when_to_use: >-
  Implementing or fixing gameplay/system code; "add a mechanic/system/component"; refactoring; "is this good architecture?"; before reporting code work as done; a hook message starting with "GDScript check".
argument-hint: "[audit | review [files] | patterns | configure]"
allowed-tools: Read Glob Grep Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/code-audit.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/../gdddocs/scripts/codemap.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/../gdddocs/scripts/gdd-check.mjs *)
---

# ECSPOWERUP — clean, reusable Godot code

## Project architecture (live)

!`node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs ecspowerup || echo GATE_UNAVAILABLE`

- `NO_CONFIG` → stop and run the devinit skill first.
- `CONFIG_ERROR` → repair and validate the policy before continuing; do not substitute defaults.
- `GATE_UNAVAILABLE` → read `.gamedev/config.json` directly.

## Modes (`$ARGUMENTS`)

| Argument | What to do |
|---|---|
| none | Apply the workflow below to the current coding task |
| `audit` | Run `node ${CLAUDE_SKILL_DIR}/../../scripts/code-audit.mjs` (add file paths to limit it). Summarize errors first, then duplicates, then the rest. Propose fixes and change nothing without approval |
| `review [files]` | Delegate to the `godot-code-reviewer` subagent (the plugin's agent; its listed type may carry a `godot-gamedev:` prefix). Give it: the changed files or "the current git diff", the task and GDD section, the checklist path `${CLAUDE_SKILL_DIR}/references/review-checklist.md`, and the audit script path `${CLAUDE_SKILL_DIR}/../../scripts/code-audit.mjs`. Relay its findings; fix only what the user approves |
| `patterns` | Show the adopted patterns from the config, with one line each on when to use them |
| `configure` | Re-ask block F of `../devinit/references/questionnaire.md`; the user confirms the config change; then run `/godot-gamedev:devinit update` |

## Workflow (every coding task)

1. **Search first — reuse before you write.**
   - Read `docs/codemap/CODEMAP.md` if it exists: classes, components, autoloads, event-bus signals.
   - Grep for the concept (`health`, `damage`, `interact`…) and for existing `class_name`s, components, `Resource` types and utilities. Check `addons/` and `docs/agent/lessons.md`.
   - Write one line in your plan: `Reuse: … / Extend: … / New: … because …`. A second implementation of something that already exists is a defect.
2. **Plan the smallest change.** Name the scenes, nodes, scripts and resources you will touch, the GDD section it implements (`# GDD: <doc-id>#<section>`), and how you will verify it. More than `process.max_files_per_task` files → stop and agree on a plan with the user.
3. **Implement within the architecture.**
   - Entity model per the config → [references/entity-models.md](references/entity-models.md).
   - Use only the adopted patterns → [references/patterns.md](references/patterns.md). A new pattern, a new autoload, or a new addon needs the user's approval.
   - Style and typing → [references/code-style.md](references/code-style.md).
   - Godot 4 only → [references/godot3-traps.md](references/godot3-traps.md). If you are not sure an API exists in this Godot version, check the docs or `godot --doctool` output **before** writing it.
   - Scenes and content follow the stopgen skill (layout lives in `.tscn`, not in code).
4. **Verify — with evidence.**
   - `godot --headless --path <dir> --import` once after adding `class_name`s or autoloads, then `--check-only --script` on each changed script.
   - Run the tests for changed logic (`ecspowerup.tests.framework`). Use the runner command from the installed addon's own docs, not from memory.
   - Run the affected scene for player-visible changes (MCP screenshot or log).
   - Not possible? Write `NOT VERIFIED: <what, why>`. Never report results you did not observe.
   - Structure changed (scenes, `class_name`s, autoloads, bus signals added or removed)? Refresh the docs: `node ${CLAUDE_SKILL_DIR}/../gdddocs/scripts/codemap.mjs` and `node ${CLAUDE_SKILL_DIR}/../gdddocs/scripts/gdd-check.mjs --write-index`. Then update the GDD doc's status and History (see the gdddocs skill).
5. **Review.** At `standard` rigor and above, run the checklist in [references/review-checklist.md](references/review-checklist.md) on your diff, or use `review` mode for larger changes.
6. **Learn.** If the same mistake happened twice, add one line to `docs/agent/lessons.md`.

The PostToolUse hook checks every `.gd` you write: Godot 3 APIs and missing types are errors, fragile node paths and hard-coded keys are warnings. Fix them; do not silence them.

## Non-negotiables

- Static typing everywhere: variables, parameters, return types (`-> void`), typed arrays `Array[Enemy]`.
- No magic numbers in logic: `@export`, `const`, or `Resource` data. Balance numbers live only in data.
- Node references: `@export var x: Type` (preferred), `%UniqueName`, or `$Child` for direct children only. Never `../..`, `get_parent().get_parent()` or `/root/...`.
- Communication: call down, signal up. Siblings talk through their parent. The event bus is only for cross-system events.
- Input only through Input Map actions (`&"jump"`). No key codes in gameplay.
- Logic that can be tested without nodes lives in `RefCounted` classes with tests.
- No `print()` left in game code; use `push_warning()`/`push_error()` for real problems.
- Limits from the config: file length, function length, nesting depth. Over the limit → split responsibilities.

## Red flags

| Thought | Reality |
|---|---|
| "Quicker to write a new helper than to look" | Search first; duplicates rot separately |
| "I'll add an autoload for this" | Autoloads are a fixed list. Ask first |
| "`get_node("../../UI")` works" | It breaks the moment someone moves a node |
| "Types later" | Untyped code hides bugs until runtime. Type it now |
| "I remember this API" | Godot 3 memories are the #1 source of broken code. Check the version's docs |
| "It compiles, so it works" | GDScript fails at runtime. Run it or say `NOT VERIFIED` |
| "While I'm here I'll refactor this too" | Out of scope. Note it in the report |
