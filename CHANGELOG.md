# Changelog

All notable changes to this repo.

## 1.55.0 - 2027-01-02

- Add the missing skills from the local skills folder: 111,437 new skills
  (16,220 to 127,657 in total). Each new folder holds only a `SKILL.md`
  file, the same layout as the rest of the library. Pushed in batches.
- Add `tools/sync_skills.py` to copy skills that are missing in the library
  from another skills folder, for example a local skills folder. It copies
  only the `SKILL.md` file, never copies other files, never overwrites a
  skill that is already in the library and compares names without case.
  Flags: `--source DIR`, `--root DIR`, `--limit N`, `--dry-run` and
  `--json`. Text output shows the missing, copied and left counts; JSON
  output has `missing`, `copied_count`, `remaining`, `errors` and
  `dry_run`. It exits with code 1 when a copy fails and 2 when a folder is
  missing.
- Add 8 tests to `tools/test_tools.py` (281 in total) for the sync tool:
  copy only SKILL.md, keep existing skills, case-insensitive names, limit,
  dry run, JSON and text output, missing folder and copy error.
- Remove the Capy crew credit: the README now says the skills are collected
  by ezurinho, and two skill files (`modernize`, `runaway-stopper`) no
  longer mention Capy names.
- Update `README.md` and `tools/README.md` with the sync tool and the new
  skill count.
- Repo agent fixes on the new skills: `fix_skills_safe` fixed 28,686 skills
  (29,606 changes) in 52.4s and left 18,680 errors (description one line:
  21,966, name from folder: 7,538, list from text: 102); `fix_risk_words`
  fixed 195 skills (195 changes, `safe` to `low`).
- Regenerate every `.agent` report with the repo agent for 127,657 skills:
  the run wrote 48 reports and the overview, then a follow-up run reported
  `agent: nothing to do · hit rate 100% (185/185) · 0 blocked`.
  Report lines: `agent: Fix risk words · hit rate 100% (137/137) · 0 blocked`,
  `agent: Write duplicate skill report · hit rate 100% (138/138) · 0 blocked`,
  `agent: Write skill errors report · hit rate 100% (139/139) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (144/144) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (185/185) · 0 blocked`.
  `status` shows `avg action time: 1.85s`, `slowest kind: fix_skills_safe ·
  avg 52.56s`, `best kind: write_agent_readme · rate 83% (45/45)`,
  `worst kind: fix_risk_words · rate 73% (2/2)`, `confidence: 98% (185 tries)`,
  `memory: memory is clean (185 history entries, 0 blocked)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`.
- Check result on this repo: 127,657 skills, 885 clean, 18,485 with errors
  (18,485 errors), 109,356 with warnings (422,901 warnings), 155 duplicate
  name groups (316 folders), 1,776 duplicate description groups (4,626
  skills), 1,916 folder names to review, 1,640 high or critical risk skills,
  106,109 missing risk and 17,414 with no front matter.
- The full test suite ran 281 tests in 81.494s and all passed.

## 1.54.0 - 2027-01-01

- Add a new report `.agent/skill-risky-warning-dates.md` with high and
  critical risk skills that have warnings, by skill date month: the top 20
  months by count with total skills and risky warning share. It is written
  once three or more months have a high or critical skill with warnings.
- Add the `skill_risky_warning_dates_report` check and the
  `write_risky_warning_dates_report` action. The skill scan now counts
  high or critical risk skills with warnings by date month in
  `date_risky_warning_counts` and their total in
  `risky_warning_dated_skills`, in scan cache v45.
- Improve status and learning: the memory summary now exposes a `trend`
  field for each action kind and scope (recent rate minus overall rate)
  and picks the best and worst trend kind and scope. `status` shows the
  best and worst trend kind and scope lines.
- Add `--min-tools N` and `--max-tools N` to `find_skill.py` and
  `list_by_tag.py` to match only skills in a tool count range, and include
  the `tool_count` in JSON results when either tool filter is used.
- The observation snapshot keeps the risky warning dates report state.
- Add 5 tests to `tools/test_tools.py` (273 in total).
- Real agent run: wrote `.agent/skill-risky-warning-dates.md`
  (16,220 skills: 2,915 with dates, 1,222 high or critical with warnings,
  1,222 with dates, 12 months with high or critical warning skills; top
  months: `2026-02` 355 of 493 (72.0%), `2026-12` 286 of 637 (44.9%),
  `2026-07` 157 of 253 (62.1%), `2026-09` 156 of 386 (40.4%),
  `2026-11` 105 of 208 (50.5%), `2026-03` 97 of 243 (39.9%),
  `2026-08` 23 of 102 (22.5%), `2026-06` 20 of 172 (11.6%),
  `2026-05` 9 of 47 (19.1%), `2026-04` 6 of 88 (6.8%),
  `2026-01` 6 of 8 (75.0%) and `2026-10` 2 of 277 (0.7%)),
  `.agent/overview.md` (16,220 skills and 46 reports) and
  `.agent/README.md` with 48 files. Report lines:
  `agent: Write risky warning dates report · hit rate 100% (133/133) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (134/134) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (135/135) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (135/135) · 0 blocked`.
  `status` shows `avg action time: 0.34s`, `recent avg action time: 0.34s`,
  `slowest kind: write_source_report · avg 5.95s`,
  `fastest kind: write_agent_readme · avg 0.00s`,
  `best kind: write_agent_readme · rate 83% (44/44)`,
  `worst kind: fix_risk_words · rate 67% (1/1)`,
  `best trend kind: write_agent_readme · +3% (recent 86% vs overall 83%)`,
  `worst trend kind: fix_risk_words · 0% (recent 67% vs overall 67%)`,
  `slowest scope: write_source_report [.agent/skill-sources.md] · avg 5.95s`,
  `fastest scope: write_agent_readme [.agent/README.md] · avg 0.00s`,
  `best scope: write_agent_readme [.agent/README.md] · rate 83% (44/44)`,
  `worst scope: fix_risk_words [skills] · rate 67% (1/1)`,
  `best trend scope: write_agent_readme [.agent/README.md] · +3% (recent 86% vs overall 83%)`,
  `worst trend scope: fix_risk_words [skills] · 0% (recent 67% vs overall 67%)`,
  `best recent kind: write_agent_readme · recent rate 86% (5/5)`,
  `worst recent kind: fix_risk_words · recent rate 67% (1/1)`,
  `best recent scope: write_agent_readme [.agent/README.md] · recent rate 86% (5/5)`,
  `worst recent scope: fix_risk_words [skills] · recent rate 67% (1/1)`,
  `slowest recent kind: write_source_report · recent avg 5.95s`,
  `fastest recent kind: write_agent_readme · recent avg 0.00s`,
  `slowest recent scope: write_source_report [.agent/skill-sources.md] · recent avg 5.95s`,
  `fastest recent scope: write_agent_readme [.agent/README.md] · recent avg 0.00s`,
  `confidence: 97% (135 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (135 history entries, 0 blocked) and 61/63 checks ok (failed:
  `skills_check`, `duplicate_skills`). The kinds list starts with
  `write_agent_readme` (44 tries) and `write_overview_report` (41 tries);
  `write_overview_report` shows avg 0.37s and recent avg 0.44s, and
  `write_risky_warning_dates_report` shows avg 0.35s.
- Real filter run: `find_skill.py --min-tools 3 --max-tools 3 --limit 3`
  returned `a4a`, `agent-memory-discipline` and `ai-dev-jobs-mcp`
  (`Showing 3 of 143 skills.`), with `"tool_count": 3` in JSON.
  `list_by_tag.py --min-tools 3 --max-tools 3 --top 3` printed
  `Skills with exactly 3 tools: 143` and the top tags `mcp` 33,
  `chinese` 14 and `crossframe` 12 (`Tags (top 3 of 499):`).
  `list_by_tag.py mcp --min-tools 3 --max-tools 3 --limit 3` returned
  `a4a`, `agent-memory-discipline` and `ai-dev-jobs-mcp`
  (`Showing 3 of 33 skills with tag: mcp (3 tools).`).
- The full test suite ran 273 tests in 45.387s and all passed.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`,
  `.agent/memory.json`, `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-risky-warning-dates.md` for 1.54.0.

## 1.53.0 - 2026-12-31

- Add a new report `.agent/skill-risky-warning-authors.md` with high and
  critical risk skills that have warnings, by skill author: the top 20
  authors by count with total skills and risky warning share. It is written
  once ten or more authors have a high or critical skill with warnings.
- Add the `skill_risky_warning_authors_report` check and the
  `write_risky_warning_authors_report` action. The skill scan now counts
  high or critical risk skills with warnings by author in
  `author_risky_warning_counts` and their total in
  `risky_warning_authored_skills`, in scan cache v44.
- Improve status: `status` now shows the best action kind and the worst
  action kind by rate and tries, and the summary exposes `best_kind` and
  `worst_kind`.
- Add `--min-tags N` and `--max-tags N` to `find_skill.py` and
  `list_by_tag.py` to match only skills in a tag count range, and include
  the `tag_count` in JSON results when either tag filter is used.
- The observation snapshot keeps the risky warning authors report state.
- Add 5 tests to `tools/test_tools.py` (268 in total).
- Real agent run: wrote `.agent/skill-risky-warning-authors.md`
  (16,220 skills: 1,742 with an author, 1,222 high or critical with
  warnings, 317 with an author, 137 authors with high or critical warning
  skills; top authors: `ShianMike` 75 of 97 (77.3%), `Boring Marketing,
  LLC` 22 of 32 (68.8%), `Pawel Huryn` 17 of 39 (43.6%),
  `rhinorescuejason-cpu` 15 of 15 (100.0%), `sickn33` 7 of 12 (58.3%),
  `Romuald Czlonkowski` 7 of 7 (100.0%) and `superdesigndev` 7 of 7
  (100.0%)), `.agent/overview.md` (16,220 skills and 45 reports) and
  `.agent/README.md` with 47 files. Report lines:
  `agent: Write risky warning authors report · hit rate 100% (130/130) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (131/131) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (132/132) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (132/132) · 0 blocked`.
  `status` shows `avg action time: 0.34s`, `recent avg action time: 0.34s`,
  `slowest kind: write_source_report · avg 5.95s`,
  `fastest kind: write_agent_readme · avg 0.00s`,
  `best kind: write_agent_readme · rate 83% (43/43)`,
  `worst kind: fix_risk_words · rate 67% (1/1)`,
  `slowest scope: write_source_report [.agent/skill-sources.md] · avg 5.95s`,
  `fastest scope: write_agent_readme [.agent/README.md] · avg 0.00s`,
  `best scope: write_agent_readme [.agent/README.md] · rate 83% (43/43)`,
  `worst scope: fix_risk_words [skills] · rate 67% (1/1)`,
  `best recent kind: write_agent_readme · recent rate 86% (5/5)`,
  `worst recent kind: fix_risk_words · recent rate 67% (1/1)`,
  `best recent scope: write_agent_readme [.agent/README.md] · recent rate 86% (5/5)`,
  `worst recent scope: fix_risk_words [skills] · recent rate 67% (1/1)`,
  `slowest recent kind: write_source_report · recent avg 5.95s`,
  `fastest recent kind: write_agent_readme · recent avg 0.00s`,
  `slowest recent scope: write_source_report [.agent/skill-sources.md] · recent avg 5.95s`,
  `fastest recent scope: write_agent_readme [.agent/README.md] · recent avg 0.00s`,
  `confidence: 97% (132 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (132 history entries, 0 blocked) and 60/62 checks ok (failed:
  `skills_check`, `duplicate_skills`). The kinds list starts with
  `write_agent_readme` (43 tries) and `write_overview_report` (40 tries);
  `write_overview_report` shows avg 0.37s and recent avg 0.46s.
- Real filter run: `find_skill.py --min-tags 4 --max-tags 4 --limit 3`
  returned `a2a`, `aas-compose-stack` and `aas-discover`
  (`Showing 3 of 207 skills.`). `list_by_tag.py --min-tags 4 --max-tags 4
  --top 3` printed `Skills with exactly 4 tags: 207` and the top tags
  `mcp` 19, `multi-platform` 14 and `real-time-communication` 14
  (`Tags (top 3 of 499):`). `list_by_tag.py mcp --min-tags 4 --max-tags 4
  --limit 3` returned `aas-compose-stack`, `aas-discover` and
  `aas-review-stack` (`Showing 3 of 19 skills with tag: mcp (4 tags).`).
- The full test suite ran 268 tests in 32.635s and all passed.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`,
  `.agent/memory.json`, `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-risky-warning-authors.md` for 1.53.0.

## 1.52.0 - 2026-12-31

- Add a new report `.agent/skill-risky-warning-sources.md` with high and
  critical risk skills that have warnings, by skill source: the top 20
  sources by count with total skills and risky warning share. It is written
  once ten or more sources have a high or critical skill with warnings.
- Add the `skill_risky_warning_sources_report` check and the
  `write_risky_warning_sources_report` action. The skill scan now counts
  high or critical risk skills with warnings by source in
  `source_risky_warning_counts` and their total in
  `risky_warning_sourced_skills`, in scan cache v43.
- Improve status: `status` now shows the best action scope and the worst
  action scope by rate and tries, and the summary exposes `best_scope` and
  `worst_scope`.
- Add `--max-warnings N` to `find_skill.py` and `list_by_tag.py` to match
  only skills with at most N warnings, and include the `warnings` count in
  JSON results when either warning filter is used.
- The observation snapshot keeps the risky warning sources report state.
- Add 5 tests to `tools/test_tools.py` (263 in total).
- Real agent run: wrote `.agent/skill-risky-warning-sources.md`
  (16,220 skills: 2,972 with a source, 1,222 high or critical with warnings,
  1,222 with a source, 398 sources with high or critical warning skills;
  top sources: `community` 475 of 1,054 (45.1%), `self` 143 of 743
  (19.2%), `https://github.com/BagelHole/DevOps-Security-Agent-Skills` 134
  of 150 (89.3%), `https://github.com/phuryn/product-engineering` 17 of 39
  (43.6%), `https://github.com/amElnagdy/delegate-skills` 17 of 18
  (94.4%), `vibeship-spawner-skills (Apache 2.0)` 14 of 45 (31.1%) and
  `https://github.com/superdesigndev/treg` 7 of 7 (100.0%)),
  `.agent/overview.md` (16,220 skills and 44 reports) and
  `.agent/README.md` with 46 files. Report lines:
  `agent: Write risky warning sources report · hit rate 100% (127/127) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (128/128) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (129/129) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (129/129) · 0 blocked`.
  `status` shows `avg action time: 0.34s`, `recent avg action time: 0.34s`,
  `slowest kind: write_source_report · avg 5.95s`,
  `fastest kind: write_agent_readme · avg 0.00s`,
  `slowest scope: write_source_report [.agent/skill-sources.md] · avg 5.95s`,
  `fastest scope: write_agent_readme [.agent/README.md] · avg 0.00s`,
  `best scope: write_agent_readme [.agent/README.md] · rate 83% (42/42)`,
  `worst scope: fix_risk_words [skills] · rate 67% (1/1)`,
  `best recent kind: write_agent_readme · recent rate 86% (5/5)`,
  `worst recent kind: fix_risk_words · recent rate 67% (1/1)`,
  `best recent scope: write_agent_readme [.agent/README.md] · recent rate 86% (5/5)`,
  `worst recent scope: fix_risk_words [skills] · recent rate 67% (1/1)`,
  `slowest recent kind: write_source_report · recent avg 5.95s`,
  `fastest recent kind: write_agent_readme · recent avg 0.00s`,
  `slowest recent scope: write_source_report [.agent/skill-sources.md] · recent avg 5.95s`,
  `fastest recent scope: write_agent_readme [.agent/README.md] · recent avg 0.00s`,
  `confidence: 97% (129 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (129 history entries, 0 blocked) and 59/61 checks ok (failed:
  `skills_check`, `duplicate_skills`). The kinds list starts with
  `write_agent_readme` (42 tries) and `write_overview_report` (39 tries);
  `write_overview_report` shows avg 0.38s and recent avg 0.48s.
- Real filter run: `find_skill.py --risk critical --min-warnings 2
  --max-warnings 2 --limit 3` returned `3d-science-shorts`,
  `60fps-animation` and `accept-session`, each with 2 warnings
  (`Showing 3 of 975 skills.`). `list_by_tag.py --min-warnings 2
  --max-warnings 2 --top 3` printed `Skills with exactly 2 warnings: 1,552`
  and the top tags `ai-enhancement` 1, `content-analysis` 1 and
  `frameworks` 1 (`Tags (top 3 of 9):`). `list_by_tag.py web
  --min-warnings 1 --max-warnings 1 --limit 3` printed `inspo-to-design`
  and `Found 1 skill with tag: web (1 warning).`.
- The full test suite ran 263 tests in 29.352s and all passed.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`,
  `.agent/memory.json`, `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-risky-warning-sources.md` for 1.52.0.

## 1.51.0 - 2026-12-31

- Add a new report `.agent/skill-risky-warning-skills.md` with high and
  critical risk skills that have warnings: the top 20 by warning count with
  risk, warnings and description. It is written once 100 or more skills
  exist and at least one high or critical skill has warnings.
- Add the `skill_risky_warning_skills_report` check and the
  `write_risky_warning_skills_report` action. The skill scan now counts
  high and critical risk skills with warnings in `risky_warning_total` and
  keeps the top 20 in `risky_warning_skills`, in scan cache v42.
- Improve status: `status` now shows the slowest action scope and the
  fastest action scope by average time, and the summary exposes
  `slowest_scope` and `fastest_scope`.
- Add `--min-warnings N` to `find_skill.py` and `list_by_tag.py` to match
  only skills with at least N warnings, and include the `warnings` count in
  JSON results when the filter is used.
- The observation snapshot keeps the risk warning skills report state.
- Add 5 tests to `tools/test_tools.py` (258 in total).
- Real agent run: wrote `.agent/skill-risky-warning-skills.md`
  (16,220 skills: 1,568 high or critical, 1,222 with warnings; the top 20
  are critical risk skills with 2 warnings, starting with
  `3d-science-shorts`, `60fps-animation` and `accept-session`),
  `.agent/overview.md` (16,220 skills and 43 reports) and
  `.agent/README.md` with 45 files. Report lines:
  `agent: Write risk warning skills report · hit rate 100% (124/124) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (125/125) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (126/126) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (126/126) · 0 blocked`.
  `status` shows `avg action time: 0.34s`, `recent avg action time: 0.34s`,
  `slowest kind: write_source_report · avg 5.95s`,
  `fastest kind: write_agent_readme · avg 0.00s`,
  `slowest scope: write_source_report [.agent/skill-sources.md] · avg 5.95s`,
  `fastest scope: write_agent_readme [.agent/README.md] · avg 0.00s`,
  `best recent kind: write_agent_readme · recent rate 86% (5/5)`,
  `worst recent kind: fix_risk_words · recent rate 67% (1/1)`,
  `best recent scope: write_agent_readme [.agent/README.md] · recent rate 86% (5/5)`,
  `worst recent scope: fix_risk_words [skills] · recent rate 67% (1/1)`,
  `slowest recent kind: write_source_report · recent avg 5.95s`,
  `fastest recent kind: write_agent_readme · recent avg 0.00s`,
  `slowest recent scope: write_source_report [.agent/skill-sources.md] · recent avg 5.95s`,
  `fastest recent scope: write_agent_readme [.agent/README.md] · recent avg 0.00s`,
  `confidence: 97% (126 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (126 history entries, 0 blocked) and 58/60 checks ok (failed:
  `skills_check`, `duplicate_skills`). The kinds list starts with
  `write_agent_readme` (40 tries) and `write_overview_report` (37 tries);
  `write_overview_report` shows avg 0.48s and recent avg 0.53s.
- Real filter run: `find_skill.py --risk critical --min-warnings 2 --sort
  warnings --limit 3` returned `3d-science-shorts`, `60fps-animation` and
  `accept-session`, each with 2 warnings (`Showing 3 of 975 skills.`).
  `list_by_tag.py --min-warnings 2 --top 5` printed
  `Skills with at least 2 warnings: 14,584` and the top tags
  `affiliate-marketing` 47, `frontend` 16, `malware` 14,
  `malware-analysis` 12 and `reverse-engineering` 12
  (`Tags (top 5 of 1307):`). `list_by_tag.py web --min-warnings 2 --limit 3`
  printed `Found 1 skill with tag: web (at least 2 warnings).` and
  `owasp-web-security`.
- The full test suite ran 258 tests in 24.286s and all passed.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`,
  `.agent/memory.json`, `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-risky-warning-skills.md` for 1.51.0.

## 1.50.0 - 2026-12-31

- Add a new report `.agent/skill-warning-tool-pairs.md` with tool pairs
  that appear together in warning skills: the top 20 tool pairs by warning
  skill count with share of warning tooled skills. It is written once 100
  or more skills exist, a skill with warnings has tools and three or more
  warning tool pairs exist.
- Add the `skill_warning_tool_pairs_report` check and the
  `write_warning_tool_pairs_report` action. The skill scan now counts
  warning tool pairs in `tool_pair_warning_counts` and
  `tool_pair_warning_total`, and keeps them in scan cache v41.
- Improve status: `status` now shows the slowest recent action scope and
  the fastest recent action scope by recent average time, and the summary
  exposes `slowest_recent_scope` and `fastest_recent_scope`.
- Add `--sort size` to `find_skill.py` and `list_by_tag.py` to order skills
  by SKILL.md size from largest to smallest, and include `size_bytes` in
  JSON results.
- The observation snapshot keeps the warning tool pairs report state.
- Add 5 tests to `tools/test_tools.py` (253 in total).
- Real agent run: wrote `.agent/skill-warning-tool-pairs.md`
  (16,220 skills: 15,219 with warnings, 29 warning skills with tools,
  63 warning tool pairs; top pairs: `bash + read`, `glob + grep`,
  `glob + read` and `grep + read` 25 each (86.2%), `bash + glob`,
  `bash + grep`, `bash + write` and `read + write` 22 each (75.9%)),
  `.agent/overview.md` (16,220 skills and 42 reports) and
  `.agent/README.md` with 44 files. Report lines:
  `agent: Write warning tool pairs report · hit rate 100% (121/121) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (122/122) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (123/123) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (123/123) · 0 blocked`.
  `status` shows `avg action time: 0.34s`, `recent avg action time: 0.34s`,
  `slowest kind: write_source_report · avg 5.95s`,
  `fastest kind: write_agent_readme · avg 0.00s`,
  `best recent kind: write_agent_readme · recent rate 86% (5/5)`,
  `worst recent kind: fix_risk_words · recent rate 67% (1/1)`,
  `best recent scope: write_agent_readme [.agent/README.md] · recent rate 86% (5/5)`,
  `worst recent scope: fix_risk_words [skills] · recent rate 67% (1/1)`,
  `slowest recent kind: write_source_report · recent avg 5.95s`,
  `fastest recent kind: write_agent_readme · recent avg 0.00s`,
  `slowest recent scope: write_source_report [.agent/skill-sources.md] · recent avg 5.95s`,
  `fastest recent scope: write_agent_readme [.agent/README.md] · recent avg 0.00s`,
  `confidence: 97% (123 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (123 history entries, 0 blocked) and 57/59 checks ok (failed:
  `skills_check`, `duplicate_skills`). The kinds list starts with
  `write_agent_readme` (40 tries) and `write_overview_report` (37 tries);
  `write_overview_report` shows avg 0.48s and recent avg 0.53s.
- Real sort run: `find_skill.py --sort size --limit 3 --json` returned
  `faceless-youtube-video-creator` (186,743 bytes), `do-in-parallel`
  (120,588 bytes) and `claude-api` (115,612 bytes); `list_by_tag.py web
  --sort size --limit 3` returned `client-secret-exposure-audit`,
  `assay` and `inspo-to-design` (`Showing 3 of 4 skills with tag: web.`).
- The full test suite ran 253 tests in 36.723s and all passed.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`,
  `.agent/memory.json`, `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-warning-tool-pairs.md` for 1.50.0.

## 1.49.0 - 2026-12-31

- Add a new report `.agent/skill-warning-tag-pairs.md` with tag pairs that
  appear together in warning skills: the top 20 tag pairs by warning skill
  count with share of warning tagged skills. It is written once 100 or more
  skills exist, a skill with warnings has tags and three or more warning
  tag pairs exist.
- Add the `skill_warning_tag_pairs_report` check and the
  `write_warning_tag_pairs_report` action. The skill scan now counts warning
  tag pairs in `tag_pair_warning_counts` and `tag_pair_warning_total`, and
  keeps them in scan cache v40.
- Improve status: `status` now shows the fastest action kind by average
  time and the fastest recent action kind by recent average time, and the
  summary exposes `fastest_kind` and `fastest_recent_kind`.
- Add `--has-warnings` and `--has-errors` to `find_skill.py` and
  `list_by_tag.py` to match only skills with warnings or errors.
- The observation snapshot keeps the warning tag pairs report state.
- Add 5 tests to `tools/test_tools.py` (248 in total).
- Real agent run: wrote `.agent/skill-warning-tag-pairs.md`
  (16,220 skills: 15,219 with warnings, 972 warning skills with tags,
  13,011 warning tag pairs; top pairs: `csv + notion`, `csv + sme`,
  `csv + sql` and `sme + sql` 100 each (10.3%), `notion + sme` and
  `notion + sql` 99 each (10.2%)), `.agent/overview.md` (16,220 skills and
  41 reports) and `.agent/README.md` with 43 files. Report lines:
  `agent: Write warning tag pairs report · hit rate 100% (118/118) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (119/119) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (120/120) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (120/120) · 0 blocked`.
  `status` shows `avg action time: 0.34s`, `recent avg action time: 0.34s`,
  `slowest kind: write_source_report · avg 5.95s`,
  `fastest kind: write_agent_readme · avg 0.00s`,
  `best recent kind: write_agent_readme · recent rate 86% (5/5)`,
  `worst recent kind: fix_risk_words · recent rate 67% (1/1)`,
  `best recent scope: write_agent_readme [.agent/README.md] · recent rate 86% (5/5)`,
  `worst recent scope: fix_risk_words [skills] · recent rate 67% (1/1)`,
  `slowest recent kind: write_source_report · recent avg 5.95s`,
  `fastest recent kind: write_agent_readme · recent avg 0.00s`,
  `confidence: 97% (120 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (120 history entries, 0 blocked) and 56/58 checks ok (failed:
  `skills_check`, `duplicate_skills`). The kinds list starts with
  `write_agent_readme` (39 tries) and `write_overview_report` (36 tries);
  `write_overview_report` shows avg 0.52s and recent avg 0.56s.
- Real filter run: `find_skill.py --has-warnings --counts --top 3` reported
  15,219 skills (no risk 13,009, critical 1,222, low 943, offensive 34,
  unknown 11; top tags mcp 112, sql 109, csv 107), and `list_by_tag.py
  --has-errors --top 3` reported `Skills with errors: 321` with top tags
  security 3, debugging 2 and action-items 1.
- The full test suite ran 248 tests in 33.582s and all passed.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`,
  `.agent/memory.json`, `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-warning-tag-pairs.md` for 1.49.0.

## 1.48.0 - 2026-12-31

- Add a new report `.agent/skill-warning-description-lengths.md` with
  warning skills by description length group: the top 20 description length
  groups by warning skill count with total skills and warning share. It is
  written once 100 or more skills exist, a skill with warnings has a
  description and skills fall into two or more description length groups.
- Add the `skill_warning_description_lengths_report` check and the
  `write_warning_description_lengths_report` action. The skill scan now
  counts warning skills with descriptions in `warning_described_skills` and
  warning skills by description length group in
  `description_length_warning_counts`, and keeps them in scan cache v39.
- Improve status: `status` now shows the worst recent action scope by recent
  rate and tries, and the summary exposes `worst_recent_scope`.
- Add repeatable `--exclude-source` and `--exclude-author` to
  `find_skill.py` and `list_by_tag.py`; skills with any given source or
  author are skipped.
- The observation snapshot keeps the warning description lengths report
  state.
- Add 5 tests to `tools/test_tools.py` (243 in total).
- Real agent run: wrote `.agent/skill-warning-description-lengths.md`
  (16,220 skills: 15,219 with warnings, 15,216 warning skills with
  descriptions, 4 description length groups; top groups: `160+ chars`
  10,753/11,056 (97.3%), `80-159 chars` 3,706/4,100 (90.4%), `30-79 chars`
  735/768 (95.7%), `Under 30 chars` 22/22 (100.0%)), `.agent/overview.md`
  (16,220 skills and 40 reports) and `.agent/README.md` with 42 files.
  Report lines:
  `agent: Write warning description lengths report · hit rate 100% (115/115) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (116/116) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (117/117) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (117/117) · 0 blocked`.
  `status` shows `avg action time: 0.34s`, `recent avg action time: 0.34s`,
  `slowest kind: write_source_report · avg 5.95s`,
  `best recent kind: write_agent_readme · recent rate 86% (5/5)`,
  `worst recent kind: fix_risk_words · recent rate 67% (1/1)`,
  `best recent scope: write_agent_readme [.agent/README.md] · recent rate 86% (5/5)`,
  `worst recent scope: fix_risk_words [skills] · recent rate 67% (1/1)`,
  `slowest recent kind: write_source_report · recent avg 5.95s`,
  `confidence: 97% (117 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (117 history entries, 0 blocked) and 55/57 checks ok (failed:
  `skills_check`, `duplicate_skills`). The kinds list starts with
  `write_agent_readme` (38 tries) and `write_overview_report` (35 tries);
  `write_overview_report` shows avg 0.54s and recent avg 0.54s.
- Real filter run: `find_skill.py --exclude-source community
  --exclude-author alice --counts --top 3` reported 15,166 skills (no risk
  13,280, low 961, critical 891, offensive 32, unknown 2; top tags mcp 198,
  seo 140, sql 109), and `list_by_tag.py --exclude-source community
  --exclude-author alice --top 3` reported `Skills without source community
  and without author alice: 15,166` with the same top tags.
- The full test suite ran 243 tests in 37.213s and all passed.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`,
  `.agent/memory.json`, `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-warning-description-lengths.md` for 1.48.0.

## 1.47.0 - 2026-12-31

- Add a new report `.agent/skill-warning-sizes.md` with warning skills by
  SKILL.md size group: the top 20 size groups by warning skill count with
  total skills and warning share. It is written once 100 or more skills
  exist, a skill with warnings has a readable file and skills fall into two
  or more size groups.
- Add the `skill_warning_sizes_report` check and the
  `write_warning_sizes_report` action. The skill scan now counts warning
  skills by size group in `size_warning_counts` and `warning_sized_skills`,
  and keeps them in scan cache v38.
- Improve status: `status` now shows the worst recent action kind by recent
  rate and tries, and the summary exposes `worst_recent_kind`.
- Add repeatable `--exclude-risk` to `find_skill.py` and `list_by_tag.py`;
  skills with any given risk value are skipped.
- The observation snapshot keeps the warning sizes report state.
- Add 5 tests to `tools/test_tools.py` (238 in total).
- Real agent run: wrote `.agent/skill-warning-sizes.md` (16,220 skills:
  15,219 with warnings, 15,219 warning readable files, 5 size groups; top
  groups: `4-16 KB` 8,805/9,533 (92.4%), `1-4 KB` 4,506/4,645 (97.0%),
  `16-64 KB` 1,651/1,707 (96.7%), `under 1 KB` 229/306 (74.8%),
  `64 KB and up` 28/29 (96.6%)), `.agent/overview.md` (16,220 skills and
  39 reports) and `.agent/README.md` with 41 files. Report lines:
  `agent: Write warning sizes report · hit rate 100% (112/112) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (113/113) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (114/114) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (114/114) · 0 blocked`.
  `status` shows `avg action time: 0.34s`, `recent avg action time: 0.34s`,
  `slowest kind: write_source_report · avg 5.95s`,
  `best recent kind: write_agent_readme · recent rate 86% (5/5)`,
  `worst recent kind: fix_risk_words · recent rate 67% (1/1)`,
  `best recent scope: write_agent_readme [.agent/README.md] · recent rate 86% (5/5)`,
  `slowest recent kind: write_source_report · recent avg 5.95s`,
  `confidence: 97% (114 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (114 history entries, 0 blocked) and 54/56 checks ok (failed:
  `skills_check`, `duplicate_skills`). The kinds list starts with
  `write_agent_readme` (37 tries) and `write_overview_report` (34 tries);
  `write_overview_report` shows avg 0.61s and recent avg 0.55s.
- Real filter run: `find_skill.py --exclude-risk critical --exclude-risk high
  --counts --top 3` reported 14,652 skills (no risk 13,280, low 1,325,
  offensive 36, unknown 11; top tags seo 131, sql 106, tool 104), and
  `list_by_tag.py --exclude-risk critical --exclude-risk high --top 3`
  reported `Skills without risk critical and without risk high: 14,652`.
- The full test suite ran 238 tests in 28.662s and all passed.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`,
  `.agent/memory.json`, `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-warning-sizes.md` for 1.47.0.

## 1.46.0 - 2026-12-31

- Add a new report `.agent/skill-size-risks.md` with high and critical
  risk skills by SKILL.md size group: the top 20 size groups by high or
  critical count with total skills and risk share. It is written once 100
  or more skills exist, a high or critical skill has a readable file and
  skills with high or critical risk fall into two or more size groups.
- Add the `skill_size_risks_report` check and the `write_size_risk_report`
  action. The skill scan now counts high and critical skills by size group
  in `size_risky_counts` and `risky_sized_skills`, and keeps them in scan
  cache v37.
- Improve status: `status` now shows the best recent action scope by
  recent rate and tries, and the summary exposes `best_recent_scope`.
- Add repeatable `--missing` to `find_skill.py` and `list_by_tag.py`;
  skills missing any given field match.
- The observation snapshot keeps the size risks report state.
- Add 5 tests to `tools/test_tools.py` (233 in total).
- Real agent run: wrote `.agent/skill-size-risks.md` (16,220 skills:
  16,220 readable files, 1,568 high or critical skills, 4 size groups with
  high or critical skills; top groups: `4-16 KB` 1,188/9,533 (12.5%),
  `1-4 KB` 253/4,645 (5.4%), `16-64 KB` 126/1,707 (7.4%), `64 KB and up`
  1/29 (3.4%)), `.agent/overview.md` (16,220 skills and 38 reports) and
  `.agent/README.md` with 40 files. Report lines:
  `agent: Write size risk report · hit rate 100% (109/109) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (110/110) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (111/111) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (111/111) · 0 blocked`.
  `status` shows `avg action time: 0.34s`, `recent avg action time: 0.34s`,
  `slowest kind: write_source_report · avg 5.95s`,
  `best recent kind: write_agent_readme · recent rate 86% (5/5)`,
  `best recent scope: write_agent_readme [.agent/README.md] · recent rate 86% (5/5)`,
  `slowest recent kind: write_source_report · recent avg 5.95s`,
  `confidence: 97% (111 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (111 history entries, 0 blocked) and 53/55 checks ok (failed:
  `skills_check`, `duplicate_skills`). The kinds list starts with
  `write_agent_readme` (36 tries) and `write_overview_report` (33 tries);
  `write_overview_report` shows avg 0.72s and recent avg 0.57s.
- The full test suite ran 233 tests in 35.419s and all passed.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`,
  `.agent/memory.json`, `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-size-risks.md` for 1.46.0.

## 1.45.0 - 2026-12-31

- Add a new report `.agent/skill-clean-description-lengths.md` with clean
  skills by description length group: the top 20 description length groups
  by clean skill count with total skills and clean share. It is written once
  100 or more skills exist, a clean skill has a description and skills fall
  into two or more description length groups.
- Add the `skill_clean_description_lengths_report` check and the
  `write_clean_description_lengths_report` action. The skill scan now counts
  clean skills by description length group in
  `description_length_clean_counts` and `clean_described_skills`, and keeps
  them in scan cache v36.
- Improve status: `status` now shows the slowest recent action kind by
  recent average time, and the summary exposes `slowest_recent_kind`.
- Add repeatable `--source` and `--author` to `find_skill.py` and
  `list_by_tag.py`; skills with any given source or author match.
- The observation snapshot keeps the clean description lengths report state.
- Add 5 tests to `tools/test_tools.py` (228 in total).
- Real agent run: wrote `.agent/skill-clean-description-lengths.md`
  (16,220 skills: 728 clean, 728 clean with descriptions, 4 description
  length groups; top groups: `80-159 chars` 393/4,100 (9.6%), `160+ chars`
  302/11,056 (2.7%), `30-79 chars` 33/768 (4.3%), `Under 30 chars` 0/22
  (0.0%)), `.agent/overview.md` (16,220 skills and 37 reports) and
  `.agent/README.md` with 39 files. Report lines:
  `agent: Write clean description lengths report · hit rate 100% (106/106) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (107/107) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (108/108) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (108/108) · 0 blocked`.
  `status` shows `avg action time: 0.34s`, `recent avg action time: 0.34s`,
  `slowest kind: write_source_report · avg 5.95s`,
  `best recent kind: write_agent_readme · recent rate 86% (5/5)`,
  `slowest recent kind: write_source_report · recent avg 5.95s`,
  `confidence: 96% (108 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (108 history entries, 0 blocked) and 52/54 checks ok (failed:
  `skills_check`, `duplicate_skills`). The kinds list starts with
  `write_agent_readme` (35 tries) and `write_overview_report` (32 tries);
  `write_overview_report` shows avg 0.51s and recent avg 0.54s.
- The full test suite ran 228 tests in 27.900s and all passed.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`,
  `.agent/memory.json`, `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-clean-description-lengths.md` for 1.45.0.

## 1.44.0 - 2026-12-31

- Add a new report `.agent/skill-clean-sizes.md` with clean skills by
  SKILL.md size group: the top 20 size groups by clean skill count with
  total skills and clean share. It is written once 100 or more skills
  exist, a clean skill has a readable file and skills fall into two or
  more size groups.
- Add the `skill_clean_sizes_report` check and the
  `write_clean_sizes_report` action. The skill scan now counts clean
  skills by size group in `size_clean_counts` and `clean_sized_skills`,
  and keeps them in scan cache v35.
- Improve status: `status` now shows the best recent action kind by
  recent rate and tries, and the summary exposes `best_recent_kind`.
- Add repeatable `--risk` to `find_skill.py` and `list_by_tag.py`;
  skills with any given risk value match.
- The observation snapshot keeps the clean sizes report state.
- Add 5 tests to `tools/test_tools.py` (223 in total).
- Real agent run: wrote `.agent/skill-clean-sizes.md` (16,220 skills:
  728 clean, 728 clean readable files, 5 size groups; top groups:
  `4-16 KB` 604/9,533 (6.3%), `1-4 KB` 68/4,645 (1.5%), `16-64 KB`
  55/1,707 (3.2%), `64 KB and up` 1/29 (3.4%), `under 1 KB` 0/306
  (0.0%)), `.agent/overview.md` (16,220 skills and 36 reports) and
  `.agent/README.md` with 38 files. Report lines:
  `agent: Write clean sizes report · hit rate 100% (103/103) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (104/104) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (105/105) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (105/105) · 0 blocked`.
  `status` shows `avg action time: 0.34s`, `recent avg action time: 0.34s`,
  `slowest kind: write_source_report · avg 5.95s`,
  `best recent kind: write_agent_readme · recent rate 86% (5/5)`,
  `confidence: 96% (105 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (105 history entries, 0 blocked) and 51/53 checks ok (failed:
  `skills_check`, `duplicate_skills`). The kinds list starts with
  `write_agent_readme` (34 tries) and `write_overview_report` (31 tries);
  `write_overview_report` shows avg 0.58s and recent avg 0.66s.
- The full test suite ran 223 tests in 37.155s and all passed.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`,
  `.agent/memory.json`, `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-clean-sizes.md` for 1.44.0.

## 1.43.0 - 2026-12-31

- Add a new report `.agent/skill-clean-dates.md` with clean skills by date
  month: the top 20 months by clean skill count with total skills and
  clean share. It is written once 100 or more skills exist, a clean skill
  has a date and three or more months have clean skills.
- Add the `skill_clean_dates_report` check and the
  `write_clean_dates_report` action. The skill scan now counts clean
  skills by date month in `date_clean_counts` and `clean_dated_skills`,
  and keeps them in scan cache v34.
- Improve learning: scope rate blending now uses evidence-weighted tries,
  so no-op wins count half there too.
- Add repeatable `--exclude-tag` and `--exclude-tool` to
  `list_by_tag.py`; skills with any given tag or tool are skipped.
- The observation snapshot keeps the clean dates report state.
- Add 4 tests to `tools/test_tools.py` (218 in total).
- Real agent run: wrote `.agent/skill-clean-dates.md` (16,220 skills:
  728 clean, 728 clean with dates, 11 months with clean skills; top months:
  `2026-10` 244/277 (88.1%), `2026-07` 79/253 (31.2%), `2026-09` 75/386
  (19.4%), `2026-03` 72/243 (29.6%), `2026-06` 64/172 (37.2%),
  `2026-12` 56/637 (8.8%), `2026-04` 45/88 (51.1%), `2026-08` 39/102
  (38.2%), `2026-05` 31/47 (66.0%), `2026-11` 22/208 (10.6%),
  `2025-03` 1/1 (100.0%)), `.agent/overview.md` (16,220 skills and 35
  reports) and `.agent/README.md` with 37 files. Report lines:
  `agent: Write clean dates report · hit rate 100% (100/100) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (101/101) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (102/102) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (102/102) · 0 blocked`.
  `status` shows `avg action time: 0.34s`, `recent avg action time: 0.34s`,
  `slowest kind: write_source_report · avg 5.95s`,
  `confidence: 96% (102 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (102 history entries, 0 blocked) and 50/52 checks ok (failed:
  `skills_check`, `duplicate_skills`). The kinds list starts with
  `write_agent_readme` (33 tries) and `write_overview_report` (30 tries);
  `write_overview_report` shows avg 0.60s and recent avg 0.70s.
- The full test suite ran 218 tests in 24.654s and all passed.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`,
  `.agent/memory.json`, `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-clean-dates.md` for 1.43.0.

## 1.42.0 - 2026-12-31

- Add a new report `.agent/skill-clean-tag-pairs.md` with tag pairs that
  appear together in a clean skill: the top 20 tag pairs by clean skill
  count with share of clean tagged skills. It is written once 100 or more
  skills exist, a clean skill has tags and three or more clean tag pairs
  exist.
- Add the `skill_clean_tag_pairs_report` check and the
  `write_clean_tag_pairs_report` action. The skill scan now counts clean
  tag pairs in `tag_pair_clean_counts` (top 50 pairs) and
  `tag_pair_clean_total`, and keeps them in scan cache v33.
- Improve learning: a no-op win now counts half toward time-weighted tries
  in confidence and exploration, matching its half credit in the learned
  rate.
- Add repeatable `--exclude-tag` and `--exclude-tool` to
  `find_skill.py`; skills with any given tag or tool are skipped.
- The observation snapshot keeps the clean tag pairs report state.
- Add 4 tests to `tools/test_tools.py` (214 in total).
- Real agent run: wrote `.agent/skill-clean-tag-pairs.md` (16,220 skills:
  728 clean, 728 clean with tags, 7,310 clean tag pairs; top pairs:
  `seo + tool` 103 (14.1%), `mcp + paid-api` 25 (3.4%),
  `beatra + mcp` 23 (3.2%), `beatra + paid-api` 23 (3.2%),
  `frontend + ui` 16 (2.2%),
  `multi-platform + real-time-communication` 14 (1.9%),
  `multi-platform + sdk-integration` 14 (1.9%),
  `multi-platform + trtc` 14 (1.9%),
  `real-time-communication + sdk-integration` 14 (1.9%),
  `real-time-communication + trtc` 14 (1.9%)), `.agent/overview.md`
  (16,220 skills and 34 reports) and `.agent/README.md` with 36 files.
  Report lines:
  `agent: Write clean tag pairs report · hit rate 100% (97/97) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (98/98) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (99/99) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (99/99) · 0 blocked`.
  `status` shows `avg action time: 0.34s`, `recent avg action time: 0.34s`,
  `slowest kind: write_source_report · avg 5.95s`,
  `confidence: 96% (99 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (99 history entries, 0 blocked) and 49/51 checks ok (failed:
  `skills_check`, `duplicate_skills`). The kinds list starts with
  `write_agent_readme` (32 tries) and `write_overview_report` (29 tries);
  `write_overview_report` shows avg 0.61s and recent avg 0.84s.
- The full test suite ran 214 tests in 36.028s and all passed.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`,
  `.agent/memory.json`, `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-clean-tag-pairs.md` for 1.42.0.

## 1.41.0 - 2026-12-31

- Add a new report `.agent/skill-clean-tool-pairs.md` with tool pairs that
  appear together in a clean skill: the top 20 tool pairs by clean skill
  count with share of clean tooled skills. It is written once 100 or more
  skills exist, a clean skill has tools and three or more clean tool pairs
  exist.
- Add the `skill_clean_tool_pairs_report` check and the
  `write_clean_tool_pairs_report` action. The skill scan now counts clean
  tool pairs in `tool_pair_clean_counts` (top 50 pairs) and
  `tool_pair_clean_total`, and keeps them in scan cache v32.
- Improve status: `status` now shows the recent average action time for
  each kind and scope, using the last 10 changed wins and skipping failed
  runs and no-op wins.
- Add repeatable `--tool` to `list_by_tag.py`; all given tools must
  match.
- The observation snapshot keeps the clean tool pairs report state.
- Add 4 tests to `tools/test_tools.py` (210 in total).
- Real agent run: wrote `.agent/skill-clean-tool-pairs.md` (16,220 skills:
  728 clean, 728 clean with tools, 128 clean tool pairs; top pairs:
  `claude + cursor` 409 (56.2%), `cursor + gemini` 372 (51.1%),
  `claude + gemini` 369 (50.7%), `claude + codex` 345 (47.4%),
  `codex + cursor` 301 (41.3%), `codex + gemini` 264 (36.3%),
  `claude-code + cursor` 110 (15.1%), `antigravity + cursor` 99 (13.6%),
  `codex-cli + cursor` 98 (13.5%), `claude-code + codex-cli` 95 (13.0%)),
  `.agent/overview.md` (16,220 skills and 33 reports) and
  `.agent/README.md` with 35 files. Report lines:
  `agent: Write clean tool pairs report · hit rate 100% (94/94) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (95/95) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (96/96) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (96/96) · 0 blocked`.
  `status` shows `avg action time: 0.34s`, `recent avg action time: 0.34s`,
  `slowest kind: write_source_report · avg 5.95s`,
  `confidence: 96% (96 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (96 history entries, 0 blocked) and 48/50 checks ok (failed:
  `skills_check`, `duplicate_skills`). The kinds list starts with
  `write_agent_readme` (31 tries) and `write_overview_report` (28 tries),
  and shows per-kind recent averages such as `write_overview_report` avg
  0.62s and recent avg 0.84s.
- The full test suite ran 210 tests in 26.483s and all passed.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`,
  `.agent/memory.json`, `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-clean-tool-pairs.md` for 1.41.0.

## 1.40.0 - 2026-12-31

- Add a new report `.agent/skill-clean-authors.md` with clean skills by
  author: the top 20 authors by clean skill count with total skills and
  clean share. It is written once 100 or more skills exist, a skill has a
  clean author and ten or more authors have clean skills.
- Add the `skill_clean_authors_report` check and the
  `write_clean_authors_report` action. The skill scan now counts clean
  skills by author in `author_clean_counts` and `clean_authored_skills`,
  and keeps them in scan cache v31.
- Improve learning and status: `status` now lists kinds and scopes by
  tries from most to fewest, then name. The average action time for a
  window with one run now returns the exact value.
- Add repeatable `--tool` to `find_skill.py`; all given tools must
  match.
- The observation snapshot keeps the clean authors report state.
- Add 4 tests to `tools/test_tools.py` (206 in total).
- Real agent run: wrote `.agent/skill-clean-authors.md` (16,220 skills:
  728 clean, 724 clean with authors, 340 authors with clean skills; top
  authors: `WHOISABHISHEKADHIKARI` 108/217 (49.8%), `renat` 47/47
  (100.0%), `davidondrej` 24/24 (100.0%), `beatra-ai` 23/23 (100.0%),
  `Tencent RTC Team` 14/14 (100.0%), `ShianMike` 13/97 (13.4%),
  `xi-kari` 12/12 (100.0%), `Simon-He95` 11/11 (100.0%),
  `target1m` 10/10 (100.0%), `Leonxlnx` 8/9 (88.9%)),
  `.agent/overview.md` (16,220 skills and 32 reports) and
  `.agent/README.md` with 34 files. Report lines:
  `agent: Write clean authors report · hit rate 100% (91/91) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (92/92) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (93/93) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (93/93) · 0 blocked`.
  `status` shows `avg action time: 0.34s`, `recent avg action time: 0.24s`,
  `slowest kind: write_source_report · avg 5.95s`,
  `confidence: 96% (93 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (93 history entries, 0 blocked) and 47/49 checks ok (failed:
  `skills_check`, `duplicate_skills`). The kinds list starts with
  `write_agent_readme` (30 tries), `write_overview_report` (27 tries),
  the 2-try kinds, then the 1-try kinds by name.
- The full test suite ran 206 tests in 24.189s and all passed.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`,
  `.agent/memory.json`, `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-clean-authors.md` for 1.40.0.

## 1.39.0 - 2026-12-31

- Add a new report `.agent/skill-tool-pairs.md` with tool pairs that appear
  together in one skill: the top 20 tool pairs by skill count with share of
  tooled skills. It is written once 100 or more skills exist, a skill has
  tools and three or more tool pairs exist.
- Add the `skill_tool_pairs_report` check and the
  `write_tool_pairs_report` action. The skill scan now counts tool pairs in
  `tool_pair_counts` (top 50 pairs) and `tool_pair_total`, and keeps them
  in scan cache v30.
- Improve learning and status: repeated failure blocks now double the
  cooldown after each new failure up to 7 days, and `status` shows the
  slowest action kind by average time.
- Add repeatable `--tag` to `find_skill.py`; all given tags must match.
- The observation snapshot keeps the tool pairs report state.
- Add 5 tests to `tools/test_tools.py` (202 in total).
- Real agent run: wrote `.agent/skill-tool-pairs.md` (16,220 skills: 759
  with tools, 176 tool pairs; top pairs: `claude + cursor` 411 (54.2%),
  `cursor + gemini` 374 (49.3%), `claude + gemini` 371 (48.9%),
  `claude + codex` 346 (45.6%), `codex + cursor` 302 (39.8%),
  `codex + gemini` 265 (34.9%), `claude-code + cursor` 110 (14.5%),
  `antigravity + cursor` 99 (13.0%)), `.agent/overview.md` (16,220 skills
  and 31 reports) and `.agent/README.md` with 33 files. Report lines:
  `agent: Write tool pairs report · hit rate 100% (88/88) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (89/89) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (90/90) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (90/90) · 0 blocked`.
  `status` shows `avg action time: 0.34s`, `recent avg action time: 0.28s`,
  `slowest kind: write_source_report · avg 5.95s`,
  `confidence: 96% (90 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (90 history entries, 0 blocked) and 46/48 checks ok (failed:
  `skills_check`, `duplicate_skills`).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`,
  `.agent/memory.json`, `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-tool-pairs.md` for 1.39.0.

## 1.38.0 - 2026-12-31

- Add a new report `.agent/skill-clean-tools.md` with clean skills by tool:
  the top 20 tools by clean skill count with total skills and clean share.
  It is written once 100 or more skills exist and ten or more tools have
  clean skills.
- Add the `skill_clean_tools_report` check and the
  `write_clean_tools_report` action. The skill scan now counts clean
  skills by tool in `tool_clean_counts` and `clean_tooled_skills`, and
  keeps them in scan cache v29.
- Improve learning and status: the average action time now skips failed
  runs and no-op wins, and `status` shows the recent average action time
  for the last 10 changed wins.
- Add `--clean` to `find_skill.py` and `list_by_tag.py` to show only
  skills with no errors and no warnings.
- The observation snapshot keeps the clean tools report state.
- Add 4 tests to `tools/test_tools.py` (197 in total).
- Real agent run: wrote `.agent/skill-clean-tools.md` (16,220 skills:
  728 clean, 728 clean with tools, 42 tools with clean skills; top tools:
  `cursor` 512 (99.6%), `claude` 487 (99.6%), `codex` 474 (99.8%),
  `gemini` 378 (99.5%), `claude-code` 112 (100.0%), `antigravity` 106
  (100.0%), `codex-cli` 99 (100.0%), `gemini-cli` 72 (100.0%)),
  `.agent/overview.md` (16,220 skills and 30 reports) and
  `.agent/README.md` with 32 files. Report lines:
  `agent: Write clean tools report · hit rate 100% (85/85) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (86/86) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (87/87) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (87/87) · 0 blocked`.
  `status` shows `avg action time: 0.34s`, `recent avg action time: 0.44s`,
  `confidence: 96% (87 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (87 history entries, 0 blocked) and 45/47 checks ok (failed:
  `skills_check`, `duplicate_skills`).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`,
  `.agent/memory.json`, `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-clean-tools.md` for 1.38.0.

## 1.37.0 - 2026-12-31

- Add a new report `.agent/skill-clean-tags.md` with clean skills by tag:
  the top 20 tags by clean skill count with total skills and clean share.
  It is written once 100 or more skills exist and ten or more tags have
  clean skills.
- Add the `skill_clean_tags_report` check and the
  `write_clean_tags_report` action. The skill scan now counts clean skills
  by tag in `tag_clean_counts` and `clean_tagged_skills`, and keeps them
  in scan cache v28.
- Improve learning: the average action time now skips failed runs, and the
  near-tie rank uses one time snapshot for all time checks.
- Add `--sort clean` to `find_skill.py` and `list_by_tag.py` to list
  skills with the fewest errors and warnings first, then by risk and folder.
- The observation snapshot keeps the clean tags report state.
- Add 4 tests to `tools/test_tools.py` (193 in total).
- Real agent run: wrote `.agent/skill-clean-tags.md` (16,220 skills:
  728 clean, 728 clean with tags, 1,638 tags with clean skills; top tags:
  `mcp` 137 (54.8%), `seo` 119 (82.6%), `tool` 104 (100.0%),
  `paid-api` 27 (100.0%), `frontend` 25 (43.1%), `api` 25 (55.6%),
  `ui` 25 (75.8%), `image-generation` 25 (92.6%)),
  `.agent/overview.md` (16,220 skills and 29 reports) and
  `.agent/README.md` with 31 files. Report lines:
  `agent: Write clean tags report · hit rate 100% (82/82) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (83/83) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (84/84) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (84/84) · 0 blocked`.
  `status` shows `avg action time: 0.34s`, `confidence: 95% (84 tries)`,
  `explore confidence: 75% (12.0 weighted tries)`, `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (84 history entries, 0 blocked) and 44/46 checks ok (failed:
  `skills_check`, `duplicate_skills`).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`,
  `.agent/memory.json`, `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-clean-tags.md` for 1.37.0.

## 1.36.0 - 2026-12-31

- Add a new report `.agent/skill-tag-pairs.md` with tag pairs that appear
  together in one skill: the top 20 pairs by skill count with share of
  tagged skills. It is written once 100 or more skills exist, a skill has
  tags and three or more tag pairs exist.
- Add the `skill_tag_pairs_report` check and the `write_tag_pairs_report`
  action. The skill scan now counts tag pairs in `tag_pair_counts` and
  `tag_pair_total`, keeps the top 50 pairs, and keeps them in scan cache
  v27.
- Improve learning: when the recent raw win rate drops below the overall
  hit rate, the near-tie explore margin widens by up to 0.01. `status`
  shows the trend part when it is active.
- Add `--sort errors` to `find_skill.py` and `list_by_tag.py` to list
  skills with the most errors first, then by risk and folder.
- The observation snapshot keeps the tag pairs report state.
- Add 4 tests to `tools/test_tools.py` (189 in total).
- Real agent run: wrote `.agent/skill-tag-pairs.md` (16,220 skills:
  1,702 with tags, 19,780 tag pairs; top pairs: `seo + tool` 103
  (6.1%), `csv + notion` 100 (5.9%), `csv + sme` 100 (5.9%),
  `csv + sql` 100 (5.9%), `sme + sql` 100 (5.9%), `notion + sme` 99
  (5.8%), `notion + sql` 99 (5.8%), `database + sql` 91 (5.3%)),
  `.agent/overview.md` (16,220 skills and 28 reports) and
  `.agent/README.md` with 30 files. Report lines:
  `agent: Write tag pairs report · hit rate 100% (79/79) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (80/80) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (81/81) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (81/81) · 0 blocked`.
  `status` shows `last run: 2026-12-31T23:57:39Z`, `avg action time: 0.34s`,
  `confidence: 95% (81 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (81 history entries, 0 blocked) and 43/45 checks ok (failed:
  `skills_check`, `duplicate_skills`).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-tag-pairs.md` for 1.36.0.

## 1.35.0 - 2026-12-31

- Add a new report `.agent/skill-clean-sources.md` with clean skills by
  source: the top 20 sources by clean skill count with total skills and
  clean share. It is written once 100 or more skills exist and at least
  one clean skill has a source.
- Add the `skill_clean_sources_report` check and the
  `write_clean_sources_report` action. The skill scan now counts clean
  skills by source in `source_clean_counts` and `clean_sourced_skills`,
  and keeps them in scan cache v26.
- Add a recent trend line to `status` and the memory summary: the recent
  win rate minus the overall hit rate, for example `trend: -8% (recent 67%
  vs overall 75%)`.
- Add `--sort warnings` to `find_skill.py` and `list_by_tag.py` to list
  skills with the most warnings first, then by risk and folder.
- The observation snapshot keeps the clean sources report state.
- Add 4 tests to `tools/test_tools.py` (185 in total).
- Real agent run: wrote `.agent/skill-clean-sources.md` (16,220 skills:
  728 clean, 728 clean with a source, 150 sources with clean skills; top
  sources: `community` 349 of 1,054 (33.1%), `self` 210 of 743 (28.3%),
  `official` 15 of 17 (88.2%), then sources with 5 of 5 and 2 of 2 clean
  skills at 100.0%), `.agent/overview.md` (16,220 skills and 27 reports)
  and `.agent/README.md` with 29 files. Report lines:
  `agent: Write clean sources report · hit rate 100% (76/76) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (77/77) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (78/78) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (78/78) · 0 blocked`.
  `status` shows `last run: 2026-12-31T23:42:26Z`, `avg action time: 0.34s`,
  `confidence: 95% (78 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW`,
  `trend: -8% (recent 92% vs overall 100%)` with memory clean
  (78 history entries, 0 blocked) and 42/44 checks ok (failed:
  `skills_check`, `duplicate_skills`).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-clean-sources.md` for 1.35.0.

## 1.34.0 - 2026-12-31

- Add a new report `.agent/skill-warning-pairs.md` with warning pairs that
  appear together in one skill: the top 20 pairs by skill count with share
  of warning skills. It is written once 100 or more skills exist, a skill
  has warnings and three or more warning pairs exist.
- Add the `skill_warning_pairs_report` check and the
  `write_warning_pairs_report` action. The skill scan now counts warning
  pairs in `warning_pair_counts` and keeps them in scan cache v25.
- Improve learning: on a near tie, after failures, tries, learned rate and
  average action time, the agent now prefers the scope with the older last
  attempt from history, so work rotates across scopes.
- Add `--sort author`, `--sort source` and `--sort tool` to
  `find_skill.py` and `list_by_tag.py`. Empty values go last.
- The observation snapshot keeps the warning pairs report state.
- Add 4 tests to `tools/test_tools.py` (181 in total).
- Real agent run: wrote `.agent/skill-warning-pairs.md` (16,220 skills:
  15,219 with warnings, 7 warning pairs; top pairs:
  `missing tags + missing tools` 14,212 (93.4%),
  `missing date_added + missing risk` 13,009 (85.5%),
  `missing date_added + missing tools` 13,006 (85.5%),
  `missing risk + missing tools` 12,981 (85.3%),
  `missing date_added + missing tags` 12,696 (83.4%),
  `missing risk + missing tags` 12,673 (83.3%),
  `tags list is empty + tools list is empty` 6 (0.0%)),
  `.agent/overview.md` (16,220 skills and 26 reports) and `.agent/README.md`
  with 28 files. Report lines:
  `agent: Write warning pairs report · hit rate 100% (73/73) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (74/74) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (75/75) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (75/75) · 0 blocked`.
  `status` shows `last run: 2026-12-31T23:12:44Z`, `avg action time: 0.34s`,
  `confidence: 95% (75 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW` with memory
  clean (75 history entries, 0 blocked) and 41/43 checks ok (failed:
  `skills_check`, `duplicate_skills`).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-warning-pairs.md` for 1.34.0.

## 1.33.0 - 2026-12-31

- Add a new report `.agent/skill-risk-warnings.md` with warning counts by
  skill risk level: each risk level with warning skills, total skills and
  warning share. It is written once 100 or more skills exist and at least
  one skill has warnings.
- Add the `skill_risk_warnings_report` check and the
  `write_risk_warnings_report` action. The skill scan now counts warning
  skills by risk level in `risk_warning_counts` and keeps it in scan cache
  v24.
- Improve status: `status` now shows the recent outcome letters for the
  overall last 10 outcomes (for example `outcomes WWWWWWWWWW`), next to the
  recent wins and rate. The status summary also reports `recent_outcomes`.
- Add `--json` to `check_skills.py`, so scripts can read the check summary
  as JSON with counts, errors, warnings, fixes and kind maps.
- The observation snapshot keeps the risk warnings report state.
- Add 4 tests to `tools/test_tools.py` (177 in total).
- Real agent run: wrote `.agent/skill-risk-warnings.md` (16,220 skills:
  15,219 with warnings, 5 risk levels; `critical` 1,222 of 1,568 (77.9%),
  `low` 943 of 1,325 (71.2%), `missing` 13,009 of 13,009 (100.0%),
  `invalid` 45 of 47 (95.7%), `no front matter` 0 of 271 (0.0%)),
  `.agent/overview.md` (16,220 skills and 25 reports) and `.agent/README.md`
  with 27 files. Report lines:
  `agent: Write risk warnings report · hit rate 100% (70/70) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (71/71) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (72/72) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (72/72) · 0 blocked`.
  `status` shows `last run: 2026-12-31T23:02:22Z`, `avg action time: 0.34s`,
  `confidence: 95% (72 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`,
  `recent: 10/10 wins · rate 92% (last 10) · outcomes WWWWWWWWWW` with memory
  clean (72 history entries, 0 blocked) and 40/42 checks ok (failed:
  `skills_check`, `duplicate_skills`).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-risk-warnings.md` for 1.33.0.

## 1.32.0 - 2026-12-31

- Add a new report `.agent/skill-warning-dates.md` with warning counts by
  skill date month: the top 20 months by warning skill count with total
  skills and warning share. It is written once three or more months have a
  skill with warnings.
- Add the `skill_warning_dates_report` check and the
  `write_warning_dates_report` action. The skill scan now counts warning
  skills by date month in `date_warning_counts` and `warning_dated_skills`
  and keeps them in scan cache v23.
- Improve status: `status` now shows the last run time and the overall
  average action time (for example `last run: 2026-12-31T22:45:55Z` and
  `avg action time: 0.33s`). The status summary also reports `last_ts` and
  `avg_seconds`.
- Add `--missing FIELD` to `list_by_tag.py`, so tag counts and tag skill
  lists can filter by a missing field. It works with `--json` and `--top`.
- The observation snapshot keeps the warning dates report state.
- Add 4 tests to `tools/test_tools.py` (173 in total).
- Real agent run: wrote `.agent/skill-warning-dates.md` (16,220 skills:
  2,915 with dates, 15,219 with warnings, 2,185 with dates, 12 months
  with warning skills; top months: `2026-12` 581 of 637 (91.2%), `2026-02`
  493 of 493 (100.0%), `2026-09` 311 of 386 (80.6%), `2026-11` 186 of 208
  (89.4%), `2026-07` 174 of 253 (68.8%); top 20 months listed),
  `.agent/overview.md` (16,220 skills and 24 reports) and `.agent/README.md`
  with 26 files. Report lines:
  `agent: Write warning dates report · hit rate 100% (67/67) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (68/68) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (69/69) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (69/69) · 0 blocked`.
  `status` shows `last run: 2026-12-31T22:53:22Z`, `avg action time: 0.34s`,
  `confidence: 95% (69 tries)`, `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`, recent
  confidence with weighted tries for each kind and scope with memory clean
  (69 history entries, 0 blocked) and 39/41 checks ok (failed:
  `skills_check`, `duplicate_skills`).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-warning-dates.md` for 1.32.0.

## 1.31.0 - 2026-12-31

- Add a new report `.agent/skill-date-risks.md` with high and critical risk
  counts by skill date month: the top 20 months by high or critical count
  with total skills and risk share. It is written once three or more months
  have a high or critical skill.
- Add the `skill_date_risks_report` check and the `write_date_risk_report`
  action. The skill scan now counts high and critical skills by date month
  in `date_risky_counts` and `risky_dated_skills` and keeps them in scan
  cache v22.
- Improve status: `status` now shows the explore margin breakdown, with the
  base margin and the uncertainty bonus (for example
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`). The status
  summary also reports `explore_margin_base` and `explore_margin_uncertainty`.
- Add `--missing FIELD` to `find_skill.py`, so you can find skills without
  tags, tools, source, author, date or risk. It works with search words,
  filters, `--json` and `--counts`.
- The observation snapshot keeps the date risks report state.
- Add 4 tests to `tools/test_tools.py` (169 in total).
- Real agent run: wrote `.agent/skill-date-risks.md` (16,220 skills:
  2,915 with dates, 1,568 high or critical skills, 1,568 with dates, 13
  months with high or critical skills; top months: `2026-02` 355 of 493
  (72.0%), `2026-12` 331 of 637 (52.0%), `2026-07` 216 of 253 (85.4%),
  `2026-09` 196 of 386 (50.8%), `2026-03` 137 of 243 (56.4%); top 20
  months listed), `.agent/overview.md` (16,220 skills and 23 reports) and
  `.agent/README.md` with 25 files. Report lines:
  `agent: Write date risk report · hit rate 100% (64/64) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (65/65) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (66/66) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (66/66) · 0 blocked`.
  `status` shows `confidence: 94% (66 tries)`,
  `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250 (base 0.0200 + uncertainty 0.0050)`, recent
  confidence with weighted tries for each kind and scope with memory clean
  (66 history entries, 0 blocked) and 38/40 checks ok (failed:
  `skills_check`, `duplicate_skills`).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-date-risks.md` for 1.31.0.

## 1.30.0 - 2026-12-31

- Add a new report `.agent/skill-warning-authors.md` with warning counts by
  skill author: the top 20 authors by warning skill count with total skills
  and warning share. It is written once ten or more authors have a skill
  with warnings.
- Add the `skill_warning_authors_report` check and the
  `write_warning_authors_report` action. The skill scan now counts warning
  skills by author in `author_warning_counts` and `warning_authored_skills`
  and keeps them in scan cache v21.
- Improve status: `status` now shows the weighted tries next to the recent
  confidence for each kind and scope (for example
  `recent confidence 50% (4.0 weighted tries)`), so the recent confidence
  is easy to read.
- Add `--author` to `list_by_tag.py`, so tag counts and tag skill lists
  can filter by author too.
- The observation snapshot keeps the warning authors report state.
- Add 4 tests to `tools/test_tools.py` (165 in total).
- Real agent run: wrote `.agent/skill-warning-authors.md` (16,220 skills:
  1,742 with an author, 15,219 with warnings, 1,016 with an author, 268
  authors with warnings; top authors: `WHOISABHISHEKADHIKARI` 109 of 217,
  `Koushik-Katkam` 100 of 100, `ShianMike` 84 of 97, `mahipal` 84 of 84,
  `ssrjkk` 43 of 43; top 20 authors listed), `.agent/overview.md` (16,220
  skills and 22 reports) and `.agent/README.md` with 24 files. Report
  lines: `agent: Write warning authors report · hit rate 100% (61/61) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (62/62) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (63/63) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (63/63) · 0 blocked`.
  `status` shows `confidence: 94% (63 tries)`,
  `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250`, recent confidence with weighted tries for each
  kind and scope (for example `recent confidence 75% (12.0 weighted tries)`)
  with memory clean (63 history entries, 0 blocked) and 37/39 checks ok
  (failed: `skills_check`, `duplicate_skills`).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-warning-authors.md` for 1.30.0.

## 1.29.0 - 2026-12-31

- Add a new report `.agent/skill-warning-sources.md` with warning counts by
  skill source: the top 20 sources by warning skill count with total skills
  and warning share. It is written once ten or more sources have a skill
  with warnings.
- Add the `skill_warning_sources_report` check and the
  `write_warning_sources_report` action. The skill scan now counts warning
  skills by source in `source_warning_counts` and `warning_sourced_skills`
  and keeps them in scan cache v20.
- Improve status: `status` now shows the recent wins and tries next to the
  recent win rate for each kind and scope (for example
  `recent rate 60% (2/3)`), so the smoothed rate is easy to read.
- Add `--sort` to `list_by_tag.py` with `relevance`, `name`, `risk` and
  `date` modes, so tag skill lists can order results by name, risk or
  newest date.
- The observation snapshot keeps the warning sources report state.
- Add 3 tests to `tools/test_tools.py` (161 in total).
- Real agent run: wrote `.agent/skill-warning-sources.md` (16,220 skills:
  2,972 with a source, 15,219 with warnings, 2,242 with a source, 625
  sources with warnings; top sources: `community` 704 of 1,054, `self` 533
  of 743, `https://github.com/BagelHole/DevOps-Security-Agent-Skills` 150 of
  150, `vibeship-spawner-skills (Apache 2.0)` 45 of 45,
  `https://github.com/zhaoxuya520/reverse-skill` 41 of 41; top 20 sources
  listed), `.agent/overview.md` (16,220 skills and 21 reports) and
  `.agent/README.md` with 23 files. Report lines:
  `agent: Write warning sources report · hit rate 100% (58/58) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (59/59) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (60/60) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (60/60) · 0 blocked`.
  `status` shows `confidence: 94% (60 tries)`,
  `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250`, recent win rates with wins and tries for each
  kind and scope (for example `recent rate 86% (5/5)`) with memory clean
  (60 history entries, 0 blocked) and 36/38 checks ok (failed:
  `skills_check`, `duplicate_skills`).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-warning-sources.md` for 1.29.0.

## 1.28.0 - 2026-12-31

- Add a new report `.agent/skill-warning-tools.md` with warning counts by
  skill tool: the top 20 tools by warning skill count with total skills and
  warning share. It is written once ten or more tools have a skill with
  warnings.
- Add the `skill_warning_tools_report` check and the
  `write_warning_tools_report` action. The skill scan now counts warning
  skills by tool in `tool_warning_counts` and `warning_tooled_skills` and
  keeps them in scan cache v19.
- Improve status: `status` now shows the average action time for each
  scope too, next to the kind average, so the near-tie time tie-break is
  easy to see.
- Add `--sort` to `find_skill.py` with `relevance`, `name`, `risk` and
  `date` modes, so skill search can order results by name, risk or newest
  date.
- The observation snapshot keeps the warning tools report state.
- Add 4 tests to `tools/test_tools.py` (158 in total).
- Real agent run: wrote `.agent/skill-warning-tools.md` (16,220 skills:
  759 with tools, 15,219 with warnings, 29 with tools, 17 tools with
  warnings; top tools: `read` 28 of 30, `bash` 25 of 26, `glob` 25 of 26,
  `grep` 25 of 26, `write` 22 of 23; top 20 tools listed),
  `.agent/overview.md` (16,220 skills and 20 reports) and
  `.agent/README.md` with 22 files. Report lines:
  `agent: Write warning tools report · hit rate 100% (55/55) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (56/56) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (57/57) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (57/57) · 0 blocked`.
  `status` shows `confidence: 93% (57 tries)`,
  `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250`, recent win rates and average action times for
  each scope (for example `recent W · recent rate 67% · avg 0.34s`) with
  memory clean (57 history entries, 0 blocked) and 35/37 checks ok (failed:
  `skills_check`, `duplicate_skills`).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-warning-tools.md` for 1.28.0.

## 1.27.0 - 2026-12-31

- Add a new report `.agent/skill-tool-risks.md` with high and critical risk
  skills by tool: the top 20 tools by high or critical count with total
  skills and risk share. It is written once ten or more tools have a high or
  critical skill.
- Add the `skill_tool_risks_report` check and the `write_tool_risk_report`
  action. The skill scan now counts high and critical risk skills by tool in
  `tool_risky_counts` and `risky_tooled_skills` and keeps them in scan
  cache v18.
- Improve status: `status` now shows the recent win rate for each kind and
  scope next to the recent outcomes, so the current rate of each action is
  easy to see.
- Add `--source` and `--tool` filters to `list_by_tag.py`, so tag counts
  and tag skill lists can filter by source and tool.
- The observation snapshot keeps the tool risk report state.
- Add 4 tests to `tools/test_tools.py` (154 in total).
- Real agent run: wrote `.agent/skill-tool-risks.md` (16,220 skills:
  759 with tools, 1,568 high or critical skills, 347 with tools, 27 tools
  with high or critical skills; top tools: `cursor` 287 of 514, `claude`
  261 of 489, `codex` 216 of 475, `gemini` 214 of 380, `claude-code` 71
  of 112; top 20 tools listed), `.agent/overview.md` (16,220 skills and 19
  reports) and `.agent/README.md` with 21 files. Report lines:
  `agent: Write tool risk report · hit rate 100% (52/52) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (53/53) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (54/54) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (54/54) · 0 blocked`.
  `status` shows `confidence: 93% (54 tries)`,
  `explore confidence: 75% (12.0 weighted tries)`,
  `explore margin: 0.0250`, recent win rates for each kind and scope (for
  example `recent WWWWW · recent rate 86%`) with memory clean (54 history
  entries, 0 blocked) and 34/36 checks ok (failed: `skills_check`,
  `duplicate_skills`).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-tool-risks.md` for 1.27.0.

## 1.26.0 - 2026-12-31

- Add a new report `.agent/skill-warning-tags.md` with warning counts by
  skill tag: the top 20 tags by warning skill count with total skills and
  warning share. It is written once ten or more tags have a skill with
  warnings.
- Add the `skill_warning_tags_report` check and the
  `write_warning_tags_report` action. The skill scan now counts warning
  skills by tag in `tag_warning_counts` and `warning_tagged_skills` and
  keeps them in scan cache v17.
- Improve status: `status` now shows the no-op win count for each kind
  and scope, so no-op wins that count half in the rate are easy to see.
- Add `--source` and `--tool` filters to `find_skill.py`, so skill
  search can filter by source and tool with text, JSON and counts output.
- The observation snapshot keeps the warning tags report state.
- Add 4 tests to `tools/test_tools.py` (150 in total).
- Real agent run: wrote `.agent/skill-warning-tags.md` (16,220 skills:
  1,702 with tags, 15,219 with warnings, 972 with tags, 2,608 tags with
  warnings; top tags: `mcp` 112 of 250, `sql` 109 of 111, `csv` 107 of
  108; top 20 tags listed), `.agent/overview.md` (16,220 skills and 18
  reports) and `.agent/README.md` with 20 files. Report lines:
  `agent: Write warning tags report · hit rate 100% (49/49) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (50/50) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (51/51) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (51/51) · 0 blocked`.
  `status` shows `confidence: 93% (51 tries)`,
  `explore confidence: 75% (12.0 weighted tries)` and
  `explore margin: 0.0250` with memory clean (51 history entries,
  0 blocked) and 33/35 checks ok (failed: `skills_check`,
  `duplicate_skills`).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-warning-tags.md` for 1.26.0.

## 1.25.0 - 2026-12-31

- Add a new report `.agent/skill-author-risks.md` with high and critical
  risk skills by author: the top 20 authors by high or critical count with
  total skills and risk share. It is written once ten or more authors have a
  high or critical skill.
- Add the `skill_author_risks_report` check and the
  `write_author_risk_report` action. The skill scan now counts high and
  critical risk skills by author in `author_risky_counts` and
  `risky_authored_skills` and keeps them in scan cache v16.
- Improve status: `status` now shows the explore margin next to the
  explore confidence, so the current near-tie gap is easy to see.
- The observation snapshot keeps the author risk report state.
- Add 3 tests to `tools/test_tools.py` (146 in total).
- Real agent run: wrote `.agent/skill-author-risks.md` (16,220 skills:
  1,742 with an author, 1,568 high or critical skills, 660 with an
  author, 339 authors with high or critical skills; top authors:
  `ShianMike` 75 of 97, `renat` 32 of 47, `beatra-ai` 23 of 23; top 20
  authors listed), `.agent/overview.md` (16,220 skills and 17 reports) and
  `.agent/README.md` with 19 files. Report lines:
  `agent: Write author risk report · hit rate 100% (46/46) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (47/47) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (48/48) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (48/48) · 0 blocked`.
  `status` shows `confidence: 92% (48 tries)`,
  `explore confidence: 75% (12.0 weighted tries)` and
  `explore margin: 0.0250` with memory clean (48 history entries,
  0 blocked) and 32/34 checks ok (failed: `skills_check`,
  `duplicate_skills`).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-author-risks.md` for 1.25.0.

## 1.24.0 - 2026-12-31

- Add a new report `.agent/skill-tag-risks.md` with high and critical risk
  skills by tag: the top 20 tags by high or critical count with total skills
  and risk share. It is written once ten or more tags have a high or critical
  skill.
- Add the `skill_tag_risks_report` check and the `write_tag_risk_report`
  action. The skill scan now counts high and critical risk skills by tag in
  `tag_risky_counts` and `risky_tagged_skills` and keeps them in scan
  cache v15.
- Improve status: `status` now shows the recent confidence for each kind
  and scope next to the raw confidence, using the same time-weighted tries
  as exploration, so old outcomes that faded are easy to see.
- The observation snapshot keeps the tag risk report state.
- Add 3 tests to `tools/test_tools.py` (143 in total).
- Real agent run: wrote `.agent/skill-tag-risks.md` (16,220 skills:
  1,702 with tags, 1,568 high or critical skills, 592 with tags, 1,581
  tags with high or critical skills; top tags: `mcp` 160 of 250, `rust`
  45 of 53, `testing` 33 of 59; top 20 tags listed), `.agent/overview.md`
  (16,220 skills and 16 reports) and `.agent/README.md` with 18 files.
  Report lines:
  `agent: Write tag risk report · hit rate 100% (43/43) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (44/44) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (45/45) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (45/45) · 0 blocked`.
  `status` shows `confidence: 92% (45 tries)`,
  `explore confidence: 75% (12.0 weighted tries)` and per-kind recent
  confidence next to raw confidence (for example the `fix_skills_safe`
  scope shows `confidence 20% · recent confidence 33%`) with memory clean
  (45 history entries, 0 blocked) and 31/33 checks ok (failed:
  `skills_check`, `duplicate_skills`).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-tag-risks.md` for 1.24.0.

## 1.23.0 - 2026-12-31

- Add a new report `.agent/skill-warning-skills.md` with warning counts per
  skill: how many skills have no warnings, 1, 2, 3 or 4 or more warnings,
  and the top 20 skills with the most warnings with their warning types.
  It is written once 100 or more skills exist and at least one skill has
  warnings.
- Add the `skill_warning_skills_report` check and the
  `write_warning_skills_report` action. The skill scan now counts warning
  count groups and keeps the top warning skills in scan cache v14.
- Improve status: `status` now shows the explore confidence and the
  time-weighted tries next to the overall confidence, so old outcomes that
  fade from exploration are easy to see.
- The observation snapshot keeps the warning skills report state.
- Add 3 tests to `tools/test_tools.py` (140 in total).
- Real agent run: wrote `.agent/skill-warning-skills.md` (16,220 skills:
  15,219 with warnings, 55,480 warnings total; groups: No warnings 1,001,
  1 warning 635, 2 warnings 1,552, 3 warnings 387, 4 or more warnings
  12,645; top 20 skills with 4 warnings listed), `.agent/overview.md`
  (16,220 skills and 15 reports) and `.agent/README.md` with 17 files.
  Report lines:
  `agent: Write warning skills report · hit rate 100% (40/40) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (41/41) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (42/42) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (42/42) · 0 blocked`.
  `status` shows `confidence: 91% (42 tries)` and
  `explore confidence: 75% (12.0 weighted tries)` with memory clean
  (42 history entries, 0 blocked) and 30/32 checks ok (failed:
  `skills_check`, `duplicate_skills`).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-warning-skills.md` for 1.23.0.

## 1.22.0 - 2026-12-31

- Add a new report `.agent/skill-source-risks.md` with high and critical
  risk skills by source: the top 20 sources by high or critical count with
  total skills and risk share. It is written once 100 or more skills exist
  and at least one skill is high or critical risk.
- Add the `skill_source_risks_report` check and the
  `write_source_risk_report` action. The skill scan now counts high and
  critical risk skills by source and keeps the counts in scan cache v13.
- Sharpen learning: average action time now uses the same recency and time
  weights as the learned rate, so one old slow run no longer slows a scope
  forever.
- The observation snapshot keeps the source risk report state.
- Add 3 tests to `tools/test_tools.py` (137 in total).
- Real agent run: wrote `.agent/skill-source-risks.md` (16,220 skills:
  2,972 with a source, 1,568 high or critical skills, 492 sources with
  high or critical skills; top sources: `community` 677 of 1,054, `self`
  182 of 743 and `https://github.com/BagelHole/DevOps-Security-Agent-Skills`
  134 of 150), `.agent/overview.md` (16,220 skills and 14 reports) and
  `.agent/README.md` with 16 files. Report lines:
  `agent: Write source risk report · hit rate 100% (37/37) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (38/38) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (39/39) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (39/39) · 0 blocked`.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-source-risks.md` for 1.22.0.

## 1.21.0 - 2026-12-31

- Add a new report `.agent/skill-description-lengths.md` with description
  length groups (missing, under 30 chars, 30-79 chars, 80-159 chars and
  160+ chars) and the 20 shortest skill descriptions. It is written once
  200 or more skills exist.
- Add the `skill_description_lengths_report` check and the
  `write_description_length_report` action. The skill scan now counts
  description length groups and keeps the shortest descriptions in scan
  cache v12.
- Sharpen near-tie choices: a scope with fewer active failures wins before
  fewer tries, and the gap widens by up to 0.005 when the top scope has few
  recent tries.
- The observation snapshot keeps the description length report state.
- Add 4 tests to `tools/test_tools.py` (134 in total).
- Real agent run: wrote `.agent/skill-description-lengths.md` (16,220
  skills: 15,946 with a description, 274 missing; length groups: Missing
  274, Under 30 chars 22, 30-79 chars 768, 80-159 chars 4,100, 160+ chars
  11,056; 20 shortest descriptions listed), `.agent/overview.md` (16,220
  skills and 13 reports) and `.agent/README.md` with 15 files. Report lines:
  `agent: Write description length report · hit rate 100% (34/34) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (35/35) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (36/36) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (36/36) · 0 blocked`.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and new
  `.agent/skill-description-lengths.md` for 1.21.0.

## 1.20.0 - 2026-12-31

- Add a new report `.agent/skill-coverage.md` with front matter field
  coverage: how many skills have a name, description, valid risk, valid
  date, source, author, tags and tools, with missing counts and coverage
  percent. It is written once 100 or more skills exist.
- Add the `skill_coverage_report` check and the `write_coverage_report`
  action. The skill scan now counts matching names and descriptions and
  keeps the counts in the scan cache.
- Sharpen near-tie choices: on an equal try count, a scope with a higher
  learned rate now wins before the faster average action time.
- The observation snapshot keeps the coverage report state.
- Add 3 tests to `tools/test_tools.py` (130 in total).
- Real agent run: wrote `.agent/skill-coverage.md` (16,220 skills and
  8 fields: Name 15,949 with 271 missing, Description 15,946 with 274
  missing, Risk 2,893 with 13,327 missing, Date added 2,915 with 13,305
  missing, Source 2,972 with 13,248 missing, Author 1,742 with 14,478
  missing, Tags 1,702 with 14,518 missing and Tools 759 with 15,461
  missing), `.agent/overview.md` (16,220 skills and 12 reports) and
  `.agent/README.md` with 14 files. Report lines:
  `agent: Write coverage report · hit rate 100% (31/31) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (32/32) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (33/33) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (33/33) · 0 blocked`.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and `.agent/skill-coverage.md`
  for 1.20.0.

## 1.19.0 - 2026-12-30

- Add a new report `.agent/skill-sizes.md` with `SKILL.md` file sizes:
  skills by size group (under 1 KB, 1-4 KB, 4-16 KB, 16-64 KB and 64 KB
  and up), the total size and the 20 largest skill files. It is written
  once skills fall into two or more size groups.
- Add the `skill_sizes_report` check and the `write_size_report` action.
  The skill scan now counts file sizes and keeps the counts and largest
  files in the scan cache.
- Sharpen exploration: the near-tie gap widens by up to 0.005 when the top
  action kind has few recent outcomes, so a new or idle kind is compared
  with close alternatives.
- The observation snapshot keeps the size report state.
- Add 3 tests to `tools/test_tools.py` (127 in total).
- Real agent run: wrote `.agent/skill-sizes.md` (16,220 readable files in
  5 size groups, 137,456,672 bytes total; largest skill
  `faceless-youtube-video-creator` at 186,743 bytes), `.agent/overview.md`
  (16,220 skills and 11 reports) and `.agent/README.md` with 13 files.
  Report lines:
  `agent: Write size report · hit rate 100% (28/28) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (29/29) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (30/30) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (30/30) · 0 blocked`.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and `.agent/skill-sizes.md` for
  1.19.0.

## 1.18.0 - 2026-12-30

- Add a new report `.agent/skill-dates.md` with `date_added` usage: how
  many skills have a valid date, missing date, invalid date or no front
  matter, and the counts by year and month. It is written once skills span
  three or more months or two or more years.
- Add the `skill_dates_report` check and the `write_date_report` action.
  The skill scan now counts dates by year and month, keeps the date state
  counts and saves them in the scan cache.
- Sharpen the rules: a failure streak older than 7 days without a new
  failure now expires, so it no longer widens probation or ranks a scope
  below a fresh one. `status` shows the active streak.
- The observation snapshot keeps the date report state.
- Add 3 tests to `tools/test_tools.py` (124 in total).
- Real agent run: wrote `.agent/skill-dates.md` (2,915 dated skills in
  2 years and 13 months, 13,034 missing dates and 271 skills with no front
  matter), `.agent/overview.md` (16,220 skills and 10 reports) and
  `.agent/README.md` with 12 files. Report lines:
  `agent: Write date report · hit rate 100% (25/25) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (26/26) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (27/27) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (27/27) · 0 blocked`.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and `.agent/skill-dates.md` for
  1.18.0.

## 1.17.0 - 2026-12-30

- Add a new report `.agent/skill-sources.md` with source and author usage:
  how many skills have a source or author, how many different sources and
  authors exist and the top 20 of each. It is written once ten or more
  different sources or authors exist.
- Add the `skill_sources_report` check and the `write_source_report` action.
  The skill scan now counts cleaned sources and authors and keeps the counts
  in the scan cache.
- Add a new check `skill_bodies`: every SKILL.md with front matter must have
  body text after the front matter. The skill reader now reports whether a
  skill file has body text without a second read for normal files.
- Sharpen the rules: a failure streak in the same action kind in any scope
  now also widens the near-tie gap and counts for probation, so the agent
  tries another action before repeating a failing kind.
- `status` now shows the memory health line and its JSON has the health
  block. The observation snapshot keeps the source report state and the
  empty body count.
- Add 5 tests to `tools/test_tools.py` (121 in total).
- Real agent run: wrote `.agent/skill-sources.md` (773 sources, 600
  authors in 2,972 and 1,742 skills), `.agent/overview.md` (16,220 skills
  and 9 reports) and `.agent/README.md` with 11 files. Report lines:
  `agent: Write source report · hit rate 100% (22/22) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (23/23) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (24/24) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (24/24) · 0 blocked`.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and `.agent/skill-sources.md` for
  1.17.0.

## 1.16.0 - 2026-12-30

- Add a new report `.agent/skill-tools.md` with tool usage: how many skills
  list tools, how many tools exist and the top 20 tools by skill count. It
  is written once ten or more different tools exist.
- Add the `skill_tools_report` check and the `write_tool_report` action. The
  skill scan now counts lowercase tools and keeps the tool counts in the
  scan cache. The tag and tool reports share one small list report helper.
- Make the near-tie choice learn from action times: when the failure state
  and recent tries are equal, the agent picks the scope with the lower
  average action time from history.
- Sharpen memory health: `memory_health` checks the scope last dates, the
  failure streak against losses and the block since date. `compact_memory`
  clears bad dates and caps streaks.
- `status` now lists the failed check names from the last observation, and
  the observation snapshot keeps the tool report state too.
- Add 4 tests to `tools/test_tools.py` (116 in total).
- Real agent run: wrote `.agent/skill-tools.md` (52 tools in 759 skills),
  `.agent/overview.md` (16,220 skills and 8 reports) and `.agent/README.md`
  with 10 files. Report lines:
  `agent: Write tool report · hit rate 100% (19/19) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (20/20) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (21/21) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (21/21) · 0 blocked`.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and `.agent/skill-tools.md` for
  1.16.0.

## 1.15.0 - 2026-12-30

- Add a new report `.agent/skill-tags.md` with tag usage: how many skills
  have tags, how many different tags exist and the top 50 tags by skill
  count. It is written once ten or more different tags exist.
- Add the `skill_tags_report` check and the `write_tag_report` action. The
  skill scan now counts lowercase tags and keeps the tag counts in the scan
  cache.
- Add a new check `skill_files`: every skill folder must have a readable
  `SKILL.md`. It uses the missing and unreadable file errors from the scan.
- Make the learning sharper: a scope rate now blends with the kind rate by
  its time-weighted tries, so old scope outcomes fade and the scope leans
  on the kind rate again.
- Sharpen memory health: `memory_health` checks the last observation fields
  (timestamp, version, checks ok, checks failed and checks total) and
  `compact_memory` drops a bad observation snapshot.
- Show `checks ok / checks total` and the retry time for active blocks in
  `status`, and keep the tag report state and checks total in the memory
  observation snapshot.
- Add 6 tests to `tools/test_tools.py` (112 in total).
- Real agent run: wrote `.agent/skill-tags.md` (3,687 tags in 1,702
  skills), `.agent/overview.md` (16,220 skills and 7 reports) and
  `.agent/README.md` with 9 files. Report lines:
  `agent: Write tag report · hit rate 100% (16/16) · 0 blocked`,
  `agent: Write overview report · hit rate 100% (17/17) · 0 blocked` and
  `agent: Write agent index · hit rate 100% (18/18) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (18/18) · 0 blocked`.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md`, `.agent/overview.md` and `.agent/skill-tags.md` for
  1.15.0.

## 1.14.0 - 2026-12-30

- Add a new report `.agent/overview.md` with a short summary of the
  skills library: counts, risk counts, errors by type and the reports.
  It is written once four or more reports exist.
- Add the `overview_report` check and the `write_overview_report` action.
  It waits until safe skill fixes and risk word fixes are done.
- Make exploration time-aware: the near-tie tie-break uses time-weighted
  scope tries, so old tries fade and the agent explores those scopes
  again.
- Keep the overview report state in the memory observation snapshot.
- Add 3 tests to `tools/test_tools.py` (106 in total).
- Real agent run: wrote `.agent/overview.md` (summary of 16,220 skills)
  and `.agent/README.md` with 8 files. Report lines:
  `agent: Write overview report · hit rate 100% (14/14) · 0 blocked`
  and `agent: Write agent index · hit rate 100% (15/15) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (15/15) · 0 blocked`.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md` and `.agent/overview.md` for 1.14.0.

## 1.13.0 - 2026-12-30

- Add a new report `.agent/skill-descriptions.md` that lists skills that
  share the same description text (at least 30 characters). The skill scan
  groups the descriptions and keeps the duplicate groups in the scan cache.
- Add the `description_report` check and the `write_description_report`
  action. It waits until safe skill fixes and risk word fixes are done.
- Make the learning sharper: a no-op win counts half in the recency rate,
  and confidence for exploration fades with old outcomes, so an idle agent
  explores more and real fixes weigh more than no-op wins.
- Keep the duplicate description report state in the memory observation
  snapshot.
- Add 5 tests to `tools/test_tools.py` (103 in total).
- Real agent run: wrote `.agent/skill-descriptions.md` (168 description
  groups, 346 skills) and `.agent/README.md` with 7 files. Report lines:
  `agent: Write duplicate description report · hit rate 100% (12/12) · 0 blocked`
  and `agent: Write agent index · hit rate 100% (13/13) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (13/13) · 0 blocked`.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md` and `.agent/skill-descriptions.md` for 1.13.0.

## 1.12.0 - 2026-12-30

- Add a new report `.agent/skill-risks.md` with risk counts and a review
  list of high and critical risk skills (folder, risk and a short
  description). The skill scan now counts risk values and keeps the high
  and critical items in the scan cache.
- Add the `risk_report` check and the `write_risk_report` action. The
  report waits until safe skill fixes and risk word fixes are done, so it
  shows the final risk values.
- Sharpen the rules after a failure: one failure (before the block) widens
  the near-tie window by 0.05 and a scope with no recent failure is
  preferred, so the agent tries another action before repeating a failing
  one.
- Keep the docs report and risk report state in the memory observation
  snapshot.
- Add 5 tests to `tools/test_tools.py` (98 in total).
- Real agent run: wrote `.agent/skill-risks.md` (1,568 high or critical
  skills, 13,280 missing risk) and `.agent/README.md` with 6 files.
  Report lines: `agent: Write risk report · hit rate 100% (10/10) · 0 blocked`
  and `agent: Write agent index · hit rate 100% (11/11) · 0 blocked`.
  A follow-up run reported `agent: nothing to do · hit rate 100% (11/11) · 0 blocked`.
- Update `README.md`, `tools/README.md`, `CHANGELOG.md`, `.agent/memory.json`,
  `.agent/README.md` and `.agent/skill-risks.md` for 1.12.0.

## 1.11.0 - 2026-12-30

- Make the duplicate skill report more useful: `.agent/duplicate-skills.md`
  now lists one row per folder with the cleaned name, the folder, its risk
  and a short description, so the reviewer can compare the copies.
- Add a new check `docs_reports`: README.md and tools/README.md must
  mention every report file that exists in `.agent/`.
- Improve the learning: the exploration gap is now adaptive. It starts at
  0.04 when the agent has no outcomes and narrows toward 0.02 as the
  overall confidence grows, so a new agent explores more and a sure agent
  sticks to the top action.
- Sharpen memory health: `memory_health` checks the history fields (ok,
  ts, score, changed, explored, seconds, title) and `compact_memory` drops
  entries with bad fields.
- Add 3 tests to `tools/test_tools.py` (93 in total).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md` and
  `.agent/memory.json` for 1.11.0.
- Real agent run: wrote `.agent/duplicate-skills.md` with 31 groups
  (62 folders) and the new columns. Report line:
  `agent: Write duplicate skill report · hit rate 100% (9/9) · 0 blocked`.

## 1.10.0 - 2026-12-30

- Add a new check `agent_readme`: once two or more report files exist in
  `.agent/`, `.agent/README.md` must list the agent files and be up to
  date.
- Add a new action `write_agent_readme`: writes the index of the agent
  files that exist (`memory.json` and each report) with a short
  description and the agent commands. It waits until no report is waiting
  to be written, so the index lists the current files.
- Improve the learning and observation: history keeps how many seconds
  each action took, `status` shows the average action time for each kind
  and the count of no-op wins, and the memory snapshot keeps the agent
  index state.
- Add 2 tests to `tools/test_tools.py` (90 in total).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md` and
  `.agent/memory.json` for 1.10.0.
- Real agent run: wrote `.agent/README.md` with 5 files. Report line:
  `agent: Write agent index · hit rate 100% (8/8) · 0 blocked`.

## 1.9.0 - 2026-12-30

- Add a new check `skill_names_report`: skill folders whose name is not
  lowercase kebab-case (a leading dash is allowed) and are not already in
  the duplicate report must be listed in `.agent/skill-names.md`.
- Add a new action `write_skill_names_report`: writes the review list with
  counts by problem (uppercase, underscore, space, dot, other). It never
  renames or deletes skills, and it skips folders already in the duplicate
  report.
- Improve the learning: when two open actions score within 0.02, the agent
  tries the scope with fewer tries, so it learns about untried actions.
  Recent outcomes in `status` now use `W` for a win, `N` for a no-op win
  and `L` for a loss.
- Make observation faster: the folder list is read once for the duplicate
  and names reports; the names report state is kept in metrics and in the
  memory snapshot.
- Add 3 tests to `tools/test_tools.py` (88 in total).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md` and
  `.agent/memory.json` for 1.9.0.
- Real agent run: wrote `.agent/skill-names.md` with 261 folder names
  (underscore 238, uppercase 139, dot 2, other 2) out of 16,220 skills.
  Report line:
  `agent: Write skill names report · hit rate 100% (7/7) · 0 blocked`.

## 1.8.0 - 2026-12-30

- Add a new check `skill_warnings_report`: when skills have warnings, the
  report `.agent/skill-warnings.md` must list the counts by warning type and
  be up to date.
- Add a new action `write_warning_report`: writes the warning counts by type
  to `.agent/skill-warnings.md`. Like the errors report, it waits until safe
  skill fixes and risk word fixes are done, so the counts match the state
  after fixes.
- Improve the learning: history now keeps the action title and whether the
  action changed anything. `status` shows `no-op` for a success that changed
  nothing, uses the action title in its first line, and shows the overall
  recent wins and rate over the last 10 outcomes.
- Observation reports the warnings report state and keeps it in the memory
  snapshot.
- Add 2 tests to `tools/test_tools.py` (85 in total).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md` and
  `.agent/memory.json` for 1.8.0.
- Real agent run: wrote `.agent/skill-warnings.md` with 55,480 warnings in
  15,219 skills. Report line:
  `agent: Write warning report · hit rate 100% (6/6) · 0 blocked`.

## 1.7.0 - 2026-12-30

- Add a new check `skill_errors_report`: when skills have errors, the report
  `.agent/skill-errors.md` must list them and be up to date.
- Add a new action `write_skill_errors_report`: writes a review list of the
  skills with errors, with counts by error type. It never edits skills. The
  action waits until safe skill fixes are done, so the report lists the
  errors that are left.
- Improve the learning: outcomes older than 30 days fade with a 30-day
  half-life, so an idle action drifts back to the neutral rate. History
  marks actions picked while a higher one was blocked, and `status` shows
  the explored wins and tries.
- Make observation faster and safer: the test cache is keyed by the size
  and time of every `tools/*.py` file and lasts 24 hours, so a code change
  runs the tests again. The scan cache now keeps the error list for the
  skill errors report.
- Add 4 tests to `tools/test_tools.py` (83 in total).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md` and
  `.agent/memory.json` for 1.7.0.
- Real agent run: wrote `.agent/skill-errors.md` with 321 error skills
  (321 errors). Report line:
  `agent: Write skill errors report · hit rate 100% (5/5) · 0 blocked`.

## 1.6.0 - 2026-12-30

- Add a new check `changelog_history`: every CHANGELOG version heading must
  have a valid date, versions must be unique and newest first.
- Add a new action `fix_changelog_order`: when the CHANGELOG entries are out
  of order and the versions are unique, the agent sorts them newest first.
- Add a new check `readme_agent`: README.md must keep the Repo agent section
  from the shared spec: the loop, the CLI commands, the memory path and the
  report line example.
- Add a new check `duplicate_skills` and action `write_duplicate_report`:
  folders that share one cleaned name are listed in
  `.agent/duplicate-skills.md` for review. The agent never deletes skills.
- Learning and memory: blocks whose cooldown ended more than 7 days ago are
  flagged by `memory_health` and dropped by `compact_memory`. `status` shows
  the last five outcomes (`W`/`L`) for each action kind and scope.
- Observation reports active, expired and stale blocks and the duplicate
  groups; the memory snapshot keeps the duplicate count.
- Add 5 tests to `tools/test_tools.py` (79 in total).
- Update `README.md`, `tools/README.md`, `CHANGELOG.md` and
  `.agent/memory.json` for 1.6.0.
- Real agent run: wrote `.agent/duplicate-skills.md` with 31 name groups
  (62 folders). Report line:
  `agent: Write duplicate skill report · hit rate 100% (4/4) · 0 blocked`.

## 1.5.0 - 2026-12-30

- Improve the repo agent learning: a scope success rate now blends with
  the kind rate by how many tries the scope has, so a scope with few tries
  leans on the kind rate. `status` shows the overall confidence too.
- The report line counts only active blocks, so an expired cooldown is not
  counted as blocked.
- Add a new action `fix_risk_words`: the risk words `safe` and `none` mean
  low, so the agent changes them to `low` with the same checks as the other
  safe fixes. `check_skills.py --fix` still leaves them alone and now counts
  them in `risk_word_skills` and `risk_word_kinds`.
- Add a new check `docs_flags`: every flag in a `python tools/<tool>.py`
  command in the docs must exist in that tool.
- Add a new action `fix_docs_flags`: a documented flag typo becomes the
  closest real flag when the match is clear.
- Make observation more useful: the scan reports counts by error and warning
  type and the fixable risk words; tests show cached or fresh state.
- Make observation faster: a cold dry run skips the scan fingerprint pass,
  and `--refresh-scan` saves a fresh scan cache after the scan.
- Raise the default test timeout to 300 seconds and add `--tests-timeout`
  to `run` for slow PCs.
- Add 7 tests to `tools/test_tools.py` (74 in total).
- Update `README.md`, `tools/README.md` and `CHANGELOG.md` for 1.5.0.
- Real agent run: fixed 1,325 skills with the risk word action (`safe`:
  1,274, `none`: 51). Errors in `tools/check_skills.py` drop from 1,646 to
  321.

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
