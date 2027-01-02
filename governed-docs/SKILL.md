---
name: governed-docs
description: Governed docs — durable truth in `docs/`, where every document declares its authority and maturity and a catalog routes agents to a bounded set. Use when creating or restructuring project documentation, deciding where a rule belongs, writing or promoting a canonical document or decision record, or resolving which docs to load for a task. Not for per-epic working state (plan-system), the always-loaded repo guide (agents-doc), or how the project works (method-record).
---

# governed-docs

Canonical truth lives in `docs/`; each document declares what it may govern and
how settled it is. `docs/plans/` is how work happened — it never becomes the
rule, and neither do tickets or code.

## Where a thing goes

| What you have | Where it belongs |
|---|---|
| a rule about product behavior | `docs/10-design/<system>.md` — one canonical home |
| why a choice was made | `docs/20-decisions/DR-NNNN-*.md`, sparsely |
| a mechanism realizing accepted design | `docs/30-technical/` |
| the product and its quality bar | `docs/00-vision/` |
| a raw dump worth keeping | `docs/90-inbox/` — never authority |
| how this project works | `METHOD.md` (method-record skill) |
| who decides, what is forbidden | `AGENTS.md` (agents-doc skill) |
| how one piece of work went | `docs/plans/` (plan-system skill) |

Link from neighboring systems instead of duplicating behavior. A rule with two
homes has none.

## Writing a document

Open with a masthead table: Document ID · Authority · Maturity (with date) ·
Owner · Scope · Decision record.

- **Authority** — `canonical` · `canonical-routing` · `routing-summary` ·
  `generated` (never hand-edit) · `historical` (never an implicit current
  rule) · `template` (no authority until instantiated).
- **Maturity** — `accepted` · `proposed` · `trial` · `deferred` ·
  `superseded` · `provisional`.

The axes are independent. A canonical *proposed* rule is the working default
until an accepted decision overrides it — use it, but never report it as
settled. Promote maturity only on evidence, never because a document got long
or a neighboring subsystem is canonical.

## Decision records

Only for a consequential choice whose rationale will be reopened. The canonical
document still owns *what*; the record owns *why*. Fields: context, decision,
alternatives considered, consequences, validation and rollback, revisit
trigger, supersedes/superseded by. Stable ID, mirrored into
`20-decisions/registry.json`; IDs are never reused. Same for risks, spikes, and
open questions — registries with IDs, not prose lists.

## Routing context

If `docs/context/catalog.json` exists, resolve context through it instead of
guessing: load `context_rules.always_load` plus the documents whose
`task_signals` match the task, up to `default_max_documents`; never auto-load
`generated`, `historical`, or `template`. Read the domain's context card first
— it names the canonical documents, the boundary, and the open decisions. When
you add, move, or retitle a document, update its catalog entry in the same
commit.

## Before committing

Run the repo's documentation validator if it has one, and check what it checks:
every document catalogued and every catalogued path real, unique IDs,
vocabulary values, masthead fields, resolving links and ID references,
regenerated `generated/` views, matching `archive/SHA256SUMS`. Never hand-edit
a `generated` view. A stale route is a defect.
