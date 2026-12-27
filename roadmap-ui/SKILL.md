---
name: roadmap-ui
description: Dark work-app UI kit carried over from the retired Roadmap project (React + Tailwind v4 + Radix). Use when the user asks for "the Roadmap UI", "the Roadmap look", "the dark UI from Roadmap", or wants a new internal app, dashboard or admin tool to look like Roadmap. Covers theme tokens, fonts, pills, chips, avatars, grouped tables, menus, the split detail modal, the sidebar shell and toasts, with drop-in source files in assets/.
---

# Roadmap UI kit

A dark, dense, calm UI for internal work apps. It came from the Roadmap project (Django + React), which was retired on 2026-10-26. This skill carries the **look and the components only**. It does not carry the data model or the page features.

## Setup in a new project (about 15 minutes)

1. Stack: React 19, Vite, Tailwind CSS v4 (`@tailwindcss/vite`), TypeScript.
2. Install:
   ```sh
   pnpm add @fontsource-variable/inter @fontsource-variable/bricolage-grotesque @fontsource/commit-mono @radix-ui/react-dialog @radix-ui/react-dropdown-menu @radix-ui/react-popover
   ```
3. Copy `assets/theme.css` to `src/index.css` (or merge it in). Import it once in `main.tsx`.
4. Copy whichever of these the app needs into `src/ui/`:

| File | What it gives you |
|---|---|
| `assets/ui.tsx` | `PageHeader`, `StatusPill`, `Chip`, `Avatar`, `Avatars`, `PriorityLabel`, `EmptyIcon`, `DateText`, `Skeleton`, `tint()`, date helpers, button and input class strings |
| `assets/menus.tsx` | `menuPanel` / `menuItem` styles, `SelectMenu` (single or multi), `SearchPicker` (search-and-pick popover) |
| `assets/grouped-table.tsx` | `GroupedTable`: rows grouped under pill headers, collapsible, inside rounded table cards, with an inline "+ Add" row |
| `assets/detail-modal.tsx` | `DetailModal`: full-screen on phones, centred 90vh panel on desktop, details left and activity right, tabs on phones. `PropRow` for label/value rows |
| `assets/shell.tsx` | `AppShell`: 256px left sidebar on desktop, drawer on phones, `Wordmark`, `navLinkClass` |
| `assets/toast.tsx` | `toastError(err)` + `<Toaster/>` |

5. Fix imports to match the project's layout. The assets have no router or API dependency: links are plain `<a>` or a render prop, and data comes in through props.
6. Replace the `roadmap` wordmark in `shell.tsx` with the new app's name.

## Design tokens

Defined in `theme.css` under `@theme`, so Tailwind generates `bg-canvas`, `text-ink-3`, `border-line` and so on. All values are Tailwind's default gray scale.

| Token | Hex | Use |
|---|---|---|
| `canvas` | `#030712` | Page background (gray-950) |
| `panel` | `#0a0f1a` | Cards, sidebar, table cards |
| `line` | `#1f2937` | Every border and divider (gray-800) |
| `ink` | `#f9fafb` | Primary text (gray-50) |
| `ink-2` | `#d1d5db` | Secondary text, cell values (gray-300) |
| `ink-3` | `#9ca3af` | Labels, muted, placeholders (gray-400) |

Also used directly: menus `#0d1220`, activity side panel `#070b14`, focus `sky-500`/`sky-600`, hover wash `white/[0.025]` to `white/[0.06]`.

**Accent colours** are Tailwind 400-level hues: blue `#60A5FA`, violet `#A78BFA`, pink `#F472B6`, emerald `#34D399`, amber `#FBBF24`, red `#F87171`, cyan `#22D3EE`, gray `#9CA3AF`. Statuses, tags, teams and avatars all pick from this set.

## Type

| Role | Font | Typical classes |
|---|---|---|
| Body | Inter Variable | `text-[13px]` to `text-[14px]`, set on `body` |
| Headings, wordmark | Bricolage Grotesque Variable | `font-display text-[26px] md:text-[30px] font-bold tracking-tight` |
| Labels, IDs, counts | Commit Mono | the `label` utility: 10px, semibold, uppercase, `tracking-[0.14em]`, `text-ink-3` |

All three fonts are open source (SIL OFL) and self-hosted via Fontsource.

## Component rules

- **Tinted colour, never solid fills.** Pills, chips and avatars use the colour as text, 14 to 18% of it as background and 35 to 45% as border, through `tint(color, pct)` (CSS `color-mix`). This one rule creates most of the look.
- **Status pill:** rounded-full, uppercase, bold, 10.5px. **Chip** (tags, options): rounded-md, normal case, 12px.
- **Cards and tables:** `rounded-2xl border border-line bg-panel`. Rows are separated by `border-line/60`. Rows highlight on hover with `bg-white/[0.025]`. No zebra stripes, no shadows.
- **Buttons:** primary is a white pill with black text (`rounded-full bg-white text-black font-semibold`). Secondary is an outlined pill (`rounded-full border border-line text-ink-2 hover:text-ink`). There are no coloured buttons.
- **Segmented toggle:** an outlined pill track. The active option is a white pill.
- **Inputs:** `rounded-lg border border-line bg-canvas`, with `focus:border-sky-600`. Inline-edit fields are borderless until hover (`border-transparent hover:border-line`).
- **Empty values:** use a faint icon (`EmptyIcon`) or `–` in `text-ink-3/60`, never the word "None".
- **Loading:** use `animate-pulse` blocks shaped like the content (`Skeleton`), never spinners.
- **Errors:** use a red-tinted box (`border-red-900/70 bg-red-950/40 text-red-300`) or a toast.
- **Body glow:** a faint radial gradient at the top left of the page (in `theme.css`). Keep it subtle.
- **Mobile:** tables collapse to name + one key value. The sidebar becomes a drawer. The modal goes full-screen, with tabs in place of the second column. Desktop-only cells use `hidden md:flex`.

## Don't

- Don't call any of this "ClickUp-style" or "Soar-style", in code comments or UI copy. Describe the component by what it does.
- Don't add solid-colour buttons, drop shadows on cards, gradients on components or light mode unless the user asks.
- Don't copy page features from other products (tickers, countdowns, marketing navs). This kit is the theme and the building blocks only.
- This is not the Smartlink brand. If the new app must follow Smartlink brand rules, use the smartlink-brand skill instead, or ask the user which one wins.
