---
name: method-record
description: Method record — METHOD.md, the one file explaining how this project turns intent into verified implementation, with every practice carrying an honest evidence label. Use when changing the workflow itself, labeling or promoting a practice's maturity, deciding which layer a verification finding belongs to, planning verification lanes and human gates, or transferring the method to another project. Not for ordinary design or code work.
---

# method-record

`METHOD.md` records how intent becomes verified implementation, and how that
machinery evolves. Read it when changing the workflow, not on every task; it is
not a second spec (`AGENTS.md` is the constitution, `docs/` is the truth,
`docs/plans/` is the working state).

Two questions must stay answerable without a chat log: **why does this
implementation exist?** and **what evidence shows it realizes the intent well?**

## The chain

```
intent → canonical design → derived technical spec → requirements
  → atomic issues → bounded missions → implementation → verification
  → corrections routed back to the layer that owns them
```

Work that cannot point back to a design reason, or claims that cannot point
forward to verification, have broken the chain — fix the link, don't proceed.
A bounded mission states its objective, canonical sources, allowed scope,
non-goals, `done_when` conditions, verification lanes, and stop conditions
(material ambiguity, missing authority, or canon that proves harmful or
impossible). Ordinary implementation choices are not stop conditions.

## Evidence labels

Label every practice the record names: **Proven** (used, with inspectable
artifacts or commits) · **Established** (required, lifecycle unexercised) ·
**Intended** (mechanism not built) · **Rejected** (deliberately not carried
forward). Never relabel Intended as Proven because it reads complete on paper.

Keep two tables current: method history (`checkpoint | commit or record | what
it established`) and maturity (`capability | evidence state`).

## Readiness

A coverage register is derived, never authority: exhaustive against today's
map, explicitly non-exhaustive against the finished product, conservative about
partial foundations, separate from implementation progress. Add a missing
system when you find one rather than protecting a percentage. A system is
*ready* only when another agent could implement it without inventing behavior.

## Verification

Say which lane proves what. Automated suites run production logic, not a
test-only imitation. Executable runs drive real inputs — setting up a scenario
directly never proves the user's path works. Simulation is seeded and compares
distributions, not one run. Observation is read-only and must never disagree
with production. Human gates are for judgments instruments cannot make, and
only explicit approval closes one; bring the exact question, what you already
verified, the uncertainties, and the evidence. Self-test before asking.

## When verification finds a problem

Classify before editing: misunderstood intent → clarify canon; wrong design →
change canon and every dependent; missing mechanism → technical spec; wrong
implementation → code and tests; wrong value → an exposed tunable, with
evidence; unobservable → the harness; doesn't feel right → keep the human gate
open. Never edit a test to bless wrong behavior or edit canon to match
convenient code; when a mechanism proves a canonical rule impossible, return
the judgment to the design layer instead of burying it.

## Updating the record

Only when a practice is proven, rejected, or materially changed. Name the
observed evidence, separate project-specific truth from transferable method,
move the label honestly, link to the authoritative artifact instead of copying
it, add a method-history row if it is consequential, and delete obsolete
process rather than accumulating more. Retire a phase bootstrap (`INTRO.md`)
once its retirement condition is met. Increase autonomy from evidence, not
optimism.
