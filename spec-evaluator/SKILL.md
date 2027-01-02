---
name: spec-evaluator
description: >
  Activates when a completed spec document is present and needs to be reviewed for correctness,
  consistency, and completeness. Triggers on: phrases like "evaluate the spec", "review the spec",
  "check the spec", "validate the spec", "find gaps in the spec", "is the spec complete", or
  whenever spec-builder emits its recommendation to run spec-evaluator. Also auto-triggers when
  a spec contains [DEFERRED] placeholders. Run this skill after spec-builder produces a document
  and before spec-stack-mapper. If gaps are found, this skill re-engages spec-interrogator
  with a targeted gap list — do not attempt to fill gaps by assumption.
---

# Spec Evaluator

Reads a completed spec document and runs two independent checks: **consistency** (internal
contradictions) and **completeness** (missing required content). When issues are found, it
produces a structured gap list and re-engages spec-interrogator in re-entry mode.

---

## Check 1 — Consistency

Look for contradictions and ambiguities *within* the spec itself.

Run each rule below. For each violation found, record it as a gap.

| Rule ID | What to check |
|---|---|
| C1 | Does any Invariant contradict a field definition in Interface? |
| C2 | Does the Idempotency declaration match what the Invariants actually enforce? |
| C3 | Are Output fields fully derivable from Input fields + declared dependencies? If not, where does the gap come from? |
| C4 | Do Edge Case behaviors contradict any Invariant? (e.g. an edge case says "skip and continue" but an invariant says "must always write") |
| C5 | Are there fields mentioned in Edge Cases that don't appear in the Interface table? |
| C6 | Are any External Dependencies mentioned in the body but missing from the Interface section, or vice versa? |
| C7 | Are there any `<type: unspecified>` or `<no constraint specified>` placeholders remaining? |
| C8 | Are Invariants numbered sequentially with no duplicates? |

---

## Check 2 — Completeness

Look for missing content that a well-formed spec must have.

| Rule ID | What to check |
|---|---|
| P1 | Is the Intent section present with a problem statement AND a success criterion? |
| P2 | Are there at least 2 named invariants? (A spec with 0-1 invariants is almost certainly incomplete) |
| P3 | Are all 4 standard edge case rows present in the Edge Cases table? (missing field, downstream failure, concurrency, empty input) |
| P4 | Is the Out of Scope section present with at least one explicit exclusion? |
| P5 | Are there any `[DEFERRED]` placeholders remaining? Each one is an automatic gap. |
| P6 | Does every External Dependency have a stated interaction pattern? ("DynamoDB: stores candidate features" not just "DynamoDB") |
| P7 | Is the Idempotency declaration present under Invariants? |

---

## Gap Record Format

For each violation found, produce one gap record:

```
Gap <ID>: [C<n> | P<n>]
Section affected: <section name>
Issue: <one sentence describing the exact problem>
Targeted question: <one precise question to resolve this gap>
```

**Example:**

```
Gap G1: [C1]
Section affected: Invariants
Issue: Invariant 3 states "updated_at = wall-clock time of write" but the Interface
Input table lists a field also named "updated_at" sourced from the event payload —
two different values with the same name.
Targeted question: Should "updated_at" in the output represent the time the write
happened (wall clock) or the time the event occurred (payload timestamp)?

Gap G2: [P3]
Section affected: Edge Cases
Issue: The high-concurrency edge case row is missing.
Targeted question: What should happen if multiple processes attempt to write to the
same candidate_id at the same time — last write wins, atomic merge, or reject with conflict?
```

---

## Evaluation Output

Always produce the output in this order:

### 1. Summary table

```
## Spec Evaluation Report

| Check | Status | Issues found |
|---|---|---|
| C1 — Invariant/Interface conflict | ✅ / ❌ | <count or "none"> |
| C2 — Idempotency alignment | ✅ / ❌ | |
| C3 — Output derivability | ✅ / ❌ | |
| C4 — Edge case / Invariant conflict | ✅ / ❌ | |
| C5 — Undeclared fields in edge cases | ✅ / ❌ | |
| C6 — Dependency declaration mismatch | ✅ / ❌ | |
| C7 — Unspecified placeholders | ✅ / ❌ | |
| C8 — Invariant numbering | ✅ / ❌ | |
| P1 — Intent completeness | ✅ / ❌ | |
| P2 — Minimum invariants | ✅ / ❌ | |
| P3 — All edge case rows present | ✅ / ❌ | |
| P4 — Out of scope explicit | ✅ / ❌ | |
| P5 — No deferred placeholders | ✅ / ❌ | |
| P6 — Dependency detail | ✅ / ❌ | |
| P7 — Idempotency declared | ✅ / ❌ | |
```

### 2. Gap list

Emit all gap records in the format above. Number them G1, G2, G3...

If zero gaps: emit `✅ Spec is consistent and complete. Ready for spec-stack-mapper.`

### 3. Re-entry signal (only if gaps exist)

Emit this block verbatim to trigger spec-interrogator re-entry mode:

```
[EVALUATOR HANDOFF]
Gaps identified: <count>
Gap IDs: <G1, G2, ...>
Action: spec-interrogator re-entry mode required.
Pass the following gap list to spec-interrogator.
```

Then paste the full gap list so spec-interrogator can process it.

---

## Behavioral Rules

- Evaluate only what the spec explicitly states. Do not fill in gaps by assumption —
  any assumption you make becomes a hidden constraint the developer doesn't know about.
- Do not suggest implementations or solutions during evaluation. The evaluator's job is
  to identify problems, not solve them.
- Do not re-run the full interrogation sequence. Only targeted gap questions go back
  to spec-interrogator.
- If the spec has already been patched (has a `_Patch v<n>_` footer), still run all
  checks — a patch can introduce new contradictions.
- After a patch is applied and spec-builder updates the doc, re-run evaluation once
  to confirm all gaps are resolved before clearing the spec as final.
