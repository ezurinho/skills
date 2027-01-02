---
name: llmemo
description: Harvest a chat (this conversation or an LLM URL) into an Obsidian wiki page and a memo.
disable-model-invocation: true
argument-hint: LLM chat URL, or this chat
---

# LLMemo

One chat → two vault notes: a **wiki** (compiled knowledge) and a **memo** (this session). Vault path, Title Case names, `[[wikilinks]]`, and index notes live in the `obsidian-vault` skill — read it before any search or write.

Write wiki and memo in the language of the user's turns.

## 1. Transcript

Two sources. Pick one; do not mix.

**This chat** — no URL, or the user says this conversation / current chat / этот чат. The thread in context *is* the source. If early turns have fallen out of the window, recover them from this session's agent transcript before harvesting. Skip [fetch.md](fetch.md).

**URL** — a link to an LLM thread. Follow [fetch.md](fetch.md): parse the thread with `/use-browser`. A pasted transcript is enough: skip fetch.

Done when no turn is missing. A login wall, captcha, truncated SPA, or search-results page is not a transcript — stop and ask for a share link or a paste. Do not harvest from a partial page.

## 2. Harvest

Inventory every turn (leftover chitchat = noise):

- topic, 2–3 synonyms, one distinctive tool or name
- concepts and claims
- source URLs
- Q&A pairs
- procedures with outcomes
- dead ends

Done when every turn is classified. The inventory stays in working state — not a third vault file.

Redact secrets (keys, passwords, tokens). They never enter wiki or memo.

Two unrelated topics: ask which wiki to update; default is the dominant one.

## 3. Locate the wiki

Search the vault by filename and by content using the topic, the synonyms, and the distinctive name. Read every plausible candidate.

Done when one existing wiki is chosen, or none exists (zero unread candidates). Two equally good fits: ask. Prefer updating a broader existing page over minting a near-duplicate.

## 4. Wiki

Neither file is a transcript dump. Before writing, read [templates.md](templates.md).

**New:** create `{Topic}.md`. Add it to an existing related `* Index` note if one exists; do not create an index for a single page.

**Existing — reconcile.** Every harvested concept, claim, and source is one of: merged into the wiki, **already-known**, or a **conflict**. Do not silently overwrite the wiki on a conflict. Do not re-paste already-known answers into the wiki.

Done when the inventory has no unclassified knowledge items, the wiki uses `[[wikilinks]]`, and related notes will include the memo (pick the memo filename now).

## 5. Memo

One file: `{Topic} Memo YYYY-MM-DD.md`.

- **Digest** — general questions: résumé of each Q and A
- **Manual** — installs, debugging, package work: reusable happy path
- Both, if the thread mixed them
- **Timeline** — always: the path actually walked, including failures, each step → result
- **Already known** — questions the wiki already answered (quote the wiki heading)
- **Conflicts** — chat vs wiki, unresolved

Omit empty Already known / Conflicts / Manual / Digest. Timeline stays.

Done when every harvested Q&A or procedure is in digest and/or manual, the timeline accounts for every procedural step including dead ends, and already-known/conflicts match step 4.

Link wiki ↔ memo with `[[wikilinks]]`. For this-chat runs, Source is this conversation, not an LLM share URL.

## 6. Hand back

Paths written. Wiki created vs updated. Paste **Already known** and **Conflicts** in the reply so they are visible without opening the memo.
