# Skills

Agent skills collected by ezurinho. One folder per skill, with a
`SKILL.md` inside. 127,657 skills in total.

Current version: 1.55.0

## Layout

```
skills/
├── 007/
│   └── SKILL.md
├── 100x/
│   └── SKILL.md
├── tools/       # small helper tools, see tools/README.md
└── ...
```

Every `SKILL.md` starts with a short front matter block, then the steps to use
the skill:

```markdown
---
name: '007'
description: Security audit, hardening, threat modeling (STRIDE/PASTA), ...
risk: critical
source: community
date_added: '2026-03-06'
author: renat
tags:
- security
- audit
tools:
- claude-code
- cursor
---

# ...
```

- `name`: the skill name. It matches the folder name.
- `description`: one line that says what the skill does and when to use it.
- `risk`: `low`, `medium`, `high` or `critical`. Read it before you run a skill
  that changes files or system settings.
- `source`: where the skill came from (`community`, `capy`, and so on).
- `author`, `date_added`, `tags`, `tools`: who wrote it, when it was added,
  what it is about and which agents can run it.

## Use a skill

Copy the folder into the skills folder of your agent or project:

```bash
cp -r 007 ~/.capy/drive/captain-pepe/skills/
```

In Capy, a skill in `~/.capy/drive/<scope>/skills/<name>/SKILL.md` is listed
for every thread in that scope. In Claude Code, the folder goes in
`~/.claude/skills/`. Other agents read the same `SKILL.md` file.

Read the `SKILL.md` before you start the task. It holds the tested workflow
for that job.

## Find a skill

Use `tools/find_skill.py` to search by word, risk, tag, author, source,
tool or missing field:

```bash
python tools/find_skill.py security
python tools/find_skill.py "code review" --limit 5
python tools/find_skill.py --risk critical --tag security
python tools/find_skill.py --risk critical --risk high --limit 5
python tools/find_skill.py --exclude-risk critical --exclude-risk high --limit 5
python tools/find_skill.py --exclude-source community --limit 5
python tools/find_skill.py --exclude-author renat --limit 5
python tools/find_skill.py --has-warnings --counts
python tools/find_skill.py --has-errors --limit 5
python tools/find_skill.py --risk critical --min-warnings 2 --limit 5
python tools/find_skill.py --risk critical --min-warnings 2 --max-warnings 2 --limit 5
python tools/find_skill.py --min-tags 4 --max-tags 4 --limit 5
python tools/find_skill.py --min-tools 3 --max-tools 3 --limit 5
python tools/find_skill.py --author renat
python tools/find_skill.py --source community --source capy --limit 5
python tools/find_skill.py --source community --tool claude-code
python tools/find_skill.py --tool cursor --tool claude --limit 5
python tools/find_skill.py --tool cursor --tool claude --exclude-tag mcp --limit 5
python tools/find_skill.py --tool claude --exclude-tool cursor --limit 5
python tools/find_skill.py --missing tags --counts
python tools/find_skill.py --missing tags --missing tools --counts
python tools/find_skill.py security --sort risk --limit 5
python tools/find_skill.py security --sort size --limit 5
python tools/find_skill.py --tag seo --tag tool --limit 5
```

Add `--sort name`, `--sort risk`, `--sort date`, `--sort author`,
`--sort source`, `--sort tool`, `--sort size`, `--sort warnings`, `--sort errors` or
`--sort clean` to order the list. Skills with no value for that field go
last. `--sort size` puts the largest SKILL.md files first. `--sort warnings` puts skills with the most warnings first, `--sort
errors` puts skills with the most errors first, and `--sort clean` puts
skills with the fewest errors and warnings first. The default is relevance. Add `--json` for machine-readable output. Use
`--limit 0` to show every match. The default limit is 20. Use
`--missing tags`, `--missing tools`, `--missing source`, `--missing author`,
`--missing date` or `--missing risk` to find skills without that field.
Repeat `--missing` to match skills missing any of those fields, for example
`--missing tags --missing tools`.
Add `--clean` to show only skills with no errors and no warnings. Repeat
`--tag` to match skills with every tag, for example `--tag seo --tag tool`.
Repeat `--tool` to match skills with every tool, for example `--tool cursor
--tool claude`. Repeat `--exclude-tag` or `--exclude-tool` to skip skills
with any of those tags or tools, for example `--exclude-tag mcp`. Repeat
`--risk` to match skills with any of those risk values, for example
`--risk critical --risk high`. Repeat `--exclude-risk` to skip skills with
any of those risk values, for example `--exclude-risk critical
--exclude-risk high`. Repeat `--exclude-source` or `--exclude-author`
to skip skills with any of those sources or authors, for example
`--exclude-source community`. Add `--has-warnings` or `--has-errors` to
show only skills with warnings or errors. Add `--min-warnings N` to show
only skills with at least N warnings and `--max-warnings N` to show only
skills with at most N warnings. Add `--min-tags N` to show only skills
with at least N tags and `--max-tags N` to show only skills with at most
N tags. Add `--min-tools N` to show only skills with at least N tools
and `--max-tools N` to show only skills with at most N tools; JSON
results include `tool_count` when either tool filter is used. Repeat
`--source` or `--author` to match
skills with any of those sources or authors, for example `--source
community --source capy`.
See `tools/README.md` for all flags.

Count skills by risk and tag with `--counts`:

```bash
python tools/find_skill.py --counts
python tools/find_skill.py --risk critical --counts --top 10
```

List tags with counts, or list the skills that have a tag, with risk,
source, tool, author and missing field filters:

```bash
python tools/list_by_tag.py
python tools/list_by_tag.py security
python tools/list_by_tag.py web api --risk high
python tools/list_by_tag.py web --risk critical --risk high
python tools/list_by_tag.py web --exclude-risk critical --exclude-risk high
python tools/list_by_tag.py web --exclude-source community --exclude-author renat
python tools/list_by_tag.py web --has-warnings
python tools/list_by_tag.py --has-errors --top 5
python tools/list_by_tag.py --min-warnings 2 --top 5
python tools/list_by_tag.py web --min-warnings 2
python tools/list_by_tag.py --min-warnings 2 --max-warnings 2 --top 5
python tools/list_by_tag.py --min-tags 4 --max-tags 4 --top 5
python tools/list_by_tag.py --min-tools 3 --max-tools 3 --top 5
python tools/list_by_tag.py web --source community --source capy
python tools/list_by_tag.py security --source community --tool claude-code
python tools/list_by_tag.py mcp --tool cursor --tool claude --limit 5
python tools/list_by_tag.py mcp --exclude-tool cursor --limit 5
python tools/list_by_tag.py security --author renat
python tools/list_by_tag.py --missing source --top 5
python tools/list_by_tag.py --missing tags --missing tools --top 5
python tools/list_by_tag.py web --sort risk
python tools/list_by_tag.py web --sort size
python tools/list_by_tag.py --clean --top 5
```

Repeat `--tool` in `list_by_tag.py` to match skills with every tool, for
example `--tool cursor --tool claude`. It also accepts repeatable
`--exclude-tag` and `--exclude-tool` to skip skills with any of those tags
or tools, and repeatable `--risk` to count or list skills with any of those
risk values. Repeat `--exclude-risk` to count or list skills without any
of those risk values. Repeat `--exclude-source` or `--exclude-author`
to count or list skills without any of those sources or authors. Add
`--has-warnings` or `--has-errors` to count or list only skills with
warnings or errors. Add `--min-warnings N` to count or list only skills
with at least N warnings and `--max-warnings N` to count or list only
skills with at most N warnings. Add `--min-tags N` to count or list only
skills with at least N tags and `--max-tags N` to count or list only
skills with at most N tags. Add `--min-tools N` to count or list only
skills with at least N tools and `--max-tools N` to count or list only
skills with at most N tools; JSON results include `tool_count` when
either tool filter is used. Repeat `--source` or `--author` to count or list skills with
any of those sources or authors.

Add `--sort name`, `--sort risk`, `--sort date`, `--sort author`,
`--sort source`, `--sort tool`, `--sort size`, `--sort warnings`, `--sort errors` or
`--sort clean` to order the skill list. Skills with no value for that
field go last. `--sort size` puts the largest SKILL.md files first. `--sort warnings` puts skills with the most warnings first,
`--sort errors` puts skills with the most errors first, and `--sort clean`
puts skills with the fewest errors and warnings first.
Add `--missing tags`, `--missing tools`, `--missing source`, `--missing author`,
`--missing date` or `--missing risk` to filter tag counts and tag lists too.
Repeat `--missing` to match skills missing any of those fields.
Add `--clean` to count or list only skills with no errors and no warnings.

## Check the library

Use `tools/check_skills.py` to check every `SKILL.md`:

```bash
python tools/check_skills.py
python tools/check_skills.py --summary
python tools/check_skills.py --json
python tools/check_skills.py --fix --dry-run
python tools/check_skills.py --fix
```

It prints a short summary with counts, errors and warnings. It exits with
code 1 when it finds errors. Add `--show 20` to list the first issues.

Add `--fix` to fix safe issues in place: name from folder, description on one
line, risk in lowercase, and `tags` or `tools` written as one text line (it
becomes a list). Use `--dry-run` first to see what would change.
Add `--summary` for counts by type only. Add `--csv` for a CSV report of
counts by type. Add `--json` for the summary as JSON. See `tools/README.md`
for details.

The check also counts risk words that mean low (`safe` and `none`). The repo
agent fixes them with its own safe action. `check_skills.py --fix` leaves
them alone.

To run the tests:

```bash
python tools/test_tools.py
```

## Add missing skills

Use `tools/sync_skills.py` to copy skills from another folder, for example
your local skills folder, into this library. It copies only the `SKILL.md`
file and never overwrites a skill that is already here:

```bash
python tools/sync_skills.py --source path/to/skills
python tools/sync_skills.py --source path/to/skills --dry-run
python tools/sync_skills.py --source path/to/skills --limit 20000
python tools/sync_skills.py --source path/to/skills --json
```

A skill is missing when its folder is not in the library. Names are
compared without case. Text output shows the missing count, the copied
count and how many are left. JSON output has `missing`, `copied_count`,
`remaining`, `errors` and `dry_run`. It exits with code 1 when a copy
fails and 2 when a folder is missing. See `tools/README.md` for all flags.

## Repo agent

This repo has its own small agent. It has no LLM and is not a chatbot. It
runs one loop:

- OBSERVE: read the real repo state: version, tests (with a test cache keyed
  by the tool code), one skill scan (with a scan cache), README counts,
  README agent section, tools docs, docs commands and flags, CHANGELOG
  history, duplicate skill names, skill errors report, skill warnings
  report, skill folder names report, skill tag report, skill tag pairs
  report, skill clean tags report, skill tool report, skill clean tools
  report, skill tool pairs report, skill source report, skill date report, skill size report, skill
  coverage report, skill description lengths report, skill source risks
  report, skill clean sources report, skill clean authors report, skill clean tool pairs report, skill clean tag pairs report, skill clean dates report, skill clean sizes report, skill clean description lengths report, skill size risks report, skill warning sizes report, skill warning description lengths report, skill warning tag pairs report, skill warning tool pairs report, skill risk warning skills report, skill risky warning sources report, skill risky warning authors report, skill risky warning dates report, skill warning skills report, skill warning tags report, skill
  warning tools report, skill warning sources report, skill warning authors
  report, skill tag risks report, skill author risks report, skill tool
  risks report, skill date risks report, skill warning dates report, skill
  risk warnings report, skill warning pairs report, risk report, duplicate
  description report, overview
  report,
  agent files index, docs reports, memory health, stdlib imports, deps
  and CI. The scan reports counts by error and warning type, risk counts,
  the high and critical risk skills, the duplicate descriptions (at least
  30 characters), the tag, tool, source, author, date, size and coverage
  counts, the tag pairs that appear together, the clean counts by tag,
  the clean counts by tool, the clean counts by author, the tool pairs that appear together, the
  clean tool pairs that appear together, the clean tag pairs that appear together, the
  clean counts by date month, the clean counts by size group, the clean counts by description length group, the
  description length
  groups, the shortest descriptions, the
  high and critical counts by source, the clean counts by source, the high and critical counts by
  tag, the high and critical counts by author, the high and critical
  counts by tool, the high and critical counts by date month, the high and
  critical counts by size group, the warning
  count groups, the warning counts by size group, the warning counts by description length group, the warning tag pairs and warning tool pairs that appear together, the warning counts by tag, the
  warning counts by tool, the warning counts by source, the warning counts
  by author, the warning counts by date month, the warning counts by risk
  level, the warning pairs that appear together, the skills with the most
  warnings, the high and critical risk skills with warnings, the high and
  critical risk skills with warnings by source, the high and critical risk
  skills with warnings by author, the high and critical risk skills with
  warnings by date month, the empty
  body skill folders and the risk words that can be fixed. The skill files
  check confirms that every skill folder has a readable SKILL.md and the
  skill bodies check confirms that every SKILL.md with front matter has
  body text. The folder list is read once for the duplicate and names
  reports, and the duplicate report reads the risk and description of each
  duplicate folder. The overview report sums up the scan counts, risks,
  errors and the reports.
- DECIDE: rank actions with simple rules and the learned success rate. The
  rate is recency weighted, and a scope rate blends with the kind rate by
  its time-weighted tries, so a scope with few or old tries leans on the
  kind rate. The skill errors report, the skill warnings report, the risk
  report, the duplicate description report, the tag report, the tag pairs
  report, the clean tags report, the tool report, the clean tools report,
  the tool pairs report, the clean authors report, the clean tool pairs report,
  the clean tag pairs report, the clean dates report, the clean sizes report, the clean description lengths report, the size risk report, the warning sizes report, the warning description lengths report, the warning tag pairs report, the warning tool pairs report, the risk warning skills report, the risky warning sources report, the risky warning authors report, the risky warning dates report, the source report, the date report, the size report, the coverage report,
  the description length report, the source risk report, the clean
  sources report, the warning skills report, the warning tags report, the warning tools report, the
  warning sources report, the warning authors report, the tag risk report,
  the author risk report, the tool risk report, the date risk report, the
  warning dates report, the risk warnings report, the warning pairs report
  and the overview report wait until safe skill fixes and risk word fixes
  are done, so they show the
  state after fixes. The folder names report
  skips folders already in the duplicate report. The tag report is written
  once ten or more different tags exist and shows the top 50 tags. The tag
  pairs report is written once 100 or more skills exist, a skill has tags
  and three or more tag pairs exist, and shows the top 20 tag pairs by
  skill count with share of tagged skills. The clean tags report is
  written once 100 or more skills exist and ten or more tags have clean
  skills, and shows the top 20 tags by clean skill count with total skills
  and clean share. The tool
  report is written once ten or more different tools exist and shows the
  top 20 tools. The clean tools report is written once 100 or more skills
  exist and ten or more tools have clean skills, and shows the top 20
  tools by clean skill count with total skills and clean share. The clean
  authors report is written once 100 or more skills exist, a skill has a
  clean author and ten or more authors have clean skills, and shows the top
  20 authors by clean skill count with total skills and clean share. The tool
  pairs report is written once 100 or more skills exist, a skill has tools
  and three or more tool pairs exist, and shows the top 20 tool pairs by
  skill count with share of tooled skills. The clean tool pairs report is
  written once 100 or more skills exist, a clean skill has tools and three
  or more clean tool pairs exist, and shows the top 20 tool pairs by clean
  skill count with share of clean tooled skills. The clean tag pairs report
  is written once 100 or more skills exist, a clean skill has tags and
  three or more clean tag pairs exist, and shows the top 20 tag pairs by
  clean skill count with share of clean tagged skills. The clean dates
  report is written once 100 or more skills exist, a clean skill has a
  date and three or more months have clean skills, and shows the top 20
  months by clean skill count with total skills and clean share. The clean
  sizes report is written once 100 or more skills exist, a clean skill has
  a readable file and skills fall into two or more size groups, and shows
  the top 20 size groups by clean skill count with total skills and clean
  share. The clean description lengths report is written once 100 or more
  skills exist, a clean skill has a description and skills fall into two or
  more description length groups, and shows the top 20 description length
  groups by clean skill count with total skills and clean share. The size
  risk report is written once 100 or more skills exist, a high or critical
  skill has a readable file and skills with high or critical risk fall into
  two or more size groups, and shows the top 20 size groups by high or
  critical count with total skills and risk share. The warning sizes report
  is written once 100 or more skills exist, a skill with warnings has a
  readable file and skills fall into two or more size groups, and shows the
  top 20 size groups by warning skill count with total skills and warning
  share. The warning description lengths report is written once 100 or
  more skills exist, a skill with warnings has a description and skills
  fall into two or more description length groups, and shows the top 20
  description length groups by warning skill count with total skills and
  warning share. The warning tag pairs report is written once 100 or more
  skills exist, a skill with warnings has tags and three or more warning
  tag pairs exist, and shows the top 20 tag pairs by warning skill count
  with share of warning tagged skills. The warning tool pairs report is
  written once 100 or more skills exist, a skill with warnings has tools
  and three or more warning tool pairs exist, and shows the top 20 tool
  pairs by warning skill count with share of warning tooled skills. The risk
  warning skills report is written once 100 or more skills exist and at
  least one high or critical skill has warnings, and shows the top 20 high
  or critical risk skills by warning count with risk, warnings and
  description. The risky warning sources report is written once ten or more
  sources have a high or critical skill with warnings, and shows the top
  20 sources by high or critical warning skill count with total skills and
  risky warning share. The risky warning authors report is written once ten
  or more authors have a high or critical skill with warnings, and shows
  the top 20 authors by high or critical warning skill count with total
  skills and risky warning share. The risky warning dates report is written
  once three or more months have a high or critical skill with warnings,
  and shows the top 20 months by high or critical warning skill count with
  total skills and risky warning share. The source
  report is written once ten or more different
  sources or authors exist and shows the top 20 sources and top 20 authors.
  The date report is written once skills span three or more months or two
  or more years and shows the dates by year and month plus the missing date
  counts. The size report is written once skills fall into two or more size
  groups and shows the size groups and the largest 20 skill files. The
  coverage report is written once 100 or more skills exist and shows how
  many skills have each front matter field. The description length report
  is written once 200 or more skills exist and shows the description
  length groups and the 20 shortest descriptions. The source risk report
  is written once 100 or more skills exist and at least one skill is high
  or critical risk, and shows the top 20 sources by high or critical count
  with total skills and risk share. The clean sources report is written
  once 100 or more skills exist and at least one clean skill has a source,
  and shows the top 20 sources by clean skill count with total skills and
  clean share. The warning skills report is written
  once 100 or more skills exist and at least one skill has warnings, and
  shows warning counts per skill and the top 20 skills with the most
  warnings. The warning tags report is written once ten or more tags have
  a skill with warnings and shows the top 20 tags by warning skill count
  with total skills and warning share. The warning tools report is written
  once ten or more tools have a skill with warnings and shows the top 20
  tools by warning skill count with total skills and warning share. The
  warning sources report is written once ten or more sources have a skill
  with warnings and shows the top 20 sources by warning skill count with
  total skills and warning share. The warning authors report is written
  once ten or more authors have a skill with warnings and shows the top 20
  authors by warning skill count with total skills and warning share. The tag risk report is written once ten or more tags have a
  high or critical skill and shows the top 20 tags by high or critical
  count with total skills and risk share. The author risk report is
  written once ten or more authors have a high or critical skill and shows
  the top 20 authors by high or critical count with total skills and risk
  share. The tool risk report is written once ten or more tools have a high
  or critical skill and shows the top 20 tools by high or critical count
  with total skills and risk share. The date risk report is written once
  three or more months have a high or critical skill and shows the top 20
  months by high or critical count with total skills and risk share. The
  warning dates report is written once three or more months have a skill
  with warnings and shows the top 20 months by warning skill count with
  total skills and warning share. The risk warnings report is written once
  100 or more skills exist and at least one skill has warnings, and shows
  warning counts by risk level with total skills and warning share. The
  warning pairs report is written once 100 or more skills exist, a skill
  has warnings and three or more warning pairs exist, and shows the top 20
  warning pairs by skill count with share of warning skills. The
  agent files index
  waits until no report is waiting to be written, so it lists the current
  files. When two open actions score
  within a near tie, the agent tries the scope with fewer active failures,
  then fewer recent tries; old tries fade too. If the failure state and
  tries are equal, the agent prefers the scope with the higher learned
  rate, then the lower weighted average action time from history, then the
  older last attempt from history. The gap starts at
  0.04 when the agent has no recent outcomes and narrows
  toward 0.02 as its confidence grows; old outcomes fade, so confidence
  drops when the agent has not acted in a while. The gap also widens by up
  to 0.005 when the top action kind has few recent outcomes, and by up to
  0.005 when the top scope has few recent tries, so a new or idle kind or
  scope gets compared with close alternatives. After one failure in a
  scope or in the same action kind, the gap widens by 0.05 and a scope with
  no recent failure is preferred, so the agent tries another action before
  repeating a failing one. A failure streak older than 7 days without a new
  failure expires, so it no longer widens the gap or ranks the scope below
  a fresh one.
- ACT: apply one safe action: safe skill fixes (`check_skills.py --fix`),
  risk words (`safe` and `none` become `low`), README skill count, README
  version, tools README table, docs flags (a flag typo becomes the closest
  real flag), CHANGELOG date, CHANGELOG order (newest version first), write
  `.agent/duplicate-skills.md` (a review list of folders with the same
  cleaned name, with risk and description; it never deletes skills), write
  `.agent/skill-errors.md` (a review list of skills with errors; it never
  edits skills), write `.agent/skill-warnings.md` (warning counts by type),
  write `.agent/skill-names.md` (a review list of folders whose name is not
  lowercase kebab-case; it never renames or deletes skills), write
  `.agent/skill-tags.md` (top 50 skill tags and how many skills use them,
  once ten or more different tags exist), write `.agent/skill-tag-pairs.md`
  (tag pairs that appear together and the top 20 tag pairs by skill count,
  once 100 or more skills exist, a skill has tags and three or more tag
  pairs exist), write `.agent/skill-tools.md`
  (top 20 skill tools and how many skills use them, once ten or more
  different tools exist), write `.agent/skill-sources.md` (top 20 skill
  sources and authors and how many skills use them, once ten or more
  different sources or authors exist), write `.agent/skill-dates.md` (skill
  dates by year and month and how many skills have no date, once skills
  span three or more months or two or more years), write
  `.agent/skill-sizes.md` (SKILL.md file size groups and the largest 20
  skill files, once skills fall into two or more size groups), write
  `.agent/skill-coverage.md` (front matter field coverage and missing
  counts, once 100 or more skills exist), write
  `.agent/skill-description-lengths.md` (description length groups and the
  20 shortest descriptions, once 200 or more skills exist), write
  `.agent/skill-source-risks.md` (high and critical risk counts by source,
  once 100 or more skills exist and a high or critical skill exists), write
  `.agent/skill-clean-sources.md` (clean skill counts by source, once 100 or
  more skills exist and a clean skill has a source), write
  `.agent/skill-clean-tags.md` (clean skill counts by tag and the top 20
  tags by clean skill count, once 100 or more skills exist and ten or more
  tags have clean skills), write `.agent/skill-clean-tools.md` (clean
  skill counts by tool and the top 20 tools by clean skill count, once 100
  or more skills exist and ten or more tools have clean skills), write
  `.agent/skill-clean-authors.md` (clean skill counts by author and the top
  20 authors by clean skill count, once 100 or more skills exist and ten or
  more authors have clean skills), write
  `.agent/skill-clean-tool-pairs.md` (tool pairs that appear together in
  clean skills and the top 20 tool pairs by clean skill count, once 100 or
  more skills exist, a clean skill has tools and three or more clean tool
  pairs exist), write
  `.agent/skill-clean-tag-pairs.md` (tag pairs that appear together in
  clean skills and the top 20 tag pairs by clean skill count, once 100 or
  more skills exist, a clean skill has tags and three or more clean tag
  pairs exist), write
  `.agent/skill-clean-dates.md` (clean skill counts by date month and the
  top 20 months by clean skill count, once 100 or more skills exist, a
  clean skill has a date and three or more months have clean skills), write
  `.agent/skill-clean-sizes.md` (clean skill counts by SKILL.md size group
  and the top 20 size groups by clean skill count, once 100 or more skills
  exist, a clean skill has a readable file and skills fall into two or more
  size groups), write
  `.agent/skill-clean-description-lengths.md` (clean skill counts by
  description length group and the top 20 description length groups by
  clean skill count, once 100 or more skills exist, a clean skill has a
  description and skills fall into two or more description length groups),
  write
  `.agent/skill-size-risks.md` (high and critical risk counts by SKILL.md
  size group and the top 20 size groups by high or critical count, once 100
  or more skills exist, a high or critical skill has a readable file and
  skills with high or critical risk fall into two or more size groups),
  write
  `.agent/skill-warning-sizes.md` (warning skill counts by SKILL.md size
  group and the top 20 size groups by warning skill count, once 100 or more
  skills exist, a skill with warnings has a readable file and skills fall
  into two or more size groups), write
  `.agent/skill-warning-description-lengths.md` (warning skill counts by
  description length group and the top 20 description length groups by
  warning skill count, once 100 or more skills exist, a skill with warnings
  has a description and skills fall into two or more description length
  groups), write
  `.agent/skill-warning-tag-pairs.md` (tag pairs that appear together in
  warning skills and the top 20 tag pairs by warning skill count, once 100
  or more skills exist, a skill with warnings has tags and three or more
  warning tag pairs exist), write
  `.agent/skill-warning-tool-pairs.md` (tool pairs that appear together in
  warning skills and the top 20 tool pairs by warning skill count, once 100
  or more skills exist, a skill with warnings has tools and three or more
  warning tool pairs exist), write
  `.agent/skill-risky-warning-skills.md` (high and critical risk skills
  with warnings and the top 20 by warning count, once 100 or more skills
  exist and at least one high or critical skill has warnings), write
  `.agent/skill-risky-warning-sources.md` (high and critical risk skills
  with warnings by skill source and the top 20 sources by count, once ten
  or more sources have a high or critical skill with warnings), write
  `.agent/skill-risky-warning-authors.md` (high and critical risk skills
  with warnings by skill author and the top 20 authors by count, once ten
  or more authors have a high or critical skill with warnings), write
  `.agent/skill-risky-warning-dates.md` (high and critical risk skills
  with warnings by skill date month and the top 20 months by count, once
  three or more months have a high or critical skill with warnings), write
  `.agent/skill-tool-pairs.md` (tool pairs that appear together and the top
  20 tool pairs by skill count, once 100 or more skills exist, a skill has
  tools and three or more tool pairs exist), write
  `.agent/skill-warning-skills.md` (warning counts per skill and the top 20
  skills with the most warnings, once 100 or more skills exist and a skill
  has warnings), write `.agent/skill-warning-tags.md` (warning counts by
  tag and the top 20 tags by warning skill count, once ten or more tags
  have a skill with warnings), write `.agent/skill-warning-tools.md`
  (warning counts by tool and the top 20 tools by warning skill count, once
  ten or more tools have a skill with warnings), write
  `.agent/skill-warning-sources.md` (warning counts by source and the top 20
  sources by warning skill count, once ten or more sources have a skill with
  warnings), write `.agent/skill-warning-authors.md` (warning counts by
  author and the top 20 authors by warning skill count, once ten or more
  authors have a skill with warnings), write `.agent/skill-tag-risks.md` (high and critical risk
  counts by tag, once ten or more tags have a high or critical skill), write
  `.agent/skill-author-risks.md` (high and critical risk counts by author,
  once ten or more authors have a high or critical skill), write
  `.agent/skill-tool-risks.md` (high and critical risk counts by tool, once
  ten or more tools have a high or critical skill), write
  `.agent/skill-date-risks.md` (high and critical risk counts by date month,
  once three or more months have a high or critical skill), write
  `.agent/skill-warning-dates.md` (warning counts by date month and the top
  20 months by warning skill count, once three or more months have a skill
  with warnings), write `.agent/skill-risk-warnings.md` (warning counts by
  risk level, once 100 or more skills exist and a skill has warnings), write
  `.agent/skill-warning-pairs.md` (warning pairs that appear together and
  the top 20 warning pairs by skill count, once 100 or more skills exist, a
  skill has warnings and three or more warning pairs exist), write
  `.agent/skill-risks.md` (risk
  counts and a review list of high or critical risk skills; it never edits
  skills), write `.agent/skill-descriptions.md` (a review list of skills
  that share the same description text, at least 30 characters; it never
  deletes skills), write `.agent/overview.md` (a short summary of the
  library counts, risks, errors and reports; written once four or more
  reports exist), write `.agent/README.md` (an index of the agent files
  once two or more reports exist) or compact the agent memory.
- LEARN: save the outcome in `.agent/memory.json`. A failure streak counts
  failures in a row, resets on success and expires after 7 days without a
  new failure. After two failures of the same
  action and scope, the action is blocked for a cooldown (24 hours, then
  doubles after each new failure up to 7 days). While the top action is blocked, the agent tries the
  next best one. After the cooldown it retries once. A success clears the
  block. Outcomes older than 30 days fade with a 30-day half-life, so an
  idle action drifts back to the neutral rate. A win that changed nothing
  counts half in the recency rate, so real fixes weigh more than no-op
  wins. A no-op win also counts half toward time-weighted tries, so
  confidence, exploration and scope rate blending treat it as weaker
  evidence. The average
  action time uses the same recency and time weights on
  successful outcomes that changed something, so one old slow, failed or
  no-op run no longer slows a scope forever. The recent average action
  time uses the last 10 changed wins with no decay. The near-tie rank uses
  one time snapshot, so tiny clock drift cannot break a tie. History keeps the
  action title, whether it changed anything and
  how many seconds it took, and marks actions picked while a higher one was
  blocked or on a near tie with fewer tries. The memory health check checks
  the history fields, the last observation fields, the scope last dates,
  the streak against losses and the block since date too, and
  `compact_memory` drops entries with bad fields, clears bad dates, caps
  streaks and drops a bad observation snapshot. `status` shows the memory
  health, the overall confidence and the explore confidence with weighted
  tries, the explore margin with base, uncertainty and trend when the
  recent raw win rate drops below the overall hit rate, the last run time,
  the overall average action time, the recent average action time, the
  slowest action kind by average time, the fastest action kind by average
  time, the best action kind by rate and tries, the worst action kind by
  rate and tries, the best trend action kind by recent rate minus overall
  rate, the worst trend action kind by recent rate minus overall rate, the
  slowest action scope by average time, the fastest
  action scope by average time, the best action scope by rate and tries,
  the worst
  action scope by rate and tries, the best trend action scope by recent
  rate minus overall rate, the worst trend action scope by recent rate
  minus overall rate, the best recent action kind by
  recent rate and tries, the worst recent action kind by recent rate and
  tries, the best recent action scope by recent rate and
  tries, the worst recent action scope by recent rate and tries, the
  slowest recent action kind by recent average
  time, the fastest recent action kind by recent average time, the slowest
  recent action scope by recent average time, the fastest recent action
  scope by recent average time, the
  recent confidence with weighted tries
  and
  recent win rate with wins and tries for each kind and scope, the explored
  wins and tries, the overall recent wins
  and rate, the recent outcome letters
  over the last 10 outcomes and the recent trend against the overall hit
  rate, the no-op win count for each kind and scope,
  the average action time and recent average action time for each kind and
  scope, with kinds and scopes sorted by tries from most to fewest, the
  retry time for active blocks,
  the number of checks ok
  out of all checks, the failed check names, and `no-op` for a success that
  changed nothing. Recent outcomes use `W` for a win, `N` for a no-op win
  and `L` for a loss. A block whose cooldown ended more than 7 days ago is
  flagged by the memory health check and dropped by `compact_memory`. The
  report line counts only active blocks. Every real run keeps a small
  observation snapshot in memory, with the checks total and the docs
  report, risk report, duplicate description report, overview report, tag
  report, tool report, source report, date report, size report, coverage
  report, description length report, source risk report, clean sources
  report, clean authors report, clean tool pairs report, clean tag pairs report, clean dates report, clean sizes report, clean description lengths report, size risk report, warning sizes report, warning description lengths report, warning tag pairs report, warning tool pairs report, risk warning skills report, risky warning sources report, risky warning authors report, risky warning dates report, tag pairs report, clean tags report, clean tools report, tool
  pairs report,
  warning skills report, warning tags report,
  warning tools report, warning sources report,
  warning authors report, tag risk report, author risk report, tool risk
  report, date risk report, warning dates report, risk warnings report and
  warning pairs report state too.

Run one cycle or check the memory:

```bash
python tools/agent.py run
python tools/agent.py run --dry-run
python tools/agent.py run --json
python tools/agent.py run --refresh-scan
python tools/agent.py status
python tools/agent.py reset-memory
```

Memory file: `.agent/memory.json` (committed). Dry run writes nothing and
does not change memory. `status` shows the last action title, the overall
confidence, the explore confidence with weighted tries, the explore margin
with base, uncertainty and trend when active, the last run time, the overall average action
time, the recent average action time, the slowest action kind by average time, the fastest action kind by average time, the best action kind by rate and tries, the worst action kind by rate and tries, the best trend action kind by recent rate minus overall rate, the worst trend action kind by recent rate minus overall rate, the slowest action scope by average time, the fastest action scope by average time, the best action scope by rate and tries, the worst action scope by rate and tries, the best trend action scope by recent rate minus overall rate, the worst trend action scope by recent rate minus overall rate, the best recent action kind by recent rate and tries, the worst recent action kind by recent rate and tries, the best recent action scope by recent rate and tries, the worst recent action scope by recent rate and tries, the slowest recent action kind by recent average time, the fastest recent action kind by recent average time, the slowest recent action scope by recent average time, the fastest recent action scope by recent average time, the memory health, the recent confidence with weighted tries and
recent win
rate with wins and tries for each kind and scope, with kinds and scopes
sorted by tries from most to fewest, the explored wins and
tries, the overall
recent wins, rate, outcomes and trend, the overall no-op win count and the no-op win count
for each kind and scope, the learned rate, confidence,
failure streak, last five outcomes (`W` for a win, `N` for a no-op win, `L`
for a loss) and average action time and recent average action time for
each action kind and scope, with kinds and scopes sorted by tries from
most to fewest, the retry time for active blocks, the number of checks ok out of all checks and
the failed check names from the last observation.

Example report line:

```text
agent: Write agent index · hit rate 100% (135/135) · 0 blocked
```

The agent module is `tools/agent.py`. It exposes `observe`, `decide`,
`act`, `learn`, `run_cycle` and `status`.

## Add a skill

1. Make a folder with a lowercase kebab-case name: `my-skill/`.
2. Add `my-skill/SKILL.md` with the front matter above and the steps below it.
3. Keep the steps short and concrete. Name the files, commands and checks the
   skill uses.
4. Open a pull request. One folder per skill, no other files.

## Notes

- Some folder names start with a dash (for example `-21risk-automation`).
  Quote the path in a shell command: `cp -r -- "-21risk-automation" <dest>`.
- Skills are text only. A skill that needs a tool or an account says so in its
  `SKILL.md`.
