# Skills

Agent skills collected by the Capy crew. One folder per skill, with a
`SKILL.md` inside. 16,220 skills in total.

Current version: 1.3.0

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

Use `tools/find_skill.py` to search by word, risk, tag or author:

```bash
python tools/find_skill.py security
python tools/find_skill.py "code review" --limit 5
python tools/find_skill.py --risk critical --tag security
python tools/find_skill.py --author renat
```

Add `--json` for machine-readable output. Use `--limit 0` to show every
match. The default limit is 20. See `tools/README.md` for all flags.

Count skills by risk and tag with `--counts`:

```bash
python tools/find_skill.py --counts
python tools/find_skill.py --risk critical --counts --top 10
```

List tags with counts, or list the skills that have a tag:

```bash
python tools/list_by_tag.py
python tools/list_by_tag.py security
python tools/list_by_tag.py web api --risk high
```

## Check the library

Use `tools/check_skills.py` to check every `SKILL.md`:

```bash
python tools/check_skills.py
python tools/check_skills.py --summary
python tools/check_skills.py --fix --dry-run
python tools/check_skills.py --fix
```

It prints a short summary with counts, errors and warnings. It exits with
code 1 when it finds errors. Add `--show 20` to list the first issues.

Add `--fix` to fix safe issues in place: name from folder, description on one
line, and risk in lowercase. Use `--dry-run` first to see what would change.
Add `--summary` for counts by type only. Add `--csv` for a CSV report of
counts by type. See `tools/README.md` for details.

To run the tests:

```bash
python tools/test_tools.py
```

## Repo agent

This repo has its own small agent. It has no LLM and is not a chatbot. It
runs one loop:

- OBSERVE: read the real repo state (version, tests, `check_skills.py`
  results, README counts, tools docs, stdlib imports, deps and CI).
- DECIDE: rank actions with simple rules and the learned success rate.
- ACT: apply one safe action: safe skill fixes (`check_skills.py --fix`),
  README skill count, README version or the tools README table.
- LEARN: save the outcome in `.agent/memory.json`. The score uses the
  learned success rate. After two failures of the same action and scope,
  the agent leaves it alone. A success clears the block.

Run one cycle or check the memory:

```bash
python tools/agent.py run
python tools/agent.py run --dry-run
python tools/agent.py run --json
python tools/agent.py status
python tools/agent.py reset-memory
```

Memory file: `.agent/memory.json` (committed). Dry run writes nothing and
does not change memory.

Example report line:

```text
agent: Fix safe skill issues · hit rate 100% (1/1) · 0 blocked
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
