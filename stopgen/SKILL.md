---
name: stopgen
description: >-
  Content-generation policy for Godot projects ("no slop"). Use BEFORE creating or changing any asset (sprites, textures, UI art, 3D models, animation, shaders/VFX, fonts, SFX, music, voice), any player-facing text (UI copy, dialogue, lore, names, store text), any design content (new mechanics, enemies, items, levels, balance numbers), and BEFORE building any level, location, menu or scene. Decides whether the agent may create it, must use a placeholder, must ask, or must not create it, and makes scenes get authored as .tscn files the way a person builds them instead of being assembled in code. Modes: check (default), configure, audit, setup-mcp.
when_to_use: >-
  Adding art, sound, text or content to the game; "make a level/location/menu/HUD"; "generate a texture/icon/sound"; a hook message starting with "STOPGEN"; setting up a Godot MCP (GoPeak).
argument-hint: "[check <what> | configure | audit | setup-mcp]"
allowed-tools: Read Glob Grep Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/stopgen-audit.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/install-template.mjs *)
---

# STOPGEN — what the agent may create

## Project policy (live)

!`node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs stopgen || echo GATE_UNAVAILABLE`

- `NO_CONFIG` → stop. Run the devinit skill (`/godot-gamedev:devinit`), then resume this task.
- Copy a template into the project with `node ${CLAUDE_SKILL_DIR}/../../scripts/install-template.mjs <skill>/templates/<file> <destination>` (it never overwrites). Templates with `{{placeholders}}` are read, filled and written instead.
- `CONFIG_ERROR` → repair and validate the policy before generating content; never treat a broken config as permission.
- `GATE_UNAVAILABLE` → inspect the error and check `node --version`. If Node is unavailable, read the config and local overrides directly; do not infer a permissive policy.

## Modes (`$ARGUMENTS`)

| Argument | What to do |
|---|---|
| none or `check <what>` | The check procedure below, for the thing you are about to create |
| `configure` | Re-ask block E of the devinit questionnaire (`../devinit/references/questionnaire.md`), update `stopgen` in the config (the user confirms the write), then refresh AGENTS.md with `/godot-gamedev:devinit update` |
| `audit` | Run `node ${CLAUDE_SKILL_DIR}/../../scripts/stopgen-audit.mjs`, then summarize it for the user in the chat language: worst problems first, and a proposed fix for each. Change nothing without approval |
| `setup-mcp` | Follow [references/mcp-gopeak.md](references/mcp-gopeak.md) |

## Check procedure (do this every time, before creating content)

1. **Classify** what you are about to create. One item can touch several categories: an enemy is new content plus sprite plus SFX plus a name.
   - Assets: `sprites_textures` `ui_art` `models_3d` `animation` `vfx_shaders` `fonts` `sfx` `music` `voice`
   - Text: `ui_copy` `dialogue_lore` `names` `store_copy`
   - Design: `new_mechanics` `new_content` `balance_numbers` `approved_gdd_changes`
   - Scene work (levels, locations, menus, prefabs) → also apply "Scenes" below.
2. **Look up the level** of each category in the policy above.
3. **Act on the strictest level** involved:

| Level | Assets | Text | Design |
|---|---|---|---|
| `forbidden` | No files. Engine primitives only ([references/placeholders.md](references/placeholders.md)). Add a request to the requests file | `tr()` key or `TODO_TEXT: <purpose>` marker, plus a request | Do not add it or propose it unprompted. Mention the gap to the user once |
| `placeholder` | Only crude, obvious placeholders: `<name>_placeholder.<ext>` or a `placeholders/` folder, the same footprint as the final asset, registered with `status=placeholder`, plus a request | Terse functional wording marked `TODO_TEXT` | Implement a provisional version flagged `PROVISIONAL`. Balance: `# TUNE` values in data tables, never in code |
| `ask` | Describe exactly what you would create (purpose, size, style, file) and wait for a clear "yes" for this item | Propose the exact wording and wait | Write a short proposal (what, why, which pillar it serves, cost) and wait |
| `allowed` | Create it. Register it with `source=ai-generated` | Write it and mark it as a draft for review | Decide, and log the decision in the GDD changelog |

4. **Autonomy** (`stopgen.autonomy`) applies to everything the GDD does not specify:
   - `none`: implement exactly what was asked;
   - `suggest`: list suggestions in the report and implement none;
   - `small-decisions`: decide reversible details that the player cannot see, and list them in the report.
5. **Report** in your final message what you created, what you replaced with placeholders, and which requests you logged.

The plugin hooks enforce the asset part: they block writing guarded files and generator tools when the level forbids it, and they ask the user when the level is `ask`. Hooks cannot see text or design decisions, so those rest on you. A hook block is final; do not route around it (other file names, other tools, base64, renaming afterwards).

## Requests file

Append one row per missing item to the requests file (`paths.asset_requests`):
`| REQ-### | what | category | where it is used (scene/node) | size, format, specs | placeholder used | open |`
Specs come from the GDD and art direction. If they are unknown, write "specs needed" and do not guess. Keep the column headers and the status values (`open`, `done`) in English; scripts read them.

## Scenes: author them like a person ✅ core rule

Models tend to assemble locations, menus and levels in code (`Sprite2D.new()` in loops inside `_ready()`, hard-coded coordinates). People build `.tscn` scenes in the editor: a node hierarchy, instanced sub-scenes, painted `TileMapLayer`s, values set in the inspector. Scripts hold behaviour, not layout.

Decision tree:
1. **Is it the same on every run** (a level, room, menu, HUD, prefab)? → an authored `.tscn`.
2. **Is it spawned at runtime** (projectiles, enemies from a spawner, inventory slots)? → an authored `PackedScene` plus `instantiate()`. Spawn positions come from `Marker2D`/`Marker3D` nodes placed in the scene; parameters come from `@export` or `Resource` data.
3. **Is it a declared procedural system** (listed in `stopgen.procedural_systems`, `scene_authoring = procedural-declared`)? → the generator assembles **authored** chunks (`rooms/*.tscn`) using data-driven rules and a seed. It still does not draw the world from primitives.
4. **Anything else built from raw nodes in code** → not allowed. The PostToolUse hook warns on it; fix the code or justify it to the user.

How to build a scene, in this order of preference (see [references/scene-authoring.md](references/scene-authoring.md)):
1. **Godot MCP** (`stopgen.mcp`): create the scene, add nodes, set properties, instance sub-scenes, save, take a screenshot.
2. **Build-time builder**: a one-off `extends SceneTree` script in `paths.scene_builders`, started from [templates/scene_builder_template.gd](templates/scene_builder_template.gd). It saves a normal `.tscn` that people then edit. It never overwrites a scene that a person has edited.
3. **Direct `.tscn` text edits**: only small changes, following the format rules in the reference. Never invent `uid://` values; never delete `.uid` files.

Verify every new or changed scene: `godot --headless --path <project_dir> --script res://tools/verify_scenes.gd -- res://<scene>.tscn`. If `tools/verify_scenes.gd` is missing, copy it from [templates/verify_scenes.gd](templates/verify_scenes.gd). For player-visible scenes, also run the game and take a screenshot (MCP), or state `NOT VERIFIED`.

## Red flags: stop if you catch yourself thinking

| Thought | Reality |
|---|---|
| "It's just a quick icon/texture/SVG" | It is an asset. Check the level |
| "I'll generate a nicer temporary sprite" | A nice placeholder is a disguised final asset. Keep placeholders crude |
| "Building the level in `_ready()` is faster" | A person cannot open or edit it in the editor. Author a `.tscn` |
| "A little flavour text makes it feel alive" | That is `dialogue_lore` or `ui_copy`. Check the level |
| "The GDD doesn't say, so I'll pick something fun" | That is a design decision. Follow `autonomy` |
| "I'll tweak these numbers until it feels right" | `balance_numbers`: data tables only, with a hypothesis |
| "The hook blocked it, I'll write it another way" | The block is the policy. Log a request or ask the user |
