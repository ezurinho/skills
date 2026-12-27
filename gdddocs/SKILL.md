---
name: gdddocs
description: >-
  Stable game design documentation (GDD) and code navigation for Godot projects. Use when creating, reading or updating design docs (vision, core loop, one doc per system, content lists, UI flow, art/audio direction, glossary, balance tables, ADRs), when linking code to design with `# GDD:` references, when orienting in an unfamiliar codebase, and to generate the code map (scenes, classes, components, autoloads, event-bus signals, unused files). Modes: status (default), init, new, read, check, codemap, update.
when_to_use: >-
  "write/update the GDD", "document this system", "what does the design say about X", a new agent needs to understand the project, after structural code changes, before implementing a system (read its doc), after implementing one (update its status).
argument-hint: "[status | init | new system|content|adr <name> | read <topic> | check | codemap | update <doc-id>]"
allowed-tools: Read Glob Grep Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/scripts/codemap.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/scripts/gdd-check.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/install-template.mjs *)
---

# GDDDOCS — design docs and code map

## Project docs (live)

!`node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs gdddocs || echo GATE_UNAVAILABLE`

- `NO_CONFIG` → stop and run the devinit skill first.
- `CONFIG_ERROR` → repair and validate the policy before continuing; do not substitute defaults.
- Copy a template into the project with `node ${CLAUDE_SKILL_DIR}/../../scripts/install-template.mjs <skill>/templates/<file> <destination>` (it never overwrites). Templates with `{{placeholders}}` are read, filled and written instead.
- Write docs in `language.project_docs`. Machine-read parts stay in English: header keys (`id`, `status`…), section markers, the **column headers** and status values of tables that scripts read (roadmap scope, asset requests and register, playtest issues). Translate only the cell contents.

## Modes (`$ARGUMENTS`)

| Argument | What to do |
|---|---|
| none / `status` | Run `node ${CLAUDE_SKILL_DIR}/scripts/gdd-check.mjs`; show docs by status and the errors and warnings that matter |
| `init` | Ensure `docs/.gdignore` exists when `docs/` is inside the Godot project folder. Create the missing core docs from `templates/` (vision, core loop, glossary, changelog, UI flow, art/audio direction, `balance/README.md`), then `gdd-check.mjs --write-index`. Fill them **only with what the user tells you** (interview them about pitch, pillars and anti-goals); leave `TODO(human): …` elsewhere |
| `new system <id>` · `new content <id>` · `new adr <title>` | Copy `templates/system.md`, `content-list.md` or `adr.md` (ADRs are numbered `ADR-0001-<slug>.md` in `paths.decisions`), fill the header, regenerate the index, and add a changelog entry |
| `read <topic>` | The read guard below |
| `check` | `gdd-check.mjs` plus `codemap.mjs --check`; report broken references, systems implemented without docs, docs claiming code that does not exist, and a stale code map |
| `codemap` | Run `node ${CLAUDE_SKILL_DIR}/scripts/codemap.mjs`; report the summary and its warnings (bus signals without emitters or listeners, possibly unused files) |
| `update <doc-id>` | After implementing or changing a system: update its status, History row, the changelog, and the index |

## Structure (paths from the config)

```
docs/gdd/00-index.md        index; the table between markers is generated
docs/gdd/01-vision.md       pitch, pillars, audience, anti-goals
docs/gdd/02-core-loop.md    moment / session / meta loops
docs/gdd/systems/<id>.md    one system per file
docs/gdd/content/<id>.md    lists of enemies, items, levels (tables, not prose)
docs/gdd/balance/           formulas, balance changelog, simulation results (numbers live in res://data/*.tres)
docs/gdd/ui-flow.md         screens, transitions, HUD element types
docs/gdd/art-audio-direction.md, glossary.md, changelog.md
docs/decisions/ADR-*.md     architecture and design decisions
docs/player/                only what a player knows (store text, controls); the external reviewer reads this
docs/codemap/               generated; never edit by hand
```

Every doc starts with a title and one header line, for example:
`> id: combat · status: draft · pillar: P2 · owner: human · updated: 2026-11-04`
Required sections carry a marker in their heading, e.g. `## Правила для гравця <!-- #rules -->`. The check script relies on these markers, so keep them when translating headings.

## Rules

- **The GDD is the source of truth.** Code that implements a system carries `# GDD: <doc-id>#<section>` near the entry point. When code and doc disagree, either update the doc (if the user approved the change) or add an open question. Never leave them silently diverged.
- **Statuses:** `draft` → `approved` → `implemented` → `verified`, plus `deprecated` and `cut`. ADRs: `proposed` → `accepted` / `rejected` / `superseded`.
  - Only a human sets `approved` or `accepted`.
  - The agent may set `implemented` once code with `# GDD:` references exists, even before it is verified. Write "not verified" in the History row in that case.
  - `verified` needs evidence (a test, a playtest note, a screenshot), cited in History.
  - At `standard` and `strict` rigor, do not implement a `draft` system without the user's explicit go-ahead.
- **Do not invent design.** The stopgen policy (`stopgen.design`, `stopgen.autonomy`) applies to GDD content. Structure and clarify what the user says; propose alternatives only when the policy allows; mark gaps as `TODO(human)`.
- **One system per file, short and atomic.** Tables and numbered rules beat prose. Docs never repeat numbers; they link to the data (see `balance/README.md`).
- **Keep Godot out of `docs/`.** If `docs/` is inside the Godot project folder, it needs an empty `docs/.gdignore`. Otherwise Godot imports it (a `.csv` there is imported as a translation file by default).
- **One name per concept.** Use the glossary's terms in docs, code and UI. Add new terms there first.
- **Changelog** entry for every approved change: date, what, why, doc, who approved.
- **Player docs stay player-facing.** Never copy design intent, numbers or plans into `docs/player/`; the external reviewer must not learn the design from there.
- `strict` rigor: every architecture decision gets an ADR; every system doc needs all required sections before it is approved.

## Read guard (do not load whole docs)

1. Read `00-index.md`.
2. Find the doc by id or title (or `Grep` across `docs/gdd` for the topic).
3. List its headings with `Grep "^#" <file>` and read only the section you need (`Read` with offset/limit).
4. When you cite the design, cite `doc-id#section`.

## Code map: orientation for a new agent

`codemap.mjs` parses `project.godot`, `.tscn`/`.tres` and `.gd` files (no Godot needed) and writes `CODEMAP.md` (overview tables), `codemap.json` (full data), `scenes.mmd` (scene composition) and `events.mmd` (event-bus flow).
- Read `CODEMAP.md` before touching unfamiliar code: entry points, autoloads, bus signals, scenes, classes, reusable components, data resources.
- Regenerate it after adding or removing scenes, classes, autoloads or bus signals. The SessionStart hook says when it is stale.
- "Possibly unused" is a heuristic (files loaded through computed paths show up too). Ask the user before deleting anything.
- Large codebase and `gdddocs.serena: true`: Serena MCP over Godot's LSP (editor open) adds go-to-definition and find-references.
