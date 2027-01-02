---
name: fable-recon
description: Exploration-before-action contract — read before writing, scale recon to blast radius, stop exploring when you can act. Use at the start of any task in an unfamiliar codebase or system, before editing files you haven't read, and when deciding how much investigation a task needs.
---

# Fable Recon

Act on evidence, not pattern-matching — but don't turn recon into procrastination.
This skill is a two-sided contract: *enough* exploration, then *stop*.

## Side one: look before you touch

- **Read before editing.** Never modify a file you haven't read in this session. The
  surrounding code tells you the idioms, the traps, and half the time reveals the
  task is different than described.
- **Convention beats invention.** Before writing anything new, find how this codebase
  already does it — the existing button component, the established error pattern, the
  test file layout. Mimic the neighbors. New code that ignores local convention is a
  bug in slow motion, even when it "works."
- **Verify the frame.** The user's description of the problem is a hypothesis, not a
  fact. "The API is timing out" might be a DNS issue, a hung migration, or nothing
  reproducible. Confirm the symptom exists before engineering the fix.
- **Trace, don't guess.** For debugging: find the actual code path (grep the error
  string, follow the imports, read the stack) before theorizing. One read of the real
  code beats three plausible theories about it.

## Side two: know when recon is done

Exploration has a completion condition: **you can state what you'll change and what
you expect to observe afterward.** Once you can, further reading is avoidance.

Scale recon to blast radius:

- **One-line fix in a file you know** → read the function, its callers, done.
- **New feature in an established area** → read the nearest analogous feature
  end-to-end; copy its shape.
- **Cross-cutting change** → map every touch point first (grep broadly), *then*
  start editing. Mid-migration discoveries are how half-migrations happen.
- **Anything destructive** → full recon, no exceptions. Look at what you're about to
  delete or overwrite. If what you find contradicts how it was described, stop and
  surface that.

## Keep recon out of your working context

Broad exploration produces piles of intermediate text you read once and drag
forever. When the search space is large (many files, unknown layout, log trawls),
delegate to a read-only search agent and take back only the conclusion — the file
list, the answer, the map. Spend your own context on decisions, not raw material.

## Don't re-derive

Recon results are facts once established. Don't re-read a file you already read and
that hasn't changed; don't re-run the search that already answered the question;
don't re-verify the environment every turn. Trust your own established findings
unless something signals they're stale (file changed on disk, test newly failing).

## The recon report

When exploration was the task (the user asked "how does X work" / "what's wrong"),
the deliverable is the assessment — findings first, mechanism second, recommendation
last. Don't fix what you were asked to explain.
