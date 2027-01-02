---
name: Genu1lyGenu1__claude-skill-port
description: Ports Claude Agent Skills (SKILL.md folders) from GitHub or a local folder into Freebuff skills. Use when the user gives a skill URL, repo or folder and asks to convert, import or port it for Freebuff.
---

# Port a Claude skill to Freebuff

A Claude skill is a folder with `SKILL.md` (YAML frontmatter plus Markdown) and optional files in `scripts/`, `references/` and `assets/`.
A Freebuff skill has four parts: `name`, `description`, `instructions` and `files`.
Port means: read the Claude skill, keep its behavior, and rewrite it for Freebuff tools. Do not change what the skill does.

## Step 1 — Get the source

Find the skill folder from what the user gave you:

- GitHub `tree` or `blob` URL: change the host and drop `tree`/`blob`:
  `https://github.com/OWNER/REPO/tree/BRANCH/PATH` becomes
  `https://raw.githubusercontent.com/OWNER/REPO/BRANCH/PATH/SKILL.md`
- Plain repo URL: list folders with
  `https://api.github.com/repos/OWNER/REPO/contents/PATH` (use `read_url`).
  Look in `skills/`, `.claude/skills/` and the repo root. If it holds many skills, port each one the user names. If the user names none, list them and ask.
- Local folder: use `list_directory` and `read_files`.
- No network or a private repo: ask the user to paste `SKILL.md`.

Read `SKILL.md`, then read each file that its body points to.

## Step 2 — Read the frontmatter

Note these fields: `name`, `description`, `allowed-tools`, `license`, `compatibility`, `metadata`, `when_to_use`.
`allowed-tools`, `model` and `when_to_use` do not exist in Freebuff skills. Merge `when_to_use` into the description and drop the rest.

## Step 3 — Build the four Freebuff fields

**name**: 1 to 64 characters. Use only lowercase letters, numbers and single hyphens. No leading or trailing hyphen. If the source name is valid, keep it. Remove `claude` or `anthropic` only if the user asks.

**description**: 1 to 1024 characters. One to three sentences: what the skill does, when to use it, and the words the user will type. No XML tags or angle brackets.

**instructions**: the `SKILL.md` body, rewritten:
- Replace "Claude" and "Anthropic" with "the agent" or "you".
- Replace Claude tool names with Freebuff tools. Read `references/format-map.md` for the table.
- Replace "read the file with bash" or "use the Read tool" with the Freebuff call, for example "use `read_files`".
- Keep step order, warnings and checks. Keep the body near 500 lines or less. Move long detail into a file and point to it.
- Add a short `## Setup` line if the source lists dependencies or install steps.

**files**: every text file in the source folder except `SKILL.md`, with the same relative paths.
Skip `.git`, `node_modules`, lockfiles, images and other binary files. Write down each skipped file.
If the source has `LICENSE` or `LICENSE.txt`, keep it.

## Step 4 — Check before you save

- `name` and `description` meet the limits in Step 3.
- No `allowed-tools:`, `model:` or `when_to_use:` field is left.
- No leftover "Claude", "Anthropic", `<XML>`, or Claude tool names such as `Read(`, `Write(`, `Edit(`, `Bash(`, `Grep(`, `Glob(`, `WebFetch`, `WebSearch`, `Task(`, `TodoWrite`, `AskUserQuestion`. Plain words like "read the file" are fine.
- Every relative path named in `instructions` exists in `files`.
- No secrets, `.env` files or keys are in the bundle. If you find any, remove them and warn the user.

## Step 5 — Save

Call `cloud_manage_skills` with `action: "save"` and the four fields. Save one skill per call. The user approves each call.
If the save fails, report the error and give the converted skill in the chat so the work is not lost.

## Step 6 — Report

Give a short report:
- source URL or path
- new name and description
- files carried over
- files dropped and why
- any step you could not map to a Freebuff tool, and the closest option you used

Tell the user to test it with one of the trigger phrases in the description.

## Rules

- Do not invent steps or behavior that the source does not have.
- Keep the skill's purpose, examples and quality rules.
- If a source step needs a tool Freebuff does not have, keep the step and give the closest Freebuff option. Say so in the report.
