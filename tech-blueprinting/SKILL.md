---
name: tech-blueprinting
description: 'Use when the deliverable is a technical specification, PRD, RFC, decision document, dev plan, README, or adversarial plan review, not code. Trigger on: "write a spec", "spec this out", "blueprint this", "dev plan", "write a README", "document this skill", "grill this plan", "stress-test this spec". Plain notes: write directly, or via a dedicated notes skill if installed. Word documents: use a dedicated docx skill if installed.'
---

> ⛔ GATE DISCIPLINE: host user-choice mechanism gates = hard stops. Never skip or auto-pick answer. Tool unavailable → numbered-text fallback → stop, wait for reply. No flag bypasses a gate; override flags pass only as user's recorded gate answer.

# /tech-blueprinting
Release version: 2.0.0

Ground decisions and produce a reviewable brief. Default: ground → material decisions → brief → risk/contract review → handoff. Section collaboration is optional, not the default production line.

## Routing

| Intent | Route |
|---|---|
| README, usage docs, document a skill | `workflows/readme-write.md`, preserve Part A/B/C and source-fidelity checks |
| Grill, stress-test, attack a plan, adjudicate external findings | `workflows/grill.md`, explicit request only |
| Implementation/dev plan | Default below plus `references/plan-template.md` |
| Spec, PRD, RFC, decision or architecture document | Default below; implementation-only fields only when feeding code work |

Ambiguous deliverable → a structured choice prompt ⛔ BLOCKING: README (Recommended) / General technical document. Fallback: numbered options in plain text; stop and wait.

## Default workflow

- [ ] Ground ⛔ BLOCKING. Load shared doctrine and runtime adapter. Read supplied sources and existing document before editing; count lines before full reads. Establish audience, goal, impact, non-goals, destination and authority from existing context. Ask only for missing material context. Implementation docs: inspect scoped repo structure, commands, patterns, contracts, history and reuse before proposing architecture, using `references/context-gathering-details.md`.
- [ ] Material decisions ⛔ BLOCKING. Present grounded findings and consequential alternatives, not a fixed brainstorm quota. Record binding constraints versus provisional approach and reference examples. Invoke a structured choice prompt: Approve direction (Recommended) / Adjust direction / Add context. Fallback: numbered options in plain text; stop and wait. Existing explicit authorization covering this direction resolves the gate: cite its source and scope, do not re-ask. Missing material decisions or changed authority still require the gate; silence or inferred intent never answers it. Default to brief drafting, not a mandatory collaboration question. If user requests a choice of collaboration mode, a structured choice prompt: Draft brief (Recommended) / Collaborate by section. Fallback: numbered options in plain text; stop and wait. Explicit section collaboration loads `workflows/section-drafting-loop.md`.
- [ ] Draft brief. Cover problem, goal/non-goals, material decisions and rationale, contract boundaries, outcomes/proof, dependencies, owners and open risks. Implementation briefs use milestone contracts plus `references/implementation-doc-requirements.md`; no mandatory code-filled microsteps. Preserve approved exact content. Output: general Markdown written directly (or via a dedicated notes skill if installed), Word through a dedicated docx skill if installed; README route writes directly under its own workflow. Default general output a user-selected output path (e.g. `./outputs/`). Scratch-only scope stays scratch; no durable save implied.
- [ ] Risk/contract review ⛔ BLOCKING. Dispatch independent `agents/spec-reviewer.md` with `doc_path` only; resolve blocking defects. Dispatch fresh `agents/reader-tester.md` with `doc_content`, `test_questions`, `check_mode="full"`, no conversation. Questions test what to build, what remains local choice, proof, failure boundaries and escalation. No independent reviewer available → report incomplete review, do not simulate independence. Revise affected sections, then rerun affected checks. Grill stays optional via its route, never silently substituted for these reviews.
- [ ] Handoff ⛔ BLOCKING. Present brief, review evidence, unresolved decisions and exact destination. Existing explicit authorization covering delivery to that destination resolves this conversational handoff: cite source/scope and deliver without re-asking. Otherwise a structured choice prompt: Done (Recommended) / One more review. Fallback: numbered options in plain text; stop and wait. Present a visible reviewable artifact and concise decision digest before any unresolved gate; no mandatory separate-turn choreography in this default workflow. Missing material decisions, destination/save authority and publication-owner gates still block their dependent actions. Ready means material blockers resolved, not every local step prewritten. Offer `/tech-implement <path>` unless explicitly authorized implementation is already the next action; document approval alone is not permission to implement, commit or publish.

## Visual and environment boundaries

Visual content warrants one separate consent offer: a structured choice prompt ⛔ BLOCKING: Try it (Recommended) / Not needed. Fallback: numbered options in plain text; stop and wait. Acceptance loads `workflows/visual-companion.md`; no service startup before consent. Mermaid diagrams: use a dedicated diagram-generation skill if the host has one installed; otherwise hand-write the fenced ```mermaid block. Missing mandatory owner capability → report blocker, not an inline substitute.

Vault frontend work retains rebuild dist, view cache-stamp refresh and numbered user visual acceptance checklist. Never assert rendered UI was observed without actual access/evidence.

## Reference Loading Map

| Need | File |
|---|---|
| Shared boundary, planning, test and review contract | `shared/technical-delivery-doctrine.md` |
| Harness mapping and legacy consumers | `references/runtime-adapter.md` |
| Grounding and reuse | `references/context-gathering-details.md` |
| Implementation brief coverage | `references/implementation-doc-requirements.md` |
| Milestone artifact | `references/plan-template.md` |
| Optional collaborative drafting | `workflows/section-drafting-loop.md` |
| Tone and file handling | `references/guidance-notes.md` |
| Spec check / reader check | `agents/spec-reviewer.md`, `agents/reader-tester.md` |
| Grill / adjudication | `workflows/grill.md`, `agents/grill-reviewer.md`, `agents/grill-adjudicator.md` |
| README | `workflows/readme-write.md`, `references/readme-template.md`, `references/readme-self-review.md` |
| Visual companion | `workflows/visual-companion.md` |
| Existing test-level vocabulary and external schema | `shared/technical-delivery-test-level.md`, scoped through runtime adapter |
| Code placement and public surface | `shared/code-organization.md` |

Canadian English; no em dashes. Exact public identifiers retain original spelling.
