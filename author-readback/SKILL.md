---
name: author-readback
description: Summarize only this conversation into compendium section order with LOCKED, DRAFT, or OPEN tags. May read the existing project compendium to flag overwrite risks the user did not explicitly update. Chat only. Never write files. Never run the author-compendium write workflow. Triggers include readback, summary of changes, preview canon, check the summary, what would go in the bible, overwrite risk, and P-readback.
---

# Author Readback

Summarize this conversation. Compare it to the on-disk bible if one exists. Then stop.

Load `/home/workdir/.grok/skills/author-compendium/references/slug-and-format.md` for headings, tags, slug, include/exclude, and voice. Do not keep a second copy of that list here.

## Hard rules

- Use this conversation plus, if present, the single project file `/home/workdir/artifacts/<slug>-compendium.md`.
- Do not write, patch, or create any file.
- Do not append project memory.
- Do not read the changelog, `canon.md`, outlines, `AGENTS.md`, or project memory.
- Do not read other Grok conversations. They are invisible.
- Do not run the author-compendium write workflow.

If the user asks for "everything we ever said" across chats, say that limit once and summarize this conversation only.

If they then want a bible written, tell them to invoke author-compendium. Do not switch into a write.

## When this is the job

User wants a classified recap of this chat, and a check of what a persist would clobber, before any bible run.

Not this skill — ads, tweets, reviews, or "write the bible now."

## Project title and file

Use the title if the user named it in this conversation. Else, if exactly one `*-compendium.md` exists in artifacts, use that title and file. If two or more, ask which project. Do not invent a title.

## Precedence inside this chat

Highest wins when two statements in this conversation conflict.

1. Explicit correction in a later user message.
2. Other decisions the user made in this conversation.
3. Assistant proposals the user accepted here (yes, do it, lock that, use that version).
4. Unaccepted assistant speculation — never mark `LOCKED`. Put it under `DRAFT` or omit it.

Later beats earlier. Distill the surviving wording only.

Standing persist instructions ("change X to Y", "drop X", "ignore X from now on") count as explicit updates. Workshop framing does not — including "for this conversation", "just exploring", "what if we tried".

## Existing bible (read only)

If the named compendium exists, read the whole file.

Do not merge its lines into the recap as if this chat decided them. The recap is still this conversation.

Use the file only to build **Overwrite risks**.

## Overwrite risks

List every existing bible line that a compendium write would replace, drop, or materially rewrite, unless this conversation already gave a standing instruction to update or ignore that line.

Skip

- facts this chat explicitly updated, replaced, or dropped
- facts the user explicitly said to ignore from now on (standing, not session-only)
- lines the incoming recap does not touch

Do not skip

- clashes the user framed only as a trial for this conversation
- old `LOCKED` or `DRAFT` lines this chat contradicted without saying to change them
- incoming wording that would silently replace a more specific old rule

For each risk — old line, incoming line, section. Short. If none, write `none`.

## Workflow

1. Resolve title. Read the named compendium if it exists. Read nothing else on disk.
2. Sort this conversation into the format headings.
3. Build overwrite risks from file vs this chat.
4. Reply in chat.
5. Stop. No file. No save.

## Output shape

First line — source is this conversation, plus the named compendium if it was read.

Then the format headings, in order.

Then **Overwrite risks**.

Tag the block or each bullet. Short entries.

**Decision queue** is only items this conversation left to accept or reject. Remind them that persisting still requires author-compendium.

## What not to do

- Mark editor advice `LOCKED` because it was plausible.
- Write the bible after the recap.
- Invent names, sites, or math to fill a heading.
- Treat the changelog as canon or as a source.
- Treat "for this conversation" as a standing update or ignore.
