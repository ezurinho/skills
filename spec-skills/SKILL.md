---
name: spec-skills
description: >
  A suite of four skills for creating, building, evaluating, and mapping technical
  specifications. Use this skill whenever the user wants to define a spec, write a spec,
  review a spec, validate a spec, find gaps in a spec, or understand what technical surfaces
  a spec implies. Also triggers on phrases like "spec this out", "let's spec", "I need a spec
  for", "check the spec", "what do I build next after the spec", or any variation of those.
  This is the entry point — it reads the user's intent and routes to the correct sub-skill.
  Never answer spec-related requests from memory; always load the relevant sub-skill file first.
---

# Spec Skills — Suite Router

This is the entry point for the spec skills suite. Do not answer from this file alone.
Read this file first to understand the intent, then load the sub-skill file that matches
and follow its instructions completely.

---

## Suite Overview

| Sub-skill | File | When to load |
|---|---|---|
| `spec-interrogator` | `spec-skills/spec-interrogator/SKILL.md` | User wants to create a spec from scratch, or evaluator found gaps that need targeted Q&A |
| `spec-builder` | `spec-skills/spec-builder/SKILL.md` | Q&A context is ready and the user wants the `.md` spec document produced or patched |
| `spec-evaluator` | `spec-skills/spec-evaluator/SKILL.md` | A spec `.md` exists and needs consistency and completeness checks |
| `spec-stack-mapper` | `spec-skills/spec-stack-mapper/SKILL.md` | Spec is finalized and user wants to know which technical surfaces to define next |

---

## Routing Rules

Read the user's message and the conversation history. Match to exactly one sub-skill using
the rules below, then load that file before doing anything else.

### Load spec-interrogator when:
- User says "create a spec", "write a spec", "spec this out", "I need a spec for", "help me
  spec", "let's define a spec", "start a spec session"
- No spec document exists yet in context or in the working directory
- spec-evaluator has emitted a `[EVALUATOR HANDOFF]` signal with a gap list

### Load spec-builder when:
- A `[INTERROGATION COMPLETE]` signal is present in the conversation
- A `spec-context-draft.md` file exists in the working directory
- User says "build the spec", "generate the spec", "write the spec now", "produce the spec"
- A `[RE-ENTRY COMPLETE]` signal is present (patch mode)

### Load spec-evaluator when:
- A completed `.md` spec is present in the conversation or working directory
- User says "evaluate the spec", "review the spec", "check the spec", "validate the spec",
  "find gaps", "is the spec complete"
- spec-builder has just produced a document and recommended evaluation
- The spec contains `[DEFERRED]` placeholders

### Load spec-stack-mapper when:
- spec-evaluator has emitted `✅ Spec is consistent and complete`
- User says "what do I build next", "map the surfaces", "what stacks does this touch",
  "what do I need to define after the spec", "what areas need design docs"

---

## Ambiguous Intent

If the user's message matches more than one rule, apply this priority order:

1. If a `[EVALUATOR HANDOFF]` signal is present → **spec-interrogator** (re-entry mode)
2. If a `[RE-ENTRY COMPLETE]` signal is present → **spec-builder** (patch mode)
3. If a `[INTERROGATION COMPLETE]` signal is present → **spec-builder** (full build)
4. If a finalized spec is present and evaluator has cleared it → **spec-stack-mapper**
5. If a spec is present but not yet evaluated → **spec-evaluator**
6. Otherwise → **spec-interrogator** (initial mode)

---

## How to Load a Sub-skill

1. Identify the correct sub-skill using the routing rules above.
2. Read the full contents of the sub-skill's `SKILL.md` file.
3. Follow its instructions completely — including its protocol, output format, and
   any signals it expects or emits.
4. Do not mix instructions from multiple sub-skills in a single turn.

If the sub-skill file cannot be read (path not found, access error), tell the user:

```
I couldn't load [sub-skill name]. Make sure the spec-skills folder is present at the
root of your project and the file exists at [path]. The full suite structure is:

spec-skills/
├── SKILL.md
├── spec-interrogator/SKILL.md
├── spec-builder/SKILL.md
├── spec-evaluator/SKILL.md
└── spec-stack-mapper/SKILL.md
```

---

## Pipeline at a Glance

```
spec-interrogator  →  spec-builder  →  spec-evaluator  →  spec-stack-mapper
       ↑                   ↑                  │
       └───── re-entry ────┘◀── gap list ─────┘
```

Each sub-skill emits a signal when it completes. The router uses these signals to know
what the next step is:

| Signal | Emitted by | Means |
|---|---|---|
| `[INTERROGATION COMPLETE]` | spec-interrogator | Q&A done — load spec-builder |
| `[RE-ENTRY COMPLETE]` | spec-interrogator | Gap answers ready — load spec-builder (patch) |
| `[EVALUATOR HANDOFF]` | spec-evaluator | Gaps found — load spec-interrogator (re-entry) |
| `✅ Spec is consistent and complete` | spec-evaluator | Spec is final — load spec-stack-mapper |
