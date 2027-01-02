---
name: setup-xhon-skills
description: "Configure a project for Xhon engineering skills — .gitignore exclusions, git branch workflow, dev branch, worktree isolation disabled. Run once per project before first use of the other skills."
disable-model-invocation: true
---

# Setup Xhon Skills

Scaffold the per-project configuration that Xhon engineering skills assume:

- **.gitignore** — coding agent artifacts that should not be tracked in version control
- **Worktree isolation** — disable background worktree isolation for solo sequential workflows
- **xhon-workflows skill** — write a CLAUDE.md pointer so the agent loads engineering policies before wayfinder, grilling, implement, and related skills
- **dev branch** — the integration branch all feature branches originate from

This is a prompt-driven skill, not a deterministic script. Explore, present what you found, confirm with the user, then write.

## Process

### 1. Explore

Look at the current project to understand its starting state. Read whatever exists; don't assume:

- `<project>/.gitignore` — does it exist? Which of these entries are already present: `.agents/`, `.claude/`, `CLAUDE.md`, `docs/agents/`, `skills-lock.json`?
- `<project>/.claude/settings.local.json` — does it exist? Does it already set `worktree.bgIsolation` to `"none"`?
- `<project>/CLAUDE.md` — does it exist? Does it already contain an `## Xhon engineering policies` heading with the pointer?
- `git rev-parse --verify dev` — does the `dev` branch already exist?
- `git rev-parse HEAD` — is this a fresh repo with no commits yet? (If so, branch creation is skipped.)

### 2. Present findings and confirm

Summarise what's already in place and what will be added. One short summary, then ask:

> Proceed with these changes?

Lead with the list of changes so the user can accept in a word. Don't proceed without confirmation.

### 3. Apply

#### .gitignore

Read `<project>/.gitignore` if it exists. Append only the entries that aren't already present (exact line match):

```gitignore
# Coding agent artifacts
.agents/
.claude/
.scratch/
CLAUDE.md
CONTEXT.md
docs/agents/
docs/research/
skills-lock.json
```

If `.gitignore` does not exist, create it with the entries above.

#### Worktree isolation

Read `<project>/.claude/settings.local.json` if it exists. If `worktree.bgIsolation` is not already set to `"none"`, merge it into the existing JSON (preserve all other settings, only add or update the `worktree` key):

```json
{
  "worktree": {
    "bgIsolation": "none"
  }
}
```

If `.claude/settings.local.json` does not exist, create it with the content above.

Briefly explain the trade-off to the user: with `bgIsolation: "none"`, parallel background tasks that touch the same files can conflict — but for sequential workflows (wayfinder, spec, tickets, implement one at a time), this risk doesn't apply.

#### xhon-workflows skill

Write the pointer to CLAUDE.md. Read `<project>/CLAUDE.md`. If it does not already contain an `## Xhon engineering policies` heading, append:

```markdown
## Xhon engineering policies

Before executing any engineering skill (`/wayfinder`, `/grilling`, `/grill-with-docs`,
`/implement`, `/to-spec`, `/to-tickets`, `/code-review`) or any git branch operation
(`git checkout -b`, `git merge`, `git rebase`, `git branch -d`), invoke `/xhon-workflows`
first. It loads this repo's branching strategy, merge gates, wayfinder-git integration,
and quality standards — apply its policies when executing the target skill.
```

If the `## Xhon engineering policies` section already exists, skip and report "Xhon engineering policies pointer already present."

If `CLAUDE.md` does not exist, create it with a `# <project-name>` heading (infer the name from the directory name), followed by the section above.

**Prerequisite:** the `xhon-workflows` skill must be installed in the agent's skill registry (alongside the other Xhon skills). This setup step only writes the pointer — it does not install the skill itself. If `xhon-workflows` is not yet installed, remind the user to install it first.

#### dev branch

```bash
cd <project> && git checkout -b dev
```

Skip if `dev` already exists, or if the repo has no commits yet (fresh repo — the first commit will land on `dev`).

### 4. Done

Report what was changed:

- `.gitignore` — [created / appended N entries / already complete]
- Worktree isolation — [created settings.local.json / added bgIsolation key / already set]
- `CLAUDE.md` — [created / appended Xhon engineering policies pointer / already present]
- `dev` branch — [created / already existed / skipped — fresh repo]

Mention that the agent will now load `xhon-workflows` before any git branch operation, wayfinder, grilling, implement, to-spec, to-tickets, and code-review. Re-running this skill is safe — each step checks before writing.
