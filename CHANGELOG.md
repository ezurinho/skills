# Changelog

All notable changes to this repo.

## 1.4.0 - 2026-12-29

- Improve the repo agent learning: recency-weighted success rates,
  context-aware rates for each action scope, a failure streak that resets
  on success, and a cooldown before a blocked action is retried.
- Add per-kind and per-context rate, confidence and streak to
  `python tools/agent.py status`.
- Add two actions: `compact_memory` (repair memory counts, duplicate
  blocks, missing cooldowns and long history) and `fix_changelog_date`
  (add or fix the date of the newest CHANGELOG entry).
- Add two checks: `memory_health` and `docs_commands` (every
  `python tools/<tool>.py` command in the docs points to a real tool).
- Explore the next best action when the top one is blocked, and keep a
  small observation snapshot in memory on every real cycle.
- Make observation faster: one skill scan returns the current state and
  the fix plan, and a scan cache in `.agent/scan-cache.json` skips the
  scan when no `SKILL.md` changed.
- Add a fourth safe fix to `tools/check_skills.py`: `tags` or `tools`
  stored as one text line become a list (`list from text`).
- Add 12 tests to `tools/test_tools.py` (67 in total).
- Update `README.md` and `tools/README.md` for 1.4.0.
- Real agent run: fixed 32 skills with the new list fix (34 values
  converted). Errors in `tools/check_skills.py` drop from 1,680 to 1,646.

## 1.3.0 - 2026-12-29

- Add `tools/agent.py`, the repo agent. It runs one OBSERVE, DECIDE, ACT,
  LEARN loop with no LLM: it reads the real checks, picks one safe action,
  applies it and saves the result in `.agent/memory.json`.
- Actions: safe skill fixes (`check_skills.py --fix`), README skill count,
  README version and the tools README table. After two failures of the same
  action and scope, the agent leaves it alone; a success clears the block.
- CLI: `python tools/agent.py run [--dry-run] [--json]`,
  `python tools/agent.py status [--json]` and `reset-memory`.
- Add `Current version: 1.3.0` and a "Repo agent" section to `README.md`.
- Add the repo agent section and `agent.py` row to `tools/README.md`.
- Add 11 agent tests to `tools/test_tools.py` (55 in total).
- First agent run: fixed 2,617 skills with safe fixes (2,672 changes).
  Errors in `tools/check_skills.py` drop from 4,352 to 1,680.

## 1.2.0 - 2026-12-29

- Add `--fix` and `--dry-run` to `tools/check_skills.py`. It fixes three
  safe issues: name from folder, description on one line, and risk in
  lowercase.
- `tools/check_skills.py` now warns when `risk` is not lowercase.
- Add `--summary` and `--csv` to `tools/check_skills.py` for counts by type.
- Add `--counts` and `--top` to `tools/find_skill.py` for counts by risk
  and tag.
- Add `tools/list_by_tag.py` to list tags with counts and list skills by tag.
- Make the tools faster: read the first 4 KB of each file, skip extra
  parsing for plain values, and use 8 workers.
- Add 20 more tests in `tools/test_tools.py` (44 in total).
- Update `tools/README.md` and `README.md`.

## 1.1.0 - 2026-12-29

- Add `tools/find_skill.py` to search skills by word, risk, tag or author.
- Add `tools/check_skills.py` to check every `SKILL.md` and print a short
  summary.
- Add `tools/skill_meta.py` with a small front matter reader and no YAML
  library.
- Add `tools/test_tools.py` with tests for both tools and small temp fixtures.
- Add `tools/README.md` with examples for every flag.
- Add "Find a skill" and "Check the library" sections to `README.md`.
- Add `CHANGELOG.md` and `.gitignore`.

## 1.0.0 - 2026-12-28

- Add 16,220 skill folders, one `SKILL.md` each.
- Add `README.md` with the skill layout, how to use a skill and how to add
  one.
