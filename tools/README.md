# Tools

Small Python tools for the skills library. No extra packages are needed.

Keep the files in this folder together. All tools use `skill_meta.py` to read
the front matter.

| Tool | What it does |
| --- | --- |
| `agent.py` | Run one repo agent cycle and show its memory. |
| `find_skill.py` | Search skills with filters and missing fields, and count skills by risk and tag. |
| `list_by_tag.py` | List tags with counts, or list skills with a tag, with filters, missing field and sort. |
| `check_skills.py` | Check every `SKILL.md`, fix safe issues and print a report. |
| `sync_skills.py` | Copy skills missing in the library from another skills folder. |
| `skill_meta.py` | Read front matter. Used by the other tools. |
| `test_tools.py` | Tests for all tools. |

## Find a skill

`find_skill.py` looks for a word in the name, description, tags, author,
source, tool or risk, can find skills missing a field, and can sort the
skill list:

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
python tools/find_skill.py --author renat --limit 10
python tools/find_skill.py --source community --source capy --limit 10
python tools/find_skill.py --source community --limit 10
python tools/find_skill.py --tool claude-code
python tools/find_skill.py --tool cursor --tool claude --limit 5
python tools/find_skill.py --tool cursor --tool claude --exclude-tag mcp --limit 5
python tools/find_skill.py --tool claude --exclude-tool cursor --limit 5
python tools/find_skill.py --missing tags --counts
python tools/find_skill.py --missing tags --missing tools --counts
python tools/find_skill.py security --sort risk --limit 5
python tools/find_skill.py security --sort size --limit 5
python tools/find_skill.py security --sort clean --limit 5
python tools/find_skill.py --clean --limit 5
python tools/find_skill.py --tag seo --tag tool --limit 5
python tools/find_skill.py web --json
```

Every word in the search must match. Words are not case sensitive.

| Flag | What it does |
| --- | --- |
| `--risk RISK` | Only skills with this risk value. Repeat to match skills with any of the risk values. |
| `--exclude-risk RISK` | Skip skills with this risk value. Repeat to skip skills with any of the risk values. |
| `--exclude-author NAME` | Skip skills with this author. Repeat to skip skills with any of the authors. |
| `--exclude-source SOURCE` | Skip skills with this source. Repeat to skip skills with any of the sources. |
| `--tag TAG` | Only skills with this tag. Repeat to match skills with every tag. |
| `--author NAME` | Only skills with this author. Repeat to match skills with any of the authors. |
| `--source SOURCE` | Only skills with this source. Repeat to match skills with any of the sources. |
| `--tool TOOL` | Only skills with this tool. Repeat to match skills with every tool. |
| `--exclude-tag TAG` | Skip skills with this tag. Repeat to skip skills with any of the tags. |
| `--exclude-tool TOOL` | Skip skills with this tool. Repeat to skip skills with any of the tools. |
| `--missing FIELD` | Only skills without this field: tags, tools, source, author, date or risk. Repeat to match skills missing any of the fields. |
| `--clean` | Only skills with no errors and no warnings. |
| `--has-warnings` | Only skills with one or more warnings. |
| `--has-errors` | Only skills with one or more errors. |
| `--min-warnings N` | Only skills with at least N warnings. Default is 0. |
| `--max-warnings N` | Only skills with at most N warnings. Default is no limit. |
| `--min-tags N` | Only skills with at least N tags. Default is 0. |
| `--max-tags N` | Only skills with at most N tags. Default is no limit. |
| `--min-tools N` | Only skills with at least N tools. Default is 0. |
| `--max-tools N` | Only skills with at most N tools. Default is no limit. |
| `--sort MODE` | Order for the skill list: relevance (default), name, risk, date, author, source, tool, size, warnings, errors or clean. Size goes from largest to smallest. Warnings and errors go from most to fewest, clean goes from fewest errors and warnings, then risk. Empty values go last. |
| `--limit N` | How many skills to show. Default is 20. Use 0 for all. |
| `--counts` | Show counts by risk and tag instead of a skill list. |
| `--top N` | How many tags `--counts` shows. Default is 20. Use 0 for all. |
| `--json` | Print JSON instead of text. |
| `--root DIR` | Search another folder. Default is the repo root. |

Text output shows the folder name, the risk and the first 160 characters of
the description. Results with the word in the name come first, then results
with the word in tags, then the rest. JSON items include `size_bytes`, the
SKILL.md file size in bytes.

You can use filters with no word. For example,
`python tools/find_skill.py --risk high --limit 10` lists high risk skills.
Repeat `--risk` to match any of several risk values, for example
`--risk critical --risk high`. Repeat `--exclude-risk` to skip any of
several risk values, for example `--exclude-risk critical --exclude-risk
high`. Repeat `--exclude-source` or `--exclude-author` to skip any of
several sources or authors, for example `--exclude-source community`.
Add `--has-warnings` or `--has-errors` to show only skills with warnings or
errors. Add `--min-warnings N` to show only skills with at least N warnings
and `--max-warnings N` to show only skills with at most N warnings. When
either warning filter is used, JSON items include the `warnings` count.
Add `--min-tags N` and `--max-tags N` to show only skills in a tag count
range. When either tag filter is used, JSON items include the `tag_count`.
Add `--min-tools N` and `--max-tools N` to show only skills in a tool
count range. When either tool filter is used, JSON items include the
`tool_count`. Repeat `--source` or `--author` to match any
of several sources or authors, for example `--source community --source
capy`.
Use `--missing` to find skills without a field. For example,
`python tools/find_skill.py --missing tags --counts` counts skills with no
tags. Repeat `--missing` to match skills missing any of several fields, for
example `--missing tags --missing tools`. It works with search words,
filters, `--json` and `--counts`.

### Count by risk and tag

Add `--counts` to get a count for each risk value and each tag:

```bash
python tools/find_skill.py --counts
python tools/find_skill.py --risk critical --counts --top 10
python tools/find_skill.py "code review" --counts --json
```

Words and filters work with `--counts` too. Tags are counted in lowercase.
Skills with no risk value are counted as `no risk`. With `--json` the output
is one object with `total`, `risk` and `tags`.

## List by tag

`list_by_tag.py` is a short way to see tags and the skills that use them:

```bash
python tools/list_by_tag.py                  # top tags with counts
python tools/list_by_tag.py security         # skills with the tag security
python tools/list_by_tag.py web api          # skills with both tags
python tools/list_by_tag.py web --risk high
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
python tools/list_by_tag.py web --sort clean
python tools/list_by_tag.py --clean --top 5
python tools/list_by_tag.py --top 0 --json   # all tags as JSON
```

| Flag | What it does |
| --- | --- |
| `--risk RISK` | Only count or list skills with this risk value. Repeat to match skills with any of the risk values. |
| `--exclude-risk RISK` | Skip skills with this risk value. Repeat to skip skills with any of the risk values. |
| `--exclude-source SOURCE` | Skip skills with this source. Repeat to skip skills with any of the sources. |
| `--exclude-author NAME` | Skip skills with this author. Repeat to skip skills with any of the authors. |
| `--source SOURCE` | Only count or list skills with this source. Repeat to match skills with any of the sources. |
| `--tool TOOL` | Only count or list skills with this tool. Repeat to match skills with every tool. |
| `--exclude-tag TAG` | Skip skills with this tag. Repeat to skip skills with any of the tags. |
| `--exclude-tool TOOL` | Skip skills with this tool. Repeat to skip skills with any of the tools. |
| `--author NAME` | Only count or list skills with this author. Repeat to match skills with any of the authors. |
| `--missing FIELD` | Only count or list skills without this field: tags, tools, source, author, date or risk. Repeat to match skills missing any of the fields. |
| `--clean` | Only count or list skills with no errors and no warnings. |
| `--has-warnings` | Only count or list skills with one or more warnings. |
| `--has-errors` | Only count or list skills with one or more errors. |
| `--min-warnings N` | Only count or list skills with at least N warnings. Default is 0. |
| `--max-warnings N` | Only count or list skills with at most N warnings. Default is no limit. |
| `--min-tags N` | Only count or list skills with at least N tags. Default is 0. |
| `--max-tags N` | Only count or list skills with at most N tags. Default is no limit. |
| `--min-tools N` | Only count or list skills with at least N tools. Default is 0. |
| `--max-tools N` | Only count or list skills with at most N tools. Default is no limit. |
| `--sort MODE` | Order for the skill list: relevance (default), name, risk, date, author, source, tool, size, warnings, errors or clean. Size goes from largest to smallest. Warnings and errors go from most to fewest, clean goes from fewest errors and warnings, then risk. Empty values go last. |
| `--top N` | How many tags the index shows. Default is 50. Use 0 for all. |
| `--limit N` | How many skills to show for a tag. Default is 0 (all). |
| `--json` | Print JSON instead of text. |
| `--root DIR` | Search another folder. Default is the repo root. |

With no tags, the tool prints the tag index. With one or more tags, it lists
the skills that have all of them. Tag names are not case sensitive. Use
`--missing` to filter tag counts and tag lists by a field that is missing.
Repeat `--missing` to match skills missing any of several fields. Use
repeatable `--exclude-risk` to skip skills with any of those risk values.
Repeat `--exclude-source` or `--exclude-author` to skip skills with any of
those sources or authors. Add `--has-warnings` or `--has-errors` to count or
list only skills with warnings or errors. Add `--min-warnings N` to count
or list only skills with at least N warnings and `--max-warnings N` to
count or list only skills with at most N warnings. When either warning
filter is used, JSON items include the `warnings` count. Add
`--min-tags N` and `--max-tags N` to count or list only skills in a tag
count range. When either tag filter is used, JSON items include the
`tag_count`. Add `--min-tools N` and `--max-tools N` to count or list
only skills in a tool count range. When either tool filter is used, JSON
items include the `tool_count`.

## Check the library

`check_skills.py` reads every `SKILL.md` and checks the front matter:

- Front matter starts and ends with `---`.
- `name` matches the folder name.
- `description` is there and fits on one line.
- `risk` is `low`, `medium`, `high` or `critical`, in lowercase.
- `date_added` is a real date like `2026-03-06`.
- `tags` and `tools` are lists.

Missing fields and empty lists are warnings. Bad values and broken front
matter are errors. The tool exits with code 1 when there are errors, and 0
when there are no errors.

```bash
python tools/check_skills.py
python tools/check_skills.py --show 20
python tools/check_skills.py --summary
python tools/check_skills.py --json
python tools/check_skills.py --csv
python tools/check_skills.py --csv report.csv
python tools/check_skills.py --root path/to/skills
```

The summary shows counts for clean skills, files with errors, files with
warnings, and a count for each problem type. `--show N` prints the first N
issues (default 5). Use `--show 0` to hide them. `--summary` prints the counts
by type only, with no sample issues. `--json` prints the summary as JSON with
total, clean, with_errors, with_warnings, errors, warnings, fixed, fixes and
the error, warning and fix kind maps.

### Fix safe issues

Add `--fix` to fix four safe issues in place:

- `name` from the folder name (when it is missing or does not match).
- `description` on one line (wrapped lines and `>` or `|` blocks are joined).
- `risk` in lowercase (for example `HIGH` becomes `high`).
- `tags` or `tools` written as one text line, split into a list (by commas
  or by `- item` parts).

```bash
python tools/check_skills.py --fix --dry-run
python tools/check_skills.py --fix
```

`--dry-run` shows what would change and writes nothing. After each fix the
tool checks the file again. If a fix would add a new issue, the file is left
alone. The tool does not add missing fields, does not change bad risk values
like `safe`, and does not touch files without front matter. Line endings,
BOM, comments and the body of the file stay the same. The check result also
keeps the counts before and after a fix pass (`errors_before`,
`warnings_before` and their kind counters), so one scan reports both.

The check counts the risk words that mean low (`safe` and `none`) in
`risk_word_skills` and `risk_word_kinds`. The repo agent has its own safe
action that turns them into `low`. `check_skills.py --fix` leaves them
alone. The check counts risk levels in `risk_counts` and warning skills by
risk level in `risk_warning_counts`. The check also counts skill tags in
`tag_counts` (lowercase tag to
skill count), high and critical risk skills by tag in `tag_risky_counts`,
warning skills by tag in `tag_warning_counts`, tag pairs in
`tag_pair_counts` and `tag_pair_total`, clean tag pairs in
`tag_pair_clean_counts` and `tag_pair_clean_total`, clean skills by tag in
`tag_clean_counts`, `tagged_skills`,
`risky_tagged_skills`, `warning_tagged_skills`, `clean_tagged_skills` and
`untagged_skills`, skill tools in
`tool_counts`, high and critical risk skills by tool in `tool_risky_counts`,
warning skills by tool in `tool_warning_counts`, clean skills by tool in
`tool_clean_counts`, `tooled_skills`,
`risky_tooled_skills`, `warning_tooled_skills`, `clean_tooled_skills`,
tool pairs in `tool_pair_counts` and `tool_pair_total`, clean tool pairs
in `tool_pair_clean_counts` and `tool_pair_clean_total` and
`untooled_skills`, sources in
`source_counts`, warning skills by source in `source_warning_counts`,
clean skills by source in `source_clean_counts`, `sourced_skills`,
`warning_sourced_skills`, `clean_sourced_skills` and `unsourced_skills`, authors in
`author_counts`, high and critical risk skills by author in
`author_risky_counts`, warning skills by author in `author_warning_counts`,
high or critical risk skills with warnings by author in
`author_risky_warning_counts`, clean skills by author in
`author_clean_counts`, `authored_skills`,
`risky_authored_skills`, `warning_authored_skills`,
`risky_warning_authored_skills`, `clean_authored_skills`
and `unauthored_skills`, and dates in
`date_counts` (month to skill count), `date_risky_counts` (month to high or
critical skill count), `date_warning_counts` (month to warning skill count),
`date_clean_counts` (month to clean skill count), `year_counts`,
`dated_skills`, `risky_dated_skills`, `warning_dated_skills`,
`clean_dated_skills`, `undated_skills`, `date_missing_skills`,
`date_invalid_skills` and
`date_no_front_matter`, file sizes in `size_counts` (size group to skill
count), `size_clean_counts` (size group to clean skill count),
`size_risky_counts` (size group to high or critical skill count),
`size_warning_counts` (size group to warning skill count), `sized_skills`,
`clean_sized_skills`, `risky_sized_skills`, `warning_sized_skills`,
`total_bytes` and `largest_skills` (the 20 largest
SKILL.md files), and coverage counts in `named_skills`,
`described_skills` and `clean_described_skills`. It also counts high and
critical risk skills by source
in `source_risky_counts`, counts high or critical risk skills with
warnings by source in `source_risky_warning_counts` and their total in
`risky_warning_sourced_skills`, counts description length groups in
`description_length_counts`, clean description length groups in
`description_length_clean_counts` and warning description length groups in
`description_length_warning_counts`, counts warning skills with descriptions in
`warning_described_skills`, warning tag pairs in `tag_pair_warning_counts`
and `tag_pair_warning_total`, warning tool pairs in
`tool_pair_warning_counts` and `tool_pair_warning_total`, lists the 20 shortest descriptions in
`shortest_descriptions`, counts warning count groups in
`warning_skill_buckets`, counts warning pairs in `warning_pair_counts`,
lists the 20 skills with the most warnings in
`most_warning_skills`, counts high or critical risk skills with warnings
in `risky_warning_total` and lists the top 20 by warning count in
`risky_warning_skills`, and lists folders whose SKILL.md has front matter
but no body text in `empty_body_skills`.

### CSV report

`--csv` prints the counts by type as CSV with the columns `level,kind,count`:

```bash
python tools/check_skills.py --csv
python tools/check_skills.py --csv report.csv
```

With no file name, the CSV goes to stdout and nothing else is printed. With a
file name, the normal summary prints too and the CSV goes to that file. In
fix mode the CSV also has `fix` rows.

## Sync missing skills

`sync_skills.py` copies skills from a source folder, for example a local
skills folder, into the library. A skill is missing when its folder is not
in the library. It copies only the `SKILL.md` file, never copies other
files and never overwrites a skill that is already in the library. Names
are compared without case.

```bash
python tools/sync_skills.py --source path/to/skills
python tools/sync_skills.py --source path/to/skills --dry-run
python tools/sync_skills.py --source path/to/skills --limit 20000
python tools/sync_skills.py --source path/to/skills --json
```

| Flag | What it does |
| --- | --- |
| `--source DIR` | Skills folder to copy missing skills from. Required. |
| `--root DIR` | Library folder. Default is the repo root. |
| `--limit N` | Copy at most N missing skills. Default is 0, all of them. |
| `--dry-run` | Show what would be copied and write nothing. |
| `--json` | Print JSON instead of text. |

Text output shows the missing count, the copied count and how many are
left. JSON output has `missing`, `copied_count`, `remaining`, `errors`
and `dry_run`. It exits with code 1 when a copy fails and 2 when a folder
is missing.

## Repo agent

`agent.py` runs one small agent cycle with no LLM. It reads the real
checks, picks one safe action, applies it and saves the result:

- OBSERVE: version, tests (with a test cache keyed by the tool code), one
  skill scan (with a scan cache), README count, version and agent section,
  tools README, docs commands and flags, CHANGELOG history, duplicate skill
  names, skill errors report, skill warnings report, skill folder names
  report, skill tag report, skill tag pairs report, skill clean tags report, skill tool report, skill clean tools report, skill clean authors report, skill clean tool pairs report, skill clean tag pairs report, skill clean dates report, skill clean sizes report, skill clean description lengths report, skill size risks report, skill warning sizes report, skill warning description lengths report, skill warning tag pairs report, skill warning tool pairs report, skill risk warning skills report, skill risky warning sources report, skill risky warning authors report, skill risky warning dates report, skill tool pairs report, skill source report, skill
  date report, skill size report, skill coverage report, skill description
  lengths report, skill source risks report, skill clean sources report,
  skill warning skills report,
  skill warning tags report, skill warning tools report, skill warning
  sources report, skill warning authors report, skill tag risks report,
  skill author risks report, skill tool risks report, skill date risks
  report, skill warning dates report, skill risk warnings report, skill
  warning pairs report, risk report, duplicate
  description report, overview report, agent files index, docs reports,
  memory health, stdlib imports, deps and CI. The scan reports counts by
  error and warning type, risk counts, the high and critical risk skills,
  the duplicate descriptions (at least 30 characters), the tag, tool,
  source, author, date, size and coverage counts, the description length
  groups, the shortest descriptions, the tag pairs that appear together,
  the clean counts by tag, the clean counts by tool, the clean counts by
  author, the tool pairs that appear together, the clean tool pairs that
  appear together, the clean tag pairs that appear together, the clean counts
  by date month, the clean counts by size group, the clean counts by
  description length group,
  the high and critical counts by
  source, the high and critical counts by tag, the high and critical
  counts by author, the high and critical counts by tool, the high and
  critical counts by date month, the high and critical counts by size group,
  the warning count
  groups, the warning counts by size group, the warning counts by description length group, the warning tag pairs and warning tool pairs that appear together, the warning counts by tag, the warning counts by tool, the
  warning counts by source, the warning counts by author, the warning
  counts by date month, the warning counts by risk level, the warning pairs
  that appear together, the skills with
  the most warnings, the high and critical risk skills with warnings, the high and critical risk skills with warnings by source, the high and critical risk skills with warnings by author, the high and critical risk skills with warnings by date month, the empty body skill folders and the
  risk words that can be fixed. The skill files check confirms that
  every skill folder has a readable SKILL.md and the skill bodies check
  confirms that every SKILL.md with front matter has body text. The folder
  list is read once for the duplicate and names reports, and the duplicate
  report reads the risk and description of each duplicate folder. The
  overview report sums up the scan counts, risks, errors and the reports.
- DECIDE: rank actions with rules and the learned success rate. The rate is
  recency weighted, and a scope rate blends with the kind rate by its
  time-weighted tries, so a scope with few or old tries leans on the kind
  rate. The skill errors report, the skill warnings report, the risk report,
  the duplicate description report, the tag report, the tag pairs report,
  the clean tags report, the tool report, the clean tools report, the
  tool pairs report, the clean authors report, the clean tool pairs report,
  the clean tag pairs report, the clean dates report, the clean sizes report, the clean description lengths report, the size risk report, the warning sizes report, the warning description lengths report, the warning tag pairs report, the warning tool pairs report, the risk warning skills report, the risky warning sources report, the risky warning authors report, the risky warning dates report, source report, the date report, the size report, the coverage report, the
  description length report, the source risk report, the clean sources
  report, the warning skills report, the warning tags report, the warning tools report, the warning
  sources report, the warning authors report, the tag risk report, the
  author risk report, the tool risk report, the date risk report, the
  warning dates report, the risk warnings report, the warning pairs report
  and the overview report wait until safe skill fixes and risk word fixes
  are done, so they show the
  state after fixes.
  The folder names report skips
  folders already in the duplicate report. The tag report is written once
  ten or more different tags exist and shows the top 50 tags. The tag pairs
  report is written once 100 or more skills exist, a skill has tags and
  three or more tag pairs exist, and shows the top 20 tag pairs by skill
  count with share of tagged skills. The clean tags report is written once
  100 or more skills exist and ten or more tags have clean skills, and
  shows the top 20 tags by clean skill count with total skills and clean
  share. The tool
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
  report is written once 100 or more skills exist, a clean skill has a date
  and three or more months have clean skills, and shows the top 20 months
  by clean skill count with total skills and clean share. The clean sizes
  report is written once 100 or more skills exist, a clean skill has a
  readable file and skills fall into two or more size groups, and shows the
  top 20 size groups by clean skill count with total skills and clean share.
  The clean description lengths report is written once 100 or more skills
  exist, a clean skill has a description and skills fall into two or more
  description length groups, and shows the top 20 description length groups
  by clean skill count with total skills and clean share. The size risk
  report is written once 100 or more skills exist, a high or critical skill
  has a readable file and skills with high or critical risk fall into two or
  more size groups, and shows the top 20 size groups by high or critical
  count with total skills and risk share. The warning sizes report is
  written once 100 or more skills exist, a skill with warnings has a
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
- ACT: safe skill fixes (`--fix`), risk words (`safe` and `none` become
  `low`), README skill count, README version, tools README table, docs
  flags (a typo becomes the closest real flag), CHANGELOG date, CHANGELOG
  order (newest version first), write `.agent/duplicate-skills.md` (a
  review list of folders with the same cleaned name, with risk and
  description; it never deletes skills), write `.agent/skill-errors.md` (a
  review list of skills with errors; it never edits skills), write
  `.agent/skill-warnings.md` (warning counts by type), write
  `.agent/skill-names.md` (a review list of folders whose name is not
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
- LEARN: update `.agent/memory.json`. A failure streak counts failures in a
  row, resets on success and expires after 7 days without a new failure.
  After two failures of the same action and
  scope, the action is blocked for a cooldown (24 hours, then doubles after
  each new failure up to 7 days). While the top action is blocked, the agent tries the next best
  one. After the cooldown it retries once. A success clears the block.
  Outcomes older than 30 days fade with a 30-day half-life, so an idle
  action drifts back to the neutral rate. A win that changed nothing counts
  half in the recency rate, so real fixes weigh more than no-op wins. A
  no-op win also counts half toward time-weighted tries, so confidence,
  exploration and scope rate blending treat it as weaker evidence. The
  average action time uses the same recency and time weights on successful
  outcomes that changed something, so one old slow, failed or no-op run
  no longer slows a scope forever. The recent average action time uses the
  last 10 changed wins with no decay. The near-tie rank uses one time
  snapshot, so tiny clock drift cannot break a tie.
  History keeps the action title, whether it changed anything and how many
  seconds it took, and marks actions picked while a higher one was blocked
  or on a near tie with fewer tries. The memory health check checks the
  history fields, the last observation fields, the scope last dates, the
  streak against losses and the block since date too, and `compact_memory`
  drops entries with bad fields, clears bad dates, caps streaks and drops a
  bad observation snapshot. `status` shows the memory health, the overall
  confidence and the explore confidence with weighted tries, the explore
  margin with base, uncertainty and trend when active, the last run time, the overall average
  action time, the recent average action time, the slowest action kind by average time, the fastest action kind by average time, the best action kind by rate and tries, the worst action kind by rate and tries, the best trend action kind by recent rate minus overall rate, the worst trend action kind by recent rate minus overall rate, the slowest action scope by average time, the fastest action scope by average time, the best action scope by rate and tries, the worst action scope by rate and tries, the best trend action scope by recent rate minus overall rate, the worst trend action scope by recent rate minus overall rate, the best recent action kind by recent rate and tries, the worst recent action kind by recent rate and tries, the best recent action scope by recent rate and tries, the worst recent action scope by recent rate and tries, the slowest recent action kind by recent average time, the fastest recent action kind by recent average time, the slowest recent action scope by recent average time, the fastest recent action scope by recent average time, the recent confidence with weighted tries and recent win rate
  with wins and tries for each kind and scope, the explored wins and tries,
  the overall recent wins, rate and outcome letters over the last 10 outcomes,
  the recent trend against the overall hit rate, the no-op win count for
  each kind and scope, the average action time
  for each kind and scope, the retry time for active
  blocks, the number of checks ok out of all checks,
  the failed check names, and `no-op` for a success that changed nothing.
  Recent outcomes use `W` for a win, `N` for a no-op win and `L` for a
  loss. A block whose cooldown ended more than 7 days ago is flagged by
  `memory_health` and dropped by `compact_memory`. The report line counts
  only active blocks. Every real run keeps a small observation snapshot in
  memory, with the checks total and the docs report, risk report, duplicate
  description report, overview report, tag report, tool report, source
  report, date report, size report, coverage report, description length
  report, source risk report, clean sources report, clean authors report,
  clean tool pairs report, clean tag pairs report, clean dates report, clean sizes report, clean description lengths report, size risk report, warning sizes report, warning description lengths report, warning tag pairs report, warning tool pairs report, risk warning skills report, risky warning sources report, risky warning authors report, risky warning dates report, tag
  pairs report, clean tags report, clean tools report, tool pairs report, warning skills report, warning tags report,
  warning tools report, warning sources report, warning authors report, tag
  risk report, author risk report, tool risk report, date risk report,
  warning dates report, risk warnings report and warning pairs report
  state too.

```bash
python tools/agent.py run
python tools/agent.py run --dry-run
python tools/agent.py run --json
python tools/agent.py run --refresh-scan
python tools/agent.py run --tests-timeout 600
python tools/agent.py status
python tools/agent.py reset-memory
```

The memory file is `.agent/memory.json` in the repo root. `--root DIR`
runs against another folder. `status` shows the last action title, the
overall confidence, the explore confidence with weighted tries, the
explore margin with base, uncertainty and trend when active, the last run time, the overall
average action time, the recent average action time, the slowest action kind by average time, the fastest action kind by average time, the best action kind by rate and tries, the worst action kind by rate and tries, the best trend action kind by recent rate minus overall rate, the worst trend action kind by recent rate minus overall rate, the slowest action scope by average time, the fastest action scope by average time, the best action scope by rate and tries, the worst action scope by rate and tries, the best trend action scope by recent rate minus overall rate, the worst trend action scope by recent rate minus overall rate, the best recent action kind by recent rate and tries, the worst recent action kind by recent rate and tries, the best recent action scope by recent rate and tries, the worst recent action scope by recent rate and tries, the slowest recent action kind by recent average time, the fastest recent action kind by recent average time, the slowest recent action scope by recent average time, the fastest recent action scope by recent average time, the recent confidence with weighted tries and recent
win
rate with wins and tries for each kind and scope, the explored wins and
tries, the overall recent wins,
rate, outcomes and trend, the overall no-op win count and the no-op win count for each
kind and scope, the learned rate, confidence, failure
streak, last five outcomes (`W` win, `N` no-op win, `L` loss) and average
action time and recent average action time for each action kind and scope,
with kinds and scopes sorted by tries from most to fewest, the retry time
for active blocks, the number of checks ok out of all checks and the failed check names
from the last observation. The duplicate report is `.agent/duplicate-skills.md`, the
skill errors report is `.agent/skill-errors.md`, the skill warnings report
is `.agent/skill-warnings.md`, the skill names report is
`.agent/skill-names.md`, the skill tag report is `.agent/skill-tags.md`, the
skill tag pairs report is `.agent/skill-tag-pairs.md`, the
skill clean tags report is `.agent/skill-clean-tags.md`, the
skill clean tools report is `.agent/skill-clean-tools.md`, the
skill clean authors report is `.agent/skill-clean-authors.md`, the
skill clean tool pairs report is `.agent/skill-clean-tool-pairs.md`, the
skill clean tag pairs report is `.agent/skill-clean-tag-pairs.md`, the
skill clean dates report is `.agent/skill-clean-dates.md`, the
skill clean sizes report is `.agent/skill-clean-sizes.md`, the
skill clean description lengths report is `.agent/skill-clean-description-lengths.md`,
the skill size risk report is `.agent/skill-size-risks.md`, the
skill warning sizes report is `.agent/skill-warning-sizes.md`, the
skill warning description lengths report is `.agent/skill-warning-description-lengths.md`, the
skill warning tag pairs report is `.agent/skill-warning-tag-pairs.md`, the
skill warning tool pairs report is `.agent/skill-warning-tool-pairs.md`, the
skill risk warning skills report is `.agent/skill-risky-warning-skills.md`, the
skill risky warning sources report is `.agent/skill-risky-warning-sources.md`, the
skill risky warning authors report is `.agent/skill-risky-warning-authors.md`, the
skill risky warning dates report is `.agent/skill-risky-warning-dates.md`, the
skill tool pairs report is `.agent/skill-tool-pairs.md`, the
skill tool report is `.agent/skill-tools.md`, the skill source report is
`.agent/skill-sources.md`, the skill date report is
`.agent/skill-dates.md`, the skill size report is `.agent/skill-sizes.md`,
the skill coverage report is `.agent/skill-coverage.md`, the skill
description length report is `.agent/skill-description-lengths.md`, the
skill source risk report is `.agent/skill-source-risks.md`, the skill clean
sources report is `.agent/skill-clean-sources.md`, the skill
warning skills report is `.agent/skill-warning-skills.md`, the skill
warning tags report is `.agent/skill-warning-tags.md`, the skill
warning tools report is `.agent/skill-warning-tools.md`, the skill
warning sources report is `.agent/skill-warning-sources.md`, the skill
warning authors report is `.agent/skill-warning-authors.md`, the skill
tag risk report is `.agent/skill-tag-risks.md`, the skill author risk
report is `.agent/skill-author-risks.md`, the skill tool risk report is
`.agent/skill-tool-risks.md`, the skill date risk report is
`.agent/skill-date-risks.md`, the skill warning dates report is
`.agent/skill-warning-dates.md`, the skill risk warnings report is
`.agent/skill-risk-warnings.md` and the skill warning pairs report is
`.agent/skill-warning-pairs.md` (all committed). `.agent/README.md` is the index
of the agent files once two or more reports exist. The one-line report
looks like:

```text
agent: Write agent index · hit rate 100% (135/135) · 0 blocked
```

## Tests

```bash
python tools/test_tools.py
```

The tests build small temp folders with good and broken skills. They do not
touch the real library. They also test the repo agent on small temp folders.

## Speed

All tools read only the front matter of each `SKILL.md`. They parse it by
hand, with no YAML library. The reader takes the first 4 KB of each file
(99.9% of front matter fits there) and reads more only when needed. On 16,220
skills, `check_skills.py` runs in about 2-4 seconds. The repo agent gets the
current state and the fix plan from one scan, and saves the result in
`.agent/scan-cache.json` (not committed) keyed by the size and time of every
`SKILL.md`, so a repeat cycle skips the scan when nothing changed. A cold
dry run skips the fingerprint pass, and `--refresh-scan` saves a fresh cache
after the scan. The test cache in `.agent/test-results.json` (not committed)
is keyed by the size and time of every `tools/*.py` file and lasts 24 hours,
so a code change runs the tests again and an unchanged repo reuses the last
result.
