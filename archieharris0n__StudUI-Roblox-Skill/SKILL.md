---
name: archieharris0n__StudUI-Roblox-Skill
description: Install and use StudUI, a reusable Roblox UI library of chunky "simulator" UI (studded slabs, sticker text, reward windows with studded title bars, reward cards, progress bars, toggles, HUD tiles, Yes/No dialogs, tooltips, count-up numbers, sparkle/fly-to-stat effects, hover/click sounds). Use whenever building or restyling Roblox game UI in this style, adding Daily / Playtime / Group Rewards, Rebirth or shop windows, HUD buttons, stat stacks or juicy UI effects to a Roblox place, or when the user asks to reuse "the UI library" / "StudUI" in a game.
---

# StudUI

A drop-in ModuleScript library (12 core modules plus RefKit, StudSlabUI and UIFocus) for chunky Roblox "simulator" UI, matched
pixel-for-pixel to reference screenshots of that style.

| Path | What it is |
|---|---|
| `src/StudUI/` | The library. `init.luau` is the `StudUI` ModuleScript; every other file is a child ModuleScript of it. |
| `src/StudUI/Icons.luau` | Built-in pack of 390 uploaded outlined icons (cash, gems, gifts, pets, stars, arrows...). `UI.icon("Green Cash")` returns an id; `UI.ICON` defaults to these. **Use these instead of asking the user to upload icons.** |
| `references/icons.md` | Every icon name in the pack, plus a picture of all of them. |
| `src/Sounds.tsv` | `Name  SoundId  Volume` for the `StudUI.Sounds` folder. |
| `references/api.md` | Full API: every function and its options. **Read before writing UI code.** |
| `references/design-rules.md` | The style rules. **Read before building or restyling anything.** |
| `references/gotchas.md` | Roblox engine traps (gradients, ZIndex, rotation, UIScale, weak tables). |
| `references/previewing.md` | Render a client UI in Edit mode and compare it with a reference screenshot. |
| `src/StudUI/RefKit.luau` | 1:1 reference-measured window, text, slab, pill and divider helpers (used by Shop / Index). `require(StudUI.RefKit)`. |
| `src/StudUI/StudSlabUI.luau` | Flat-slab variant with Montserrat text and a build-time scale (used by Height Boosters). |
| `src/StudUI/UIFocus.luau` | Client helper that hides all guis except one mode's (carry, cutscene) and restores them. |
| `examples/game/` | The shipped game's real UI scripts (HUD, stats, rewards, rebirth, shop, index, wheel, boosters, banners...). **Copy patterns and layout numbers from these.** They need that game's config, remotes and icons. |

## Install into a Roblox place (Studio MCP)

1. `list_roblox_studios` → pick the place; make sure Studio is in **Edit** (Play mode blocks edits —
   ask the user to stop the playtest).
2. Create the entry module first, then each child, with `multi_edit` (`className = "ModuleScript"`,
   one edit with `old_string = ""` and the file's full content):
   - `game.ReplicatedStorage.StudUI` ← `src/StudUI/init.luau`
   - `game.ReplicatedStorage.StudUI.<Name>` ← `src/StudUI/<Name>.luau` for
     Icons, Util, Theme, Core, Sound, Motion, Slab, Window, Card, Badge, Effects, Components,
     and (when needed) RefKit, StudSlabUI, UIFocus
   Read each file and paste it exactly — don't retype from memory.
3. Sounds: create `StudUI.Sounds` (Folder) with one `Sound` per line of `src/Sounds.tsv` via `execute_luau`.
4. Icons: none to upload. `UI.ICON` already holds icons from the built-in pack (`UI.ICON.cash`, `.speed`,
   `.gift`, ...), and `UI.icon("Golden Star")` returns any other icon from `references/icons.md`. To change a role
   for one game, make a small wrapper (see `examples/game/HudKit.luau`) that requires StudUI, sets for example
   `UI.ICON.cash = UI.icon("Golden Cash")` (or the user's own `rbxassetid://` id) and returns UI.
5. Preview in Edit (`references/previewing.md`), then `save_place`.

Rojo projects: `default.project.json` already maps `src/StudUI` and its Sounds folder into ReplicatedStorage.

## Quick use

All sizes are reference pixels for a **1013 px tall screen**; `UI.root(screen)` scales them.

```lua
local UI = require(ReplicatedStorage.StudUI)
local root = UI.root(screen)
local win = UI.window(screen, root, { W = 632, H = 488, Title = "Group Rewards", Bar = UI.BAR.rainbow })
local w = win.Window -- content in window pixels; header ends at y 104
UI.button(w, { X = 45, Y = 389, W = 218, H = 77, Text = "Claim", OnClick = claim })
openEvent.Event:Connect(function() if screen.Enabled then win.Close() else win.Open() end end)
```

## Rules that matter most (full list in `references/design-rules.md`)

- Never use emojis anywhere in the UI or code; use icons from the pack (`UI.icon(name)`) or plain text.
- Buttons and cards always get gradients — never flat colours.
- Only one main window open at a time: build every main window with `UI.window`; only on-top pop-ups use `Main = false`.
- Studs are always whole and aligned: draw them with `UI.fitStuds`, never a fixed pixel `TileSize`.
- All `UI.shine` sweeps share one clock. No confetti. Quiet sounds. Nothing overlaps text.
- When given reference screenshots, measure them and match 1:1 before saying it's done.
- Stats, money, height and speed go in the bottom-left stat stack laid out as in `examples/game/EggClient.client.luau`; copy the real screens' layout numbers rather than inventing new ones.
- Let the user do the playtesting.
