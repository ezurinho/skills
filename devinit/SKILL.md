---
name: devinit
description: >-
  Initializes a Godot 4 game project for AI-assisted development. Auto-detects the project, runs a short interview, and writes AGENTS.md (always-on agent rules), CLAUDE.md (imports AGENTS.md) and .gamedev/config.json (settings for every godot-gamedev skill). MUST run first whenever a Godot project has no .gamedev/config.json, before any other game-development work; the other godot-gamedev skills stop and call it when the config is missing. Also shows, updates or reconfigures project rules.
when_to_use: >-
  User says "init", "set up the project for agents", "налаштуй проєкт", "devinit"; a SessionStart notice says the project is not initialized; another skill printed NO_CONFIG; the user wants to change a setting of any godot-gamedev skill.
argument-hint: "[update | section <skill> | show]"
allowed-tools: Read Glob Grep Bash(node ${CLAUDE_SKILL_DIR}/scripts/detect-project.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/validate-config.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/install-template.mjs *)
---

# DEVINIT — project initialization

## Live state

Config gate:
!`node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs devinit || echo GATE_UNAVAILABLE`

Detected project facts:
!`node ${CLAUDE_SKILL_DIR}/scripts/detect-project.mjs . || echo DETECT_UNAVAILABLE`

If either line says `*_UNAVAILABLE`, inspect the command's error first. Check `node --version`; a non-zero command can also mean a script or permission error. Repair that cause instead of assuming Node is missing.
- `CONFIG_ERROR` means an unreadable or invalid policy (including local overrides). Repair and validate it before continuing; do not silently replace user settings with defaults.
- Copy a template into the project with `node ${CLAUDE_SKILL_DIR}/../../scripts/install-template.mjs <skill>/templates/<file> <destination>` (it never overwrites). Templates with `{{placeholders}}` are read, filled and written instead.

## Modes (`$ARGUMENTS`)

| Argument | What to do |
|---|---|
| none, config missing | Full initialization: steps 1–9 |
| none, config exists | Show a short summary, then ask: update / reconfigure one skill / full re-init / nothing |
| `update` | Re-detect. Ask only about facts that changed and keys missing from the config. Re-render the managed blocks (steps 4–6) |
| `section <skill>` | Ask only that skill's block of the questionnaire, then steps 3–6 |
| `show` | Print the current config as a readable table in the chat language. Write nothing |

## Principles

- **Don't ask what you can detect.** Show detected facts; ask only to confirm or to resolve ambiguity.
- **Ask in the user's language** (the language of their messages until `language.chat` is set).
- **Ask efficiently.** Use AskUserQuestion when available: at most 4 questions per call, 2–4 options each, recommended option first and labelled "(Recommended)", short labels. Every block offers "Use recommended defaults for this block". Without that tool, ask numbered questions in chat with the default in brackets.
- **Rigor sets depth.** Ask rigor (D1) right after block A. `lean` → only questions marked L; `standard` → L and S; `strict` → everything, including per-category STOPGEN details.
- **Never invent answers.** Unanswered → default from `templates/config.default.json`; list the keys left at default in the final summary.
- **Write only init files** (`AGENTS.md`, `CLAUDE.md`, `.gamedev/`, `docs/`, `.gitignore`, `project.godot`, `.mcp.json`). The plugin hook blocks other writes until the config exists.
- **The config is the policy.** Writing `.gamedev/config.json` triggers a confirmation prompt for the user. Say so before writing it.

## Steps

1. **Project.** Read the detection output. If `project_godot` is null, ask the user to choose:
   - (a) Create the project in Godot's Project Manager and run devinit again. Recommended: the editor writes correct files.
   - (b) Create a minimal `project.godot` now (template below), then open it once in the editor.
2. **Interview** with [references/questionnaire.md](references/questionnaire.md), block by block at the chosen rigor. Reuse existing answers when updating.
3. **Config.** Start from [templates/config.default.json](templates/config.default.json). Apply detected facts (`godot_version`, `renderer`, `dimension`, `project_dir`, `godot_bin`, test framework) and answers. Set `localization.source_locale` to the confirmed source language, or the first `language.game_ui` locale when no other source was chosen. New optional sections `release`, `localization` and `gametest` are backward compatible with schema 1; on update, add only missing defaults. If `project_dir` is not `.`, prefix `paths.scene_builders` with it. Write `.gamedev/config.json` (2-space JSON), then run:
   `node ${CLAUDE_SKILL_DIR}/../../scripts/validate-config.mjs .gamedev/config.json`
   Fix every error before continuing. Key meanings: [references/config-reference.md](references/config-reference.md).
4. **AGENTS.md.** Render [templates/AGENTS.md.tmpl](templates/AGENTS.md.tmpl) into the managed block:
   - Fill every `{{placeholder}}` from the config and remove all `<!-- tmpl: ... -->` hints. Check that no `{{` remains.
   - Write it in `language.agent_docs` (default English).
   - List only the skills present in `skills_installed` from detection.
   - Keep the block under 150 lines. It is in context on every turn.
   - Merge rules: no file → create it. File without a managed block → insert the block at the top and keep the user's content below, untouched. File with a block → replace only the block.
5. **CLAUDE.md.** Same merge rules with [templates/CLAUDE.md.tmpl](templates/CLAUDE.md.tmpl). The block must contain a line that is exactly `@AGENTS.md`.
6. **Housekeeping.** Create only what is missing; never overwrite:
   - `.gitignore`: add `.godot/`, `.gamedev/local.json`, `qa/nerd/.session.json` and `qa/nerd/logs/` if absent.
   - If `project_dir` is `.` (docs live inside the Godot project), create empty `docs/.gdignore` and `qa/.gdignore` files so Godot does not import them. A `.csv` there would otherwise be imported as a translation.
   - Docs skeleton from `templates/docs/` (paths from `config.paths`; fill `{{project.name}}`):
     `gdd-00-index.md` → `docs/gdd/00-index.md` · `player-README.md` → `docs/player/README.md` · `assets-register.csv` → `docs/assets/register.csv` · `assets-requests.md` → `docs/assets/requests.md` · `agent-lessons.md` → `docs/agent/lessons.md`. The gdddocs skill extends this later.
   - Scene check script: copy `${CLAUDE_SKILL_DIR}/../stopgen/templates/verify_scenes.gd` to `<project_dir>/tools/verify_scenes.gd`.
   - Strict GDScript warnings in `project.godot`: offer it, and apply only with consent and only while the Godot editor is closed (the editor rewrites `project.godot` when it saves). Keys: [config-reference.md → GDScript warnings](references/config-reference.md#gdscript-warnings).
7. **Docs.** If `gdddocs` is in `skills_installed`, offer `/godot-gamedev:gdddocs init` to create the vision and core-loop docs together with the user. If `antislop-game` is installed, offer `/godot-gamedev:antislop-game plan 0.1` for the first roadmap.
8. **MCP.** If `stopgen.mcp` is `gopeak` and GoPeak is not among `mcp_servers` or `gopeak_addons`, recommend installing it and offer `/godot-gamedev:stopgen setup-mcp`. Install nothing without consent.
9. **Summary** in the chat language:
   - files created or changed;
   - the STOPGEN policy as a table;
   - keys left at default;
   - next steps (for example: write the vision doc, install GoPeak).

## Minimal project.godot (option 1b only)

```ini
; Engine configuration file.
config_version=5

[application]

config/name="<name>"
config/features=PackedStringArray("<godot_version>", "<Forward Plus | Mobile | GL Compatibility>")
```

## After initialization

- Changing a setting later: `/godot-gamedev:devinit section <skill>`, or edit `.gamedev/config.json` (user-confirmed) and run `/godot-gamedev:devinit update` so AGENTS.md matches.
- Personal overrides that should not be committed go in `.gamedev/local.json` (same shape, merged over the config).
