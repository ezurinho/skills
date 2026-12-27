---
name: assetpipe
description: >-
  Asset pipeline for Godot projects: bringing art, audio, models and fonts into the project with recorded provenance and license, naming and placement, import settings per asset type, scale and style consistency, replacing placeholders, the asset register, generated credits, and audits for unregistered, mislicensed, unused, duplicate or oversized assets. Modes: add, replace, audit, credits, import.
when_to_use: >-
  "add these assets/sprites/sounds/fonts", "where do I put this", "can we use this asset/license", "replace the placeholder", "generate credits", "check our assets", import settings questions.
argument-hint: "[add <file|folder> | replace <placeholder> | audit | credits | import <type>]"
allowed-tools: Read Glob Grep Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/scripts/asset-audit.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/scripts/credits.mjs *)
---

# ASSETPIPE — every asset accounted for

## Asset settings (live)

!`node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs assetpipe || echo GATE_UNAVAILABLE`

- `NO_CONFIG` → stop and run the devinit skill first.
- `CONFIG_ERROR` → repair and validate the policy before continuing; do not substitute defaults.
- **stopgen** decides whether the agent may *create* an asset. **assetpipe** decides how any asset (from a person, a store, a CC0 kit, or allowed generation) *enters* the project.

## Modes (`$ARGUMENTS`)

| Argument | What to do |
|---|---|
| `add <file\|folder>` | The intake procedure below for each asset |
| `replace <placeholder>` | The replacement procedure below |
| `audit` | Run `node ${CLAUDE_SKILL_DIR}/scripts/asset-audit.mjs`; report license problems first, then provenance gaps, naming, import, size, duplicates and unused files. Change nothing without approval |
| `credits` | Run `node ${CLAUDE_SKILL_DIR}/scripts/credits.mjs` to preview, then `--write` (writes `assetpipe.credits_file`). The in-game credits screen reads that file or the same data |
| `import <type>` | Recommend import settings for the type from [references/import-and-naming.md](references/import-and-naming.md); prefer project-wide importer defaults |

## Intake procedure (`add`)

1. **Provenance.** Ask, never guess: who made it, where it came from (own / commissioned / store / CC0 kit / AI-generated), the license, the exact attribution text, the URL, and whether it was modified.
2. **License check** against `assetpipe.allowed_licenses` and `assetpipe.commercial` ([references/licenses.md](references/licenses.md)). Not allowed or unclear → stop and tell the user. Store licenses that forbid redistribution → warn before committing to a public repository.
3. **Content policy.** AI-generated → the category's stopgen level must allow it, and the source is recorded as `ai-generated` (it must be disclosed on Steam).
4. **Name and place** it: snake_case and the project's structure (feature or type folders).
5. **Import settings** for its type; check the scale and footprint against the art direction (pixels per unit, character height, 1 unit = 1 m, pivot conventions).
6. **Register** it: one row in `paths.asset_register` (`id,path,type,status,source,author,license,attribution,url,modified,date`; status `final` or `wip`). Keep column names and values in English.
7. **Close the loop**: if it fulfils a request in `paths.asset_requests`, set that request to `done`; regenerate the credits if the license needs attribution.

## Replacement procedure (`replace`)

1. The real asset passes intake (steps 1–6).
2. It keeps the placeholder's footprint: size, pivot or origin, collision. If the real art needs a different collision, that is a design change: ask.
3. Swap the reference in the scene or resource; keep node names, so code and animations keep working.
4. Verify that the scene loads and looks right (screenshot or `NOT VERIFIED`), delete the placeholder file, update the register and the request.

## Consistency rules

- One scale system: pixels per unit / tile size (2D), or 1 unit = 1 m and texel density (3D), from `art-audio-direction.md` and `assetpipe.pixels_per_unit` / `world_scale`.
- Shared palette, outline and lighting direction for 2D art; animation frame rates consistent per style.
- Audio normalized to the project's loudness target; consistent tails and fades.
- Origins: 2D characters at their feet, 3D models at the ground centre, UI at the top-left of their rect.
- Inconsistencies go to the user as findings, with examples. Do not "fix" art yourself.

## Gates

Before the release candidate: every shipped asset registered with an allowed license, no placeholders, no open requests, credits generated (antislop-game `gate`, asset audit).
