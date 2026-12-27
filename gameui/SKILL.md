---
name: gameui
description: >-
  Game UI rules for Godot 4: menus, HUD, settings, pause, dialogs, inventories, prompts. Use for any UI work in a Godot game. Game UI is not web UI: it must work with gamepad and keyboard focus (not hover), fixed design resolution with stretch modes and safe areas (not responsive breakpoints), one project Theme with type variations, CanvasLayer structure, readable HUD, pause handling, localization and accessibility. Prevents web-style "AI slop" UI. Modes: (default) apply to the current UI task, setup, screen, audit.
when_to_use: >-
  "make a menu/HUD/settings/pause/inventory/dialog", theming or styling UI, controller support in menus, UI scaling or resolution issues, text overflow, UI accessibility, a review of existing UI.
argument-hint: "[setup | screen <name> | audit]"
allowed-tools: Read Glob Grep Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/scripts/ui-audit.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/install-template.mjs *)
---

# GAMEUI — interfaces that belong in a game

## Project UI settings (live)

!`node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs gameui || echo GATE_UNAVAILABLE`

- `NO_CONFIG` → stop and run the devinit skill first.
- `CONFIG_ERROR` → repair and validate the policy before continuing; do not substitute defaults.
- Copy a template into the project with `node ${CLAUDE_SKILL_DIR}/../../scripts/install-template.mjs <skill>/templates/<file> <destination>` (it never overwrites). Templates with `{{placeholders}}` are read, filled and written instead.
- Input devices, localization and the content policy come from the config. UI art, fonts, icons, sounds and all player-facing text follow the stopgen skill.

## Modes (`$ARGUMENTS`)

| Argument | What to do |
|---|---|
| none | Apply the rules below to the current UI task |
| `setup` | Project-level UI foundation: stretch settings per `gameui`, project theme from [templates/theme_builder_template.gd](templates/theme_builder_template.gd), CanvasLayer layout, `UIScreen`/`ScreenStack` from `templates/`, `ui-flow.md` in the GDD. Each step needs the user's OK; adding autoloads needs approval |
| `screen <name>` | The new-screen procedure below |
| `audit` | Run `node ${CLAUDE_SKILL_DIR}/scripts/ui-audit.mjs`; report warnings first, with a fix for each |

## Game UI is not web UI

| Web habit (slop) | In a game |
|---|---|
| Mouse and hover first | Focus navigation first: every control reachable with a gamepad and keyboard; visible focus state; `ui_cancel` goes back |
| Responsive breakpoints, flex cards | A base resolution + stretch mode; anchors and containers adapt to aspect ratios; safe areas; a UI scale option |
| SaaS look: rounded cards, gradients, drop shadows, emoji icons, toasts for everything | The game's art direction; a visual language shared with the world |
| Everything visible at once, dashboard layouts | HUD shows what matters now, at the edges, never over the action; menus show few options per screen |
| Scrolling pages, modals stacked on modals | Screens and tabs (shoulder buttons), one level of modal, a back stack |
| Static widgets | Feedback on every interaction: highlight, sound, short tween |
| No concept of pause or game state | Pause freezes the game, not the pause menu; UI reacts to game events |
| Lorem ipsum and invented labels | Translation keys or approved text only (stopgen `ui_copy`) |

Classify each element in `ui-flow.md` (Fagerholt & Lorentzon): **diegetic** (exists in the world: a wrist display), **non-diegetic** (classic HUD overlay), **spatial** (in the 3D/2D space but not part of the world: an enemy health bar, a waypoint marker), **meta** (screen-space effects tied to the fiction: blood at the edges). The type decides where the node lives.

## Hard rules

1. **Structure.** Every menu and the HUD sit under a `CanvasLayer` with the configured layer numbers. A screen is an authored `.tscn` with a full-rect `Control` root; reusable widgets are scenes in `ui/components/`. No UI assembled in code (stopgen).
2. **Layout through containers.** `MarginContainer` → `VBox`/`HBox`/`Grid` → widgets, sized with size flags and minimum sizes. Anchors only at the top level. No absolute positions.
3. **One theme.** The project theme plus **theme type variations** (`PrimaryButton`, `HeaderLabel`…). Per-node `theme_override_*` only for true one-offs. Every interactive state has a style, including a strong **focus** style.
4. **Focus.** Initial focus on open (`UIScreen.initial_focus`), `focus_mode = All` on interactive controls, explicit neighbours where needed, focus restored when returning, `ScrollContainer.follow_focus`. Never hover-only information.
5. **Input.** Menu input via `ui_*` actions. Prompts show the real binding for the current device. Rebinding goes through `InputMap`.
6. **Pause.** The pause UI has `process_mode = When Paused`; the game is paused through one entry point.
7. **Data flow.** UI listens to signals and calls services; it never owns or mutates game state directly; no per-frame polling to refresh labels.
8. **Text.** Translation keys when localization is on; room for +30–40% length; wrapping/overrun set deliberately.
9. **Accessibility.** Meet `gameui.accessibility` ([references/accessibility.md](references/accessibility.md)); at minimum: full gamepad/keyboard navigation, remapping, readable sizes and contrast, no colour-only information.
10. **Pixel art** (`gameui.pixel_art`): integer scaling, Nearest filtering, pixel fonts at integer sizes, StyleBoxTexture margins on the pixel grid.

Implementation details: [references/godot-ui.md](references/godot-ui.md). Screen-by-screen requirements: [references/screens.md](references/screens.md).

## New screen procedure

1. **Design source.** Find the screen in `ui-flow.md` (gdddocs `read ui-flow`): purpose, entry, back target, pause behaviour. Missing → ask; do not invent screens or options.
2. **Reuse.** Check `ui/components/` and the theme's variations before creating anything new.
3. **Build** the `.tscn` per stopgen (MCP → builder → small text edits): full-rect root with a `UIScreen` script, containers, components, theme variations, `initial_focus` assigned, back behaviour set. If `UIScreen` (or, for screens that open sub-screens, `ScreenStack`) does not exist yet, copy it from `templates/` into `ui/`: these are plain scripts and need no approval. Theme creation, project settings and autoloads go through `setup`.
4. **Wire** it: open through `ScreenStack.push()`; signals to services; text as keys or approved strings.
5. **Verify**, and report each item with evidence or `NOT VERIFIED`:
   - `verify_scenes.gd` loads the scene;
   - screenshots at every `gameui.test_resolutions` (MCP), checking clipping, overlap and safe area;
   - a full pass with gamepad or keyboard only: reach every control, go back from every screen;
   - pseudolocalization on: no overflow, no missing glyphs;
   - `ui-audit.mjs` has no new warnings.

## Red flags

| Thought | Reality |
|---|---|
| "I'll add a nice card layout with rounded corners" | That is a web look. Follow the art direction or the neutral placeholder theme |
| "Hover shows the details" | A gamepad has no hover. Show it on focus |
| "I'll set the font size on this label" | Add or use a theme type variation |
| "Position it at (812, 440)" | Containers and anchors; positions break at 21:9 |
| "Building the menu in code is quicker" | It must be an editable `.tscn` (stopgen) |
| "I'll write the button labels" | Player-facing text follows stopgen `ui_copy` |
| "Looks fine at 1080p" | Check every test resolution and a gamepad-only pass |
