# Changelog

All notable changes to this repo.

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
