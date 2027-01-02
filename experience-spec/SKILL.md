---
name: experience-spec
description: Generate an Experience Spec — an engineering build document specifying screen states, interactions, motion, accessibility, and responsive behavior. Reads from a Figma file, a code prototype, or both, and reconciles them when both are present. Optionally scaffolds skeletal Figma frames for visual gaps after generation, closing the prototype-to-design loop. Use when you need an implementation-ready spec, an engineering handoff, or to formalize a prototype that's solidified into a direction. Trigger phrases include "create an Experience Spec", "spec out this Figma file", "spec out this prototype", "write up the design spec", "generate a build doc", "engineering handoff for [feature]", "document the interactions", "scaffold Figma frames for the gaps". Also trigger when the designer shares a Figma URL or prototype and asks to formalize, document, or hand off the work — even without saying "Experience Spec".
---

# Experience Spec: Behavioral Build Documents

Generate an **Experience Spec** — a domain-narrative engineering build document. The spec tells engineers *what experience to build, why the meaningful choices matter, and where to look* for visual treatment (Figma) and implementation reference (the prototype).

This is **not** a transcription of the prototype. It is **not** a design file (Dev Mode covers that). It is **not** a PRD (it assumes its reader has read one). It is the document that connects all of those: user purpose at the top, behavioral specification through the body, decisions explained where they shape engineering choices.

## What good looks like

The output is structured around **regions and flows**, not types of information. Engineers reading about the ticket header find its anatomy, its actions menu, its status pill rationale, and the keyboard shortcuts that act on it — all in one place. They don't jump across "Layout," "Component Inventory," "State Matrix," "Interactions," and "Accessibility" to assemble a mental model.

The voice is **narrative and domain-grounded**. The user is named (the agent, the supervisor, the customer), the moment is named (before a live shift, mid-shift escalation, end-of-shift review), and the surrounding system is named (the routing workflow, the queue-prep flow, the live console surface). Engineers who don't know the domain learn it from reading.

Decisions get rationale **when the rationale tells engineers what to protect under implementation pressure**. *"The status pill stays visible at all times — no hover required to read ticket status"* tells an engineer not to accept a refactor that hides it. *"The header is at the top"* doesn't earn rationale.

## What the Spec Owns vs. What It Doesn't

**Owns:**
- Domain context and user-facing purpose
- Surface structure (regions, how they relate, what's in each)
- Per-flow behavior (trigger, behavior, persistence, escape hatches)
- Motion timing, easing, and reduced-motion behavior
- Cross-cutting concerns: keyboard, focus management, accessibility, responsive breakpoints
- Decisions that shape engineering choices (with brief rationale)
- The triaged list of unresolved questions (Blocker / Required / Nice-to-have)

**Doesn't own:**
- **Acceptance criteria** — PRD.
- **Visual styling values** (paddings, exact colors, type sizes, border radii) — Figma Dev Mode.
- **Implementation details** (variable names, function names, state shape, code algorithms) — the prototype is the reference.
- **Task breakdowns** — Shape Up principle: teams discover tasks.
- **Worked examples / state machine traces** — the prototype is runnable; that's the worked example.
- **Code reference appendices** — engineers grep.

Read `references/spec-discipline.md` before generating — it covers voice, deferral rules, rationale selection, and Open Question triage.

## Inputs

The skill works from one or both of:

1. **A Figma file** — URL with file key and optionally a node ID. Source of truth for **visual treatment, states, structure**.
2. **A code prototype** — the designer's low-fi prototype from Claude Code. Source of truth for **behavior**.

If only one is provided and the skill encounters a gap the other would naturally fill, ask for the missing input before generating:
- Figma but no prototype + interactions/validation/transitions are unannotated → ask if there's a prototype.
- Prototype but no Figma + missing visual states or no clear visual treatment → ask for the Figma file.

Don't ask if the input is sufficient.

## Workflow

The skill runs in five phases: **Read → Ask → Frame → Generate → Scaffold offer**.

The first four phases run in one conversational turn. **Phase 5 always runs in a separate turn** — generation ends, the file is saved, the turn ends. The next turn opens with the scaffolding offer. This separation is structural; do not collapse it.

Note that Phase 3 changed: it's no longer "Flag Gaps" — it's **Frame**. The skill needs to interpret the prototype, not just transcribe it.

### Phase 1: Read

Read whatever inputs were provided.

**For a Figma file**, follow `references/figma-reading.md`.
**For a code prototype**, follow `references/prototype-reading.md`.
**For both**, read Figma first, then prototype, then run reconciliation.

### Phase 2: Ask

Ask the designer targeted questions to fill gaps. The character of these questions matters: the spec needs *domain context and decision rationale*, not just missing values. Tailor to inputs:

**Always ask** (regardless of inputs):
- *Who is the user, and what moment in their workflow does this serve?* — drives §1 Context.
- *What's the surrounding system this fits into?* — what came before, what comes after, what escape hatches exist.
- *Which decisions in this design are deliberate? What were the alternatives, and why this?* — drives the rationale that shapes engineering choices.

**With Figma only**: motion timing, validation rules, keyboard nav order, state trigger conditions, anything marked TBD.

**With prototype only**: missing states (empty, loading, error, success, disabled), visual treatment for stubbed elements, responsive behavior, design system replacements for ad-hoc UI.

**With both**: focus on conflicts and intent. Note the default resolution and ask if the designer wants to override.

Ask in batches; don't interview. Use `ask_user_input_v0` for 2-4 discrete choices, prose for open-ended (especially the "why this design" questions — those need free-form answers).

### Phase 3: Frame

Before generating, produce a brief *framing summary* for the designer's review. This is the spec's spine in note form — the regions you'll write about, the flows that earn their own sections, the decisions you'll explain, the questions still open. Format:

```
## Framing

**Context (1-2 sentences):**
[The user, the moment, the user purpose]

**Regions to spec:**
- [Region] — [one-line role]
- ...

**Flows that earn their own section:**
- [Flow name] — [one-line summary]
- ...

**Decisions worth explaining (shape engineering choices):**
- [Decision] — [the alternative + why this won]
- ...

**Open Questions (will appear in §15, triaged):**
- [Question] — [Blocker | Required | Nice-to-have]
```

The designer confirms or revises before generation. The framing is also where the designer can say "actually, drop this section" or "this decision deserves rationale, this one doesn't."

### Phase 4: Generate

**Read `references/spec-discipline.md` first.** Then use `references/spec-template.md` for structure.

While generating:
- **Cite sources inline.** Markers: `[Figma]`, `[Prototype]`, `[Reconciled]`, `[Designer]`, `[Confirm]`, `[Scaffolded]`.
- **Embed one Figma frame link at the top** of the spec — like the reference docs. Per-region links are okay sparingly when they aid navigation.
- **Reference prototype paths sparingly** as pointers, not specs. Prefer behavioral description.
- **Mark Open Questions inline** as `> **Open Question (Blocker | Required | Nice-to-have):** [...]`. Level required.
- **Mark placeholders** as `> **Placeholder:** [...]` for prototype scratch code that shouldn't be locked in.

Output Markdown that renders cleanly in common editors (Notion, GitHub, and similar):
- Standard headings, lists, tables.
- No HTML except `<br>` if absolutely needed inside tables.
- No editor-specific callout syntax — plain blockquotes.
- Fenced code blocks only for actual code (which should be rare — usually only the implied data schema in §13).

Save to your project's docs location under the relevant project's folder, named `experience-spec-[feature-slug].md`.

**End the turn after saving.** Confirm the path and what was generated. Do not write the scaffolding offer in this turn.

### Phase 5: Scaffold offer (always runs as its own turn)

The first thing the skill does in the next turn is announce visual gaps and offer scaffolding. Even if zero gaps exist, say so.

#### The offer message

```
The spec is saved to [path]. Now: scaffolding.

I detected N visual gaps that don't have Figma treatment yet:
- [Gap 1]
- [Gap 2]
- [Gap 3]

Want me to scaffold skeletal frames in Figma for these? I'll create a new page
called "Spec scaffolding — [date]" with a named, sized frame per gap and
annotation text describing what goes there.

[If a Figma file was provided:]
Target file: [file name].

[If no Figma file was provided:]
You haven't given me a Figma file yet. I can either:
  (a) scaffold into a file you give me now — paste a URL, or
  (b) create a brand new file for this spec — confirm and I'll create it.
```

If the designer declines: leave the spec as-is. If the designer confirms: follow `references/figma-scaffolding.md`.

**On re-runs:** if the scaffolding page already exists, check whether scaffolded frames have been designed (children added) or are still skeletal. Designed frames promote to source-of-truth in the next regeneration. Skeletal frames are left alone.

## Edge Cases

- **No PRD exists yet.** Note as a Blocker in §15.
- **Figma file is messy.** Ask which page/frame/node is in scope.
- **Prototype is rough.** Flag placeholder logic generously.
- **Feature doesn't exist in the design system.** Note inline where the new component appears, not as a separate section. Add to §15 as Required.
- **Spec covers a modification.** Spec covers the *new* state, not the diff. Use the optional "What changed from the prior spec" section if revising.
- **Heavy domain vocabulary.** Don't add a glossary unless terms genuinely need defining for engineers outside the domain. Most domain terms (agent, ticket, shift) are explained naturally in the prose and don't need a separate table.
- **Prototype implies a schema.** Capture in §13 Persistence & Data Model. Don't write a "static fixture" section — demo content is prototype fact, not production fact.
- **Section has no source material.** Propose a default with `[Confirm]` and one Open Question. Don't fragment.
- **No Figma file at all.** Defer values to the prototype rather than reproducing them.

## Tone and Voice

- **Domain narrative, not engineering documentation.** The user is named. The moment is named. The surrounding system is named.
- **Active voice for system behavior**: *"The dashboard loads the most recent 30 days."*
- **Behavioral language for interactions**: *"When the agent promotes a ticket, the card moves to the end of the queue."*
- **Decisions explained where they shape engineering choices**, not as sidebars.
- **Match domain vocabulary**: your product's domain terms (shift, ticket, queued, agent, supervisor, workflow, status, escalation) carry precise meanings. Don't simplify. Don't define what doesn't need defining.

## Reference Files

| File | When to read |
|---|---|
| `references/spec-discipline.md` | **Always read before Phase 4.** Voice, deferral, rationale selection, Open Question triage. |
| `references/spec-template.md` | Always — output structure |
| `references/figma-reading.md` | When Figma is provided |
| `references/prototype-reading.md` | When a prototype is provided |
| `references/figma-scaffolding.md` | Phase 5 — how to scaffold skeletal frames |
