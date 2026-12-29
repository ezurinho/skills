---
name: arifinson_ui-icon
description: Insert, place, and style pre-approved UI icons in Roblox Studio from a fixed library of asset IDs (UI controls like close/checkmark/settings, currencies like coin/gem/cash, inventory and reward items, player and pet icons, VIP crown). Use whenever the user wants an icon, button image, HUD element, currency display, close (X) button, or any Roblox GUI that needs an image (shop, inventory, daily rewards, spin wheel, quests, settings, leaderboard), even if they never say "icon". Always use these IDs instead of inventing or recalling asset IDs.
---

# ui-icon — Roblox Studio UI Icon Skill

This skill gives Claude a curated library of icon asset IDs for Roblox Studio GUIs and the know-how to use them correctly in `ImageLabel` and `ImageButton` objects. The full list is in `references/icons.md`.

## Golden rules

1. **Only use IDs from the library.** Never invent, guess, or "remember" an asset ID. If the icon the user wants is not in the library, say so and offer the closest match or a placeholder (see "Missing icons").
2. **Always use the full format `rbxassetid://<id>`** (two slashes). The `rbxassetid:/<id>` form (one slash) is invalid.
3. **Keep everything inside the game in English**: code comments, variable names, and any text shown in the UI. Explain things to the user in the language they wrote in.
4. **Prefer the `IconLibrary` module** over pasting raw IDs through the code, so icons stay easy to change in one place.
5. **Use Luau** (`--!strict` where practical), never legacy Lua 5.1 patterns, and never the deprecated `wait()`; use `task.wait()`.

## Workflow

1. **Identify the needed icons.** Map the user's request to library keys. Open `references/icons.md` for the full catalog (or `references/icons.json` for machine-readable data).
2. **Check for the module.** If the project does not already have an `IconLibrary` ModuleScript, give the user `assets/IconLibrary.lua` and tell them to create a ModuleScript named `IconLibrary` in `ReplicatedStorage` and paste it in.
3. **Write the code or build instructions.** Use the patterns in "Usage patterns" below. For larger UIs, see `examples/`.
4. **Style correctly.** Apply the sizing, tinting, and layout rules in "Styling guide".
5. **Tell the user what to verify.** Mention any icon that was substituted. If an icon shows up blank in their game, point them to `examples/VerifyIcons.client.lua`, which reports exactly which asset IDs fail to load (see "Troubleshooting").

## Icon keys (quick index)

<!-- ICON-INDEX:START -->

| Category | Keys |
|---|---|
| Basic | `Close`, `Checkmark`, `Info`, `Warning`, `Chat`, `Plus`, `Minus`, `QuestionMark` |
| Main | `Settings`, `Heart`, `Star`, `ShoppingCart`, `House`, `MagnifyingGlass`, `MusicOn`, `SoundOn`, `Save`, `TrashCan`, `Lightning`, `Wheel` |
| Currency | `Coin`, `Crystal`, `Diamond`, `Cash`, `Ticket` |
| Item | `Backpack`, `Trophy`, `Gift`, `Sword`, `Shield`, `Lock`, `Key`, `Chest`, `Potion`, `Egg`, `Clock`, `Calendar`, `Target` |
| Player | `Player`, `Friend`, `Arm`, `Skull` |
| Exclusive | `VIP` |
| Food | `Burger` |
| Animal | `Dog`, `Cat` |

<!-- ICON-INDEX:END -->

Full IDs live in `references/icons.md`. Lookups in `IconLibrary.Get()` are case-insensitive.

## Synonym mapping

Users rarely use the exact key. Map common phrases:

| User says | Use |
|---|---|
| X button, exit, dismiss, cancel | `Close` |
| confirm, accept, done, tick, OK | `Checkmark` |
| tooltip, details, about | `Info` |
| error, alert, caution | `Warning` |
| message, dialog, comments, social | `Chat` |
| add, increase, more, new | `Plus` |
| remove (quantity), decrease, less | `Minus` |
| help, FAQ, tutorial | `QuestionMark` |
| options, preferences, gear, config | `Settings` |
| health, HP, lives, like, favorite (social) | `Heart` |
| rating, favorite, featured, level | `Star` |
| store, shop, buy, purchase | `ShoppingCart` |
| home, lobby, main menu | `House` |
| find, search bar | `MagnifyingGlass` |
| music toggle, BGM | `MusicOn` |
| SFX toggle, volume, audio | `SoundOn` |
| save, store progress | `Save` |
| delete, discard, clear | `TrashCan` |
| energy, stamina, speed, boost, power | `Lightning` |
| spin, lucky wheel, roulette | `Wheel` |
| gold, money (soft currency) | `Coin` |
| gems (premium), premium currency | `Crystal` or `Diamond` |
| cash, dollars, bucks | `Cash` |
| admission, voucher, pass | `Ticket` |
| inventory, bag, items | `Backpack` |
| leaderboard, ranking, achievements | `Trophy` |
| reward, present, daily reward | `Gift` |
| weapon, attack, damage | `Sword` |
| defense, armor, protection | `Shield` |
| locked, unavailable, premium-only | `Lock` |
| unlock, access, keys | `Key` |
| loot, crate, treasure | `Chest` |
| heal, buff, consumable, mana | `Potion` |
| pet egg, hatch | `Egg` |
| timer, cooldown, countdown, time left | `Clock` |
| events, daily, schedule | `Calendar` |
| quest, mission, objective, aim | `Target` |
| profile, avatar, account | `Player` |
| friends, social, party | `Friend` |
| strength, muscle, stat: power | `Arm` |
| kills, danger, death, PvP | `Skull` |
| crown, premium, VIP, exclusive, gamepass | `VIP` |
| food, hunger, meal | `Burger` |
| pet (dog) | `Dog` |
| pet (cat) | `Cat` |

`Crystal` vs `Diamond`: both are premium currency icons. Pick one per game and use it consistently. If the user needs two premium tiers, use `Diamond` for the higher tier.

## Usage patterns

### 1. Apply an icon to an existing ImageLabel or ImageButton

```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local IconLibrary = require(ReplicatedStorage:WaitForChild("IconLibrary"))

local closeButton = script.Parent.CloseButton -- an ImageButton
IconLibrary.Apply(closeButton, "Close")
```

### 2. Create a new icon in code

```lua
local coinIcon = IconLibrary.Create("Coin", {
	Size = UDim2.fromOffset(28, 28),
	Position = UDim2.fromOffset(8, 6),
	Parent = script.Parent.CurrencyFrame,
})
```

### 3. Raw ID (only when the module is unavailable)

```lua
imageLabel.Image = "rbxassetid://109798318511632" -- Close
```

### 4. Preload to prevent pop-in

```lua
-- Preload only what this screen needs:
IconLibrary.Preload({ "Coin", "Diamond", "Heart", "Close" })
```

### 5. Icon + text row (currency display)

```lua
local row = Instance.new("Frame")
row.Size = UDim2.fromOffset(140, 36)
row.BackgroundTransparency = 1

local layout = Instance.new("UIListLayout")
layout.FillDirection = Enum.FillDirection.Horizontal
layout.SortOrder = Enum.SortOrder.LayoutOrder -- never rely on the default
layout.VerticalAlignment = Enum.VerticalAlignment.Center
layout.Padding = UDim.new(0, 6)
layout.Parent = row

IconLibrary.Create("Coin", { LayoutOrder = 1, Size = UDim2.fromOffset(28, 28), Parent = row })

local amount = Instance.new("TextLabel")
amount.LayoutOrder = 2
amount.BackgroundTransparency = 1
amount.Size = UDim2.new(1, -34, 1, 0)
amount.Font = Enum.Font.GothamBold
amount.TextSize = 20
amount.TextXAlignment = Enum.TextXAlignment.Left
amount.Text = "1,250"
amount.Parent = row
```

## Styling guide

- **Sizes.** HUD icons: 24–32 px. Buttons: 40–56 px. Shop/inventory slots: 48–72 px. Hero icons (rewards popup): 96–128 px. Keep touch targets at least **44 × 44 px** for mobile.
- **Aspect ratio.** Add a `UIAspectRatioConstraint` (`AspectRatio = 1`) so icons stay square when the parent scales.
- **ScaleType.** Use `Enum.ScaleType.Fit` for icons; never `Stretch` (it distorts). `IconLibrary.Create` already sets this; `IconLibrary.Apply` only sets `Image`, so set `ScaleType` yourself on existing objects.
- **Transparency.** Set `BackgroundTransparency = 1` and `BorderSizePixel = 0` on icon objects.
- **Tinting.** `ImageColor3` multiplies the image color. It works best on white or light icons. For full-color icons (coins, gems), leave `ImageColor3` at white `Color3.new(1, 1, 1)`.
- **State feedback.** For buttons, tween `Size` (e.g. 100% → 92% on press) or `ImageTransparency` on hover. Use `TweenService`, not loops.
- **Layout order.** On every `UIListLayout`/`UIGridLayout`, set `SortOrder = Enum.SortOrder.LayoutOrder` and give children a `LayoutOrder`. Left on the default, siblings can sort by name, which puts `WheelIcon` after `TextLabel`.
- **Layering.** Use `ZIndex` or sibling order deliberately. Keep icons above their backing frame.
- **Responsive UI.** Prefer `Scale` for layout and `UIAspectRatioConstraint`, `UISizeConstraint`, and `UIScale` to adapt to phones, tablets, and consoles.
- **Accessibility.** Pair critical icons (Warning, Lock) with text or color-independent cues. Do not rely on color alone.

## Common UI recipes

| UI | Icons to combine |
|---|---|
| Top HUD | `Heart`, `Coin`, `Diamond`, `Settings` |
| Shop screen | `ShoppingCart`, `Coin`, `Diamond`, `Lock`, `Close`, `Checkmark` |
| Inventory | `Backpack`, `Sword`, `Shield`, `Potion`, `TrashCan`, `Close` |
| Daily rewards | `Calendar`, `Gift`, `Chest`, `Checkmark`, `Lock` |
| Spin wheel | `Wheel`, `Ticket`, `Gift`, `Close` |
| Quests | `Target`, `Trophy`, `Clock`, `Checkmark` |
| Settings menu | `Settings`, `MusicOn`, `SoundOn`, `Close`, `Save` |
| Pet system | `Egg`, `Dog`, `Cat`, `Heart`, `Burger` |
| Social panel | `Friend`, `Player`, `Chat`, `Plus`, `MagnifyingGlass` |
| VIP offer | `VIP`, `Diamond`, `Lightning`, `Checkmark` |

## Missing icons

If the user requests an icon that is not in the library (for example "map", "bell", "gem of a different style"):

1. Say clearly that the library does not include it.
2. Suggest the nearest existing icon, or a text/emoji-free placeholder such as a plain `Frame` with a `TextLabel`.
3. Leave a clearly marked slot in the code: `-- TODO: replace with icon asset ID` plus an empty `Image = ""`.
4. Never fabricate an ID.

## Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| Icon shows a blank/white box | The asset failed to load for this experience: wrong owner/permissions, removed, or moderated. Run `examples/VerifyIcons.client.lua` to see which IDs fail, then re-upload under the experience owner and update `references/icons.json`. |
| Icon never loads | Wrong format. Must be `rbxassetid://<id>` with two slashes. |
| Icon looks stretched | `ScaleType` is `Stretch`, or the parent is not square. Use `Fit` + `UIAspectRatioConstraint`. |
| Icon looks pixelated | Rendered much larger than its source resolution. Reduce size or upload a larger source. |
| Icon pops in late | Call `IconLibrary.Preload({...})` before showing the screen. |
| `Unknown icon` warning | Key typo. Check `references/icons.md` or call `IconLibrary.List()`. |

## Output checklist

Before sending the answer, confirm that:

- [ ] Every asset ID comes from the library, in `rbxassetid://` format.
- [ ] Code comments, names, and in-game text are in English; the explanation is in the user's language.
- [ ] Icon objects have `BackgroundTransparency = 1` and a sensible `ScaleType`.
- [ ] Touch targets are at least 44 × 44 px.
- [ ] Any substituted or missing icon is called out explicitly.

## Bundled files

- `references/icons.md`: human-readable catalog with every key, description, and ID.
- `references/icons.json`: same data, machine-readable.
- `assets/IconLibrary.lua`: drop-in ModuleScript (`Get`, `Apply`, `Create`, `Preload`, `List`).
- `examples/ShopHUD.client.lua`: LocalScript that builds a currency HUD and a shop button. Needs both `IconLibrary` and `IconButton` in `ReplicatedStorage`.
- `examples/IconButton.lua`: reusable animated icon-button factory (mouse and touch).
- `examples/VerifyIcons.client.lua`: LocalScript that preloads every icon and prints the ones that fail.
- `scripts/generate_icon_module.py`: regenerates the data block in `IconLibrary.lua`, `icons.md`, and the index above from `icons.json`. `--check` fails if anything is stale.
- `scripts/validate.py`: repo checks used by CI (catalog, SKILL.md, key references).
