---
name: author-compendium
description: Maintain a living fiction-project compendium in artifacts as slug-compendium.md and a separate non-canon changelog. Incremental only — current chat plus existing project files and project memory. Alert forgotten contradictions. Newer explicit user decisions override older file lines. Cannot read other Grok conversations. Triggers include compendium, world bible, canon file, lock this, update the bible, write the compendium, and P-compendium.
---

# Author Compendium

Keep one living canon file per fiction project. Overwrite that file in place. Do not fork a second bible. Keep a separate changelog that is not canon.

Load `references/slug-and-format.md` for headings, tags, slug, include/exclude, and voice. Load `references/changelog.md` before writing the changelog.

## Hard limit (do not lie)

This skill cannot read other Grok conversations. There is no transcript store and no project-chat API.

A run may use only

- the current conversation
- files already under `/home/workdir/artifacts`
- project memory (`/home/workdir/.grok/project_memory.md` and `artifacts/.grok/project_memory.md` if present)

Do not use `*-compendium-changelog.md` as a source of story facts.

Chats that never got written into a file are invisible. Say this once if the user asks for "everything we ever said." Then work from what exists.

## When to load

Load on compendium, world bible, canon bible, P-compendium, lock this, update the bible, refresh canon, or when the user asks to persist world, system, or character decisions to the project file.

Do not load for a single tweet, ad, or review digest that does not change canon.

Do not load for a preview of what would change. That is author-readback (readback, summary of changes, preview canon, overwrite risk, P-readback). If the user only wants the classified summary in chat, stay on that skill and do not write the bible.

## Output path

Always write

`/home/workdir/artifacts/<project-slug>-compendium.md`

Slug rules are in `references/slug-and-format.md`.

Also append the matching changelog

`/home/workdir/artifacts/<project-slug>-compendium-changelog.md`

Never write the bible only in chat. Never put generation scripts next to it. Never store canon only in the changelog.

## Identify the project

Resolve the title before writing.

1. User names the project this run.
2. A single existing `*-compendium.md` in artifacts — keep that slug.
3. Two or more `*-compendium.md` files — ask which project.
4. A clear title in `AGENTS.md`, `AGENTS.project.md`, or project memory.
5. If still unknown, ask. Do not invent "untitled" or reuse another book's slug.

This workspace may already have files with similar names, such as `canon.md`. Treat those as sources. Once the named compendium exists, that named file is the bible. Do not keep two competing bibles. Do not absorb other files into the compendium unless the user requests it. Do not delete other files unless the user says to.

## Sources and precedence

Highest wins when two statements conflict.

1. Explicit correction in the current user message ("no, drop that", "change X to Y").
2. Other standing decisions the user made in this conversation.
3. Assistant proposals in this conversation that the user accepted ("yes", "do it", "lock that", "use that version").
4. `LOCKED` lines in the existing named compendium.
5. `DRAFT` lines in the existing named compendium.
6. Other artifact notes (`canon.md`, outlines, sheets).
7. Project memory.
8. Unaccepted assistant speculation — do not promote it to `LOCKED`. You may list it under `OPEN` or omit it.

Same-rank ties — later in the current conversation beats earlier. Dated memory or compendium lines — newer date beats older.

User fiction-canon beats skill flavor text. Do not import another project's rules into a book that does not use them.

Do not treat workshop framing as a standing decision. "For this conversation", "just exploring", "what if we tried" does not update the bible and does not mean ignore the old line.

## Forgotten contradictions

Before writing, diff this conversation against the existing named compendium.

Alert the user in chat when an incoming line would replace, drop, or rewrite an existing fact the user did not already give a standing instruction to update or ignore.

Do not alert for

- facts this conversation explicitly updates, replaces, or drops
- facts the user explicitly said to ignore from now on
- lines the incoming run does not touch

Do alert for

- old lines this chat contradicted without saying to change them
- clashes framed only as a trial for this conversation
- incoming wording that would silently replace a more specific old rule

On an alerted clash, keep the existing line in the file. Put the incoming wording in the chat reply and, if useful, under `OPEN` or Decision queue. Log `Held` in the changelog.

Explicit standing updates still overwrite. Log `Updated` or `Overwrote`.

## Workflow

1. Resolve project title and slug.
2. Read the entire existing `<slug>-compendium.md` if it exists. If not, read `canon.md` and any other world notes in artifacts. Do not read the changelog for facts.
3. Read project memory for project-scoped facts.
4. Gather new decisions from this conversation only. Separate standing persist instructions from workshop-only trials.
5. Build the forgotten-contradiction list.
6. Merge by the precedence list. When replacing a rule the user explicitly changed, delete the old wording. Do not leave both. When the clash is forgotten, keep the old wording.
7. Write a complete bible (full rewrite). Match the existing heading structure if one exists; otherwise use the default skeleton in `references/slug-and-format.md`.
8. Confirm the bible exists at the artifacts path. Do not tell the user it was saved unless that check passed.
9. Append the changelog per `references/changelog.md`. Confirm that file exists.
10. Append one project-memory line — bible path, changelog path, and date only. Do not dump the bible into memory.

If the user only changed one rule, still rewrite the whole bible so the on-disk copy is consistent.

## Voice inside the bible

Plain rules. Short entries. No workshop essay. Status on every section. Decision queue at the end.

If the user has been particular about distinctions, keep the bible in that register, but only as a tone check. The file records the user's world, not editor preferences they did not accept.

## First run vs update

**First run** — say what sources you actually had (this chat, files, memory, nothing else). Build the skeleton. Mark generously `DRAFT`/`OPEN`. Do not pretend older chats were ingested. Create the changelog header and log what was added.

**Update** — in chat, name the rules that changed and list forgotten-contradiction alerts. Then write the full file and append the changelog.

## Chat reply on write

- Rules that changed (added, updated, overwritten).
- Forgotten contradictions held (or `none`).
- Paths of the bible and the changelog.

## What not to do

- Claim you scanned the whole project chat history.
- Create `compendium.md`, `canon2.md`, or a dated copy instead of overwriting the named file.
- Invent math, names, or character bios to fill empty headings.
- Put `LOCKED` on an idea you suggested that the user did not explicitly take.
- Store the entire bible in project memory.
- Copy changelog entries into the bible.
- Overwrite an old line the user did not explicitly change just because this chat workshopped an alternative.
