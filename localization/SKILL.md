---
name: localization
description: Localize Godot 4 UI and dialogue using the project's translation catalogs. Use to add a locale, audit missing keys or placeholders, test runtime language switching, or inspect text overflow and glyph support. Translation text follows the existing content policy; this is not a generic document-translation skill.
argument-hint: "[audit [res://catalog.csv] | setup | locale <code> | review]"
allowed-tools: Read Glob Grep Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/scripts/localization-audit.mjs *)
---

# Godot localization

!`node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs localization || echo GATE_UNAVAILABLE`

`NO_CONFIG` needs devinit; `CONFIG_ERROR` needs policy repair. Use `language.game_ui`, `localization.source_locale` and the existing catalog format. Adding keys does not authorize inventing dialogue or changing approved wording: follow `stopgen.text` and the user's request. Preserve translator comments and human-reviewed text.

## Audit

Run `node ${CLAUDE_SKILL_DIR}/scripts/localization-audit.mjs [res://catalog.csv ...]`. With no arguments it uses `localization.catalogs`, then discovers catalog files in translation folders. It checks CSV locale columns, missing/duplicate keys, empty cells and `%`/`{named}` placeholder agreement, plus literal `tr()`, `tr_n()` and key-like scene text. `--strict` also fails on possibly unused keys; dynamic lookup can make those warnings legitimate.

The checker does not certify runtime registration, plural forms, language quality, glyphs or layout. PO/MO inputs are reported as needing a gettext checker, not silently accepted. Preserve an existing PO workflow; run its installed gettext checks and the Godot runtime rather than converting it to CSV for this script.

## Setup or add a locale

- Read [Godot internationalization](https://docs.godotengine.org/en/stable/tutorials/i18n/internationalizing_games.html) and its import instructions for the project's engine version when the API or format is uncertain.
- Keep stable message keys separate from translated values. Do not build sentences by concatenating translated fragments. Preserve interpolation fields, translator context and plural intent; CSV's simple key/value columns are insufficient for complex contextual/plural messages. Use the established gettext workflow for those.
- Add the approved locale to the catalog and import it. Ensure generated `.translation` resources or PO files are registered in `internationalization/locale/translations` in `project.godot`. Do not manually edit generated translation resources or overwrite editor changes while the editor is open.
- Change locales through `TranslationServer.set_locale()`. Controls can auto-translate; refresh custom cached text on the translation-changed notification. Persist the user's chosen locale through the existing settings system.
- Exercise the longest real strings and a project-supported pseudolocale; test wrapping, focus, tooltips, numerals and the needed glyphs at supported resolutions. RTL requires an actual runtime pass, including mixed numerals and navigation; do not claim support from a locale code alone.

Report audited catalogs/locales, exact counts, translation provenance and runtime evidence. Mark unreviewed translations as drafts. Use `gameui` for authored layout fixes and `assetpipe` for fonts; do not download fonts or create art under an implicit localization request.
