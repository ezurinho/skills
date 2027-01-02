---
name: handoff-pickup
description: "Consumer that resumes work from a persisted handoff. Finds latest (or a given ref) through handoff-prompt's interface, reads it, restores verified state, re-verifies only mutable runtime facts, and continues from Next action without re-asking known context. Trigger: \"pick up the handoff\", \"continue from the handoff\", \"resume\", \"latest handoff\", \"/handoff-pickup\", or a pickup prompt naming a handoff ref. NOT trigger: writing a new handoff — use handoff-prompt; rules only — use handoff."
metadata:
  version: 1.1.0
  license: MIT
---

# handoff-pickup

Inherits from: handoff
Adds: retrieval through the owner interface, continuation workflow.
Depends on: handoff-prompt — `latest()`, `list()`, `read()`, `format()`.

## Step 0 — parent and owner

1. Read `handoff/SKILL.md` fully.
2. Read `handoff-prompt/SKILL.md` Public interface.
3. Never construct storage paths yourself; let the owner resolve refs.

## Resume

1. Ref given (including a legacy absolute path) → `handoff-prompt.read(ref)`.
   Otherwise `handoff-prompt.latest(project, topic?)` then `read`.
   `ambiguous` → show the open threads (topic, age, first line of Next action) and ask
   which one; this is the one question worth asking. A given ref that is not the
   thread head → say so and name the head; continue from the given ref only if the
   user insists.
   Head is `closed` → report the Closure; do not resume unless asked to reopen.
2. Validate against `handoff-prompt.format()`. Accept equivalent legacy headings.
   Missing required sections are explicit gaps, not permission to invent.
3. Restore `Durable context`, `Decisions`, `Completed work`, constraints and refs as
   established context.
4. Keep `Hypotheses` as hypotheses. Never silently promote them to facts.
5. Re-verify only `Mutable state to re-verify` entries, or other runtime state whose
   current value changes the next action. For a referenced job: inspect the live
   process, its log and exit code — a self-reported "success" line is not proof.
   Run the task spec's Verify checks; if there are none, say so precisely.
   A live process with an empty log may just be buffering; never kill an
   unrelated live process. Do not run verification that races a still-running
   job in the same working tree — wait for it.
6. Do not re-research verified facts just because the session is new.
   **Staleness** by handoff age: < 24 h — trust as written; 24 h – 7 d — re-verify
   every `Mutable state` entry; > 7 d — treat the whole `Session state` (branches,
   jobs, ports, temp files) as hypotheses too. Durable context does not age.
7. Do not ask the user to repeat context the handoff already holds.
8. Treat each open question outside code as unanswered; ask before changes that
   depend on it. Hard constraints stay blockers until the user lifts them.
   Ask one sharp question only if Next action cannot proceed without it.
9. Emit a **resume receipt**, then start on `Next action` in the same turn — do not
   stop at the receipt.

## Resume receipt

A short, auditable block so the user sees what was taken on trust and what was
checked. Keep it under ~12 lines:

```text
RESUME handoff:api.auth-migration:20260930T1200Z  (age 14h, open, supersedes …1905Z)
restored   9 facts, 4 decisions, 3 constraints
kept       2 hypotheses (not promoted)
checked    job 4127: exited 1 (log tail: migration 0042 failed) ✗ — contradicts "ok"
checked    branch feat/auth-v2 @ a1b2c3d ✓
gaps       no Verify section for the migration job
next       fix migration 0042, rerun with --dry-run first
```

`✗` means reality differs from the handoff; the new value wins and the old one stays
as history. Everything the receipt lists as `checked` must have been actually run.

## Failure modes

- `latest()` finds nothing → report no handoff for that project; do not go
  searching arbitrary paths behind the owner's back.
- `read()` fails → report the owner failure; do not bypass it.
- Document contains a secret-looking value → do not repeat it; treat as a producer
  defect and continue with redacted context.
- Runtime evidence changed → update working state; keep the old value as history,
  not as "wrong".

## Interface

Stateless consumer.
`handoff-pickup.resume(project, ref?) → {verified_state, hypotheses, unresolved_work, next_action}`

## Tests

See `references/test-prompts.md`.
