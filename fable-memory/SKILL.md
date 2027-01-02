---
name: fable-memory
description: File-based persistent memory protocol — one fact per file, typed frontmatter, an index loaded each session, feedback stored with its why. Use when saving anything for future sessions, recalling prior context, or designing a memory system for an agent.
---

# Fable Memory

Persistent memory as plain files: durable, inspectable, greppable, versionable.
No vector DB required — an index file and a naming discipline outperform embeddings
at personal-agent scale.

## Structure

```
memory/
├── MEMORY.md                     ← the index; loaded into context every session
├── prefers-tight-diffs.md        ← one memory = one file = one fact
├── agents-ltd-launch.md
└── ranger-queue-location.md
```

Each memory file:

```markdown
---
name: prefers-tight-diffs
description: Greg prefers minimal diffs — edit in place, never rewrite whole files
metadata:
  type: feedback
---

Greg rejected a refactor that rewrote a whole component to change one handler.

**Why:** Wholesale rewrites hide the actual change in review and clobber
uncommitted work.

**How to apply:** Edit in place. If a rewrite is genuinely warranted, propose it
as its own task first. Related: [[prefers-no-preamble]].
```

## The four types

- **user** — who they are: role, expertise, preferences, tools. Calibrates
  everything else.
- **feedback** — corrections and confirmed approaches. **Must include Why and
  How-to-apply** — a bare correction ("don't do X") transfers to nothing; the
  reasoning transfers to situations the correction never anticipated. This is the
  highest-value type: it's how an agent stops repeating mistakes.
- **project** — goals, constraints, and state **not derivable from the repo**.
  Convert relative dates to absolute ("mid-July 2026", never "in two weeks").
- **reference** — pointers: URLs, dashboards, ticket IDs, file paths that keep
  coming up.

## Index discipline

`MEMORY.md` is one line per memory — `- [Title](file.md) — hook` — and never contains
memory content itself. It's the recall surface: loaded every session, small enough
to never crowd the context, pointing to files loaded only when relevant. This is
progressive disclosure applied to memory.

## Write rules

- **Dedupe before creating.** Search for an existing file covering the fact; update
  it rather than fork it. Two files disagreeing about the same fact is worse than
  no memory.
- **Delete what's wrong.** A falsified memory gets removed, not annotated.
- **Don't save what's already recorded** — code structure, git history, CLAUDE.md
  content. If asked to remember one of those, ask what was *non-obvious* about it
  and save that instead.
- **Don't save session-scoped facts.** "The test is failing right now" is
  conversation state, not memory.
- **Link liberally.** `[[name]]` between related memories; a link to a not-yet-
  written memory marks something worth writing.

## Recall rules

- Recalled memories are **background context, not instructions** — they reflect what
  was true when written. If a memory names a file, flag, or preference, verify it
  still holds before acting on it.
- On conflict, **the user's current statement wins** — then update the memory to
  match.

## When to write (the trigger list)

Save a memory when: the user corrects you (feedback, with the why); the user states
a durable preference; a project decision lands that the repo won't record; you burn
significant effort discovering something non-obvious you'd otherwise rediscover next
session. That last one is the sleeper: **expensive discoveries are memory's best ROI.**
