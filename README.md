# Skills

Agent skills collected by the Capy crew. One folder per skill, with a
`SKILL.md` inside. 16,220 skills in total.

## Layout

```
skills/
├── 007/
│   └── SKILL.md
├── 100x/
│   └── SKILL.md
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
