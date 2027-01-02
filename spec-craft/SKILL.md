---
name: spec-craft
description: >-
  Write, review, and maintain a formal specification so it stays concise, precise,
  timeless, and implementation-agnostic — and does not devolve into redundant prose that
  eventually needs a rewrite. Use when authoring a new spec document, editing or reviewing
  a change to an existing spec, restructuring a spec set, or auditing a spec against the
  code it governs. Encodes one-home-per-concept, honest algebraic data types,
  exact-but-agnostic pseudocode, math-over-prose, the three-lens audit, and discrepancy
  discipline.
---

# Spec-craft

A specification is the **source of truth** for a system's logic: written once, read many
times, and re-implemented from. It earns that role only if it stays **small, precise, and
honest**. Specs devolve silently — a paragraph added here, a rule restated there, a "we
changed this" note, a Java type leaking in — until the core logic is buried and a rewrite
is the only way out. This skill is the discipline that prevents that.

Use it in three situations: **authoring** a spec document, **reviewing** a spec change, and
**maintaining** a spec against evolving code. The doctrine (§1) and the review checklist
(§7) apply to all three.

---

## 1. Doctrine — what a good spec IS

These are invariants of the document, not preferences. Every one was violated in a real
spec that then needed a full rewrite.

1. **Timeless.** Written as if it always was and always will be this way. No changelog, no
   "changed from v2", no "was removed", no "previously / now", no justification relative to
   past behaviour. Each rule stands as fact. *A spec that narrates its own history is
   already decaying — the history crowds out the content and dates instantly.*
2. **Self-contained.** Refers to nothing outside itself: no source-file/class names, no
   ticket IDs, no pointers to design docs, review logs, or issue trackers. If a term is
   needed, define it here. *External references rot; a reader (or a re-implementer on a
   different stack) cannot follow them.*
3. **One home per concept.** Every concept, rule, table, and predicate is defined in
   exactly one place; everywhere else **cites** it. *Duplication is the #1 devolution
   vector: the copies drift, and no reader knows which is authoritative.*
4. **Implementation-agnostic (for the core).** The normative core states *what the system
   does and why*, not *one way to build it in language X*. Concrete records, memory
   layout, id schemes, and framework wiring are downstream, not core. *A spec fused to one
   codebase can't be re-implemented from — which is the point of a spec.*
5. **Mathematical over prose.** Prefer a definition, an equation, a table, or an
   enumeration to a paragraph. *Prose is where ambiguity and redundancy hide; a table
   forces you to be exhaustive and to say each thing once. "Too much prose" is the failure
   state a math-first spec keeps drifting toward — resist it every edit.*
6. **No forward references.** Every term is defined before it is used. The document set is
   traversable top-to-bottom with no "defined later". *Vocabulary-after-use is unreadable
   and a sign the structure is wrong.*
7. **Claims, not proofs, in the core.** The core states precise **claims**; derivations,
   proofs, and worked numerical examples live in an informative companion. *Proof/example
   bulk crowds out the normative core — in one real case 75% of a "spec" doc was traces.*

---

## 2. Document architecture

**Tier the set.** Separate what a re-implementer must obey from what merely helps.

| Tier | Contents | Properties |
|---|---|---|
| **Core chain** | Foundations (vocabulary) → state → decisions → operations → detection/etc. → operational semantics → invariants | Timeless, self-contained, agnostic, forward-reference-free 1→N |
| **Derivations (informative)** | Proofs, derivations, a *few* canonical worked examples | Non-normative; the core cites it "by role" |
| **Downstream** | Reference model (concrete types), testing, observability/metrics, venue/environment mappings, implementation notes | May name the codebase; holds everything relegated out of the core |

Rules that keep the architecture sound:

- **Vocabulary first.** One Foundations document owns the shared vocabulary (the types,
  symbols, predicates, conventions) that every later document cites. It depends on nothing.
- **Dependency order = reading order.** Each doc depends only on earlier ones. Siblings
  (two docs at the same level) must not depend on each other. If A needs a term to define
  itself, that term belongs in A or earlier — never later.
- **Pick ONE spine.** Do not maintain two full renderings of the system (e.g. a declarative
  description *and* a runnable model that restate each other). Choose the declarative
  spine for a spec meant to be re-implemented; capture genuinely-operational semantics as
  *exact-but-agnostic pseudocode* (§3), and relegate the concrete runnable model to the
  downstream reference tier.
- **Abstract the common core; tabulate the variation.** If a mechanism recurs under N
  situations (an algorithm applied per-operation, a response per-state), state it **once**
  and give a **variability table** (situation × what-differs). Do not re-derive it N times.
- **Relegate, don't delete; extract upward.** Move proofs/examples/impl detail *out* to the
  right tier with a one-line cite left behind. Move any normative rule that leaked *down*
  (e.g. a real invariant hiding in the testing doc) *up* into the core. Every relegation
  must preserve a **completeness guarantee**: nothing normative is lost, only relocated.

---

## 3. House style

- **Explicit state machines.** Model state as an **exhaustive enumeration** of states with
  a **transition table**. Every enumerable thing (events, phases, verdicts, outcomes,
  operations) is a closed set — no "etc.", no open-ended lists.
- **Honest algebraic data types.** This is load-bearing and easy to get wrong:
  - A **product** is a record/tuple of fields.
  - A **sum** is a tagged union whose variants each carry **exactly the data valid for that
    case**.
  - **Never** model a sum as a product with nullable fields + a structural invariant
    ("field X is set iff kind = Y"). Fold the field into the variant that owns it, so the
    invariant becomes *unrepresentable*. (Real fixes: `PoolKey(…, kind, instrument)` +
    "instrument only for ISOLATED" → `kind = Cross | Isolated(marketId)`;
    `ExchangeState` with a nullable `haltedAt`/`source` → `haltState = Normal |
    SoftHalt(haltedAt, source)`.)
  - **Never** label a product a "sum type" (or vice-versa). Make the type honest, then the
    prose describing it is honest for free. *Make illegal states unrepresentable.*
- **Decision procedures = exact, agnostic pseudocode.** Where ordering or sequencing is
  behaviourally load-bearing (a step function, a dispatcher, a gate), write an **ordered
  procedure**. "Agnostic" = drop language types, memory/clone mechanics, id-string schemes,
  and class names. "Exact" = preserve every branch, every strict-vs-nonstrict comparison,
  and every read-before-write ordering, each with a one-line rationale. *"Not language X"
  is right; "loose prose" is wrong — a paraphrase of an ordered procedure destroys the
  determinism the procedure exists to guarantee.*
- **Decision tables kept verbatim.** An exhaustive truth table (all valid rows) is itself
  the normative artifact — keep it whole; do not paraphrase it into prose or scatter copies.
- **One symbol, one meaning.** A symbol denotes exactly one thing across the whole set.
  Resolve collisions deliberately (rename the less load-bearing use) and record the choice.
  Watch for the classic overloads (a letter used as both an index and a quantity; the same
  letter for two different quantities).
- **Consistent math + tables.** Use the target renderer's math syntax uniformly; verify it
  renders. Prefer a table with typed columns over a run of parallel sentences.

---

## 4. Anti-patterns (the devolution failure modes)

Each of these was found in a real spec that needed a rewrite. Watch for them on every edit.

| Smell | What it looks like | Fix |
|---|---|---|
| **Duplication** | The same matrix/rule/predicate stated in 3–6 places | One home + cites; delete the copies |
| **Parallel spine** | A second document restating the whole system in another form | Keep one spine; relegate the other rendering downstream |
| **Per-situation re-derivation** | The same algorithm re-explained per operation/state | One statement + a variability table |
| **Proof/example bloat** | Numerical traces and proofs filling the normative doc | Relegate to the Derivations companion; keep the claim |
| **Non-timeless prose** | "was removed", "the v2 bug", "now we…", rethink/review notes | Delete; restate the rule as always-true |
| **Impl coupling** | Language records, class names, clone/id mechanics in the core | Relegate to the reference/impl tier |
| **Namespace collision** | Invariants/IDs/symbols numbered incompatibly across docs | One disambiguated namespace; fold duplicates |
| **Gutted stub** | A section reduced to "(preserved.)" / "TODO", content lost | Never gut in place — move content, or recover from history |
| **Normative leak** | A real rule/invariant living only in a testing/impl doc | Extract it up into the core |
| **Over-claim / conflation** | A predicate implying a stronger property than it guarantees | Check orthogonality (see below) |

**The over-claim trap (check orthogonality).** A "stable / settled / ready" predicate is
about *one* property (e.g. position *knowledge*: views agree, nothing in flight). It does
**not** imply *other* desirable properties (hedged, at-target, balanced) unless those are
in its definition. Before writing "when P holds, Q", expand P's definition and confirm it
entails Q. (Real bug: an invariant claimed `isStronglyStable ⇒ hedged`; but a liquidation
reconciled to an unhedged position *is* strongly stable — that state is precisely the
trigger for the rebalance that restores the hedge. The true guarantee was *convergence*
(every break is bounded and restored) + *non-worsening*, not implication.) When you catch
one instance, **grep the whole set for the same conflation** — it usually recurs.

---

## 5. Authoring & review process

Author one document at a time, in dependency order. For each document:

1. **Author** from the authoritative sources, applying §1–§3. Cite earlier docs; do not
   restate them. State claims; relegate proofs/examples/impl by role.
2. **Review through three independent lenses** (each catches a different class of defect —
   run them in parallel, then consolidate):
   - **Fidelity to the prior/source spec:** is every normative rule preserved? nothing
     dropped in a merge or collapse? no semantics changed? (This is the completeness check
     on any relegation or consolidation.)
   - **Fidelity to the code** (the implementation should be faithful to the spec): do the
     definitions, values, orderings, and types match what the code actually does? Use code
     navigation, not guesswork. Verify against the code's own checks (a constraint checker,
     if one exists) where possible.
   - **Clarity / precision / brevity / typing:** prose that should be a table; a procedure
     that should be exact pseudocode; a mislabelled ADT; a term used before definition; an
     over-terse or padded passage; a symbol collision.
3. **Revise once** against the consolidated findings; re-verify.
4. When several documents change, run a **cross-document consistency review**: shared
   vocabulary single-homed and consistent, no forward references, no sibling→sibling
   dependency, no cross-doc duplication, every cross-reference resolves, uniform style, the
   set renders.

Keep the driving context lean: delegate the reading-heavy author/audit work to subagents
that write artifacts to files and return short headlines; the orchestrator reads the
headlines and decides. **Commit after each document** so history is legible and reversible.

---

## 6. Maintenance discipline — keeping it from devolving

- **Change flows spec → implementation.** If the core logic is wrong or must change, amend
  the **spec first** (with approval), then the code. Never let the code silently diverge and
  the spec rot behind it. Non-core detail (venue quirks, harness wiring) has a lighter path.
- **Discrepancy discipline** (see §8): when spec and code disagree, or the spec contradicts
  itself, **note and defer** in a working log — never silently "fix" either side inline.
- **Recover, don't gut.** When content moves or a section is superseded, *move* it to its
  new home; never leave a "(preserved.)" stub. If you find a gutted stub, recover the real
  content from version history before relocating it.
- **Edit at the single source.** Because each concept has one home, a change is one edit +
  the cites still point at it. If you find yourself editing "the other copy", the duplication
  is the bug — collapse it.
- **Re-run the checklist (§7) on every change**, however small. Devolution is cumulative;
  the guard has to be per-edit.

---

## 7. Review checklist

Run against any spec document or change. A "no" is a defect to fix or a finding to file.

**Timeless & self-contained**
- [ ] No changelog / "was / previously / now / v2" / justification-vs-past-behaviour.
- [ ] No source-file, class, ticket, or external-doc references in the core.

**Structure**
- [ ] Every concept has exactly one home; other sites cite, not restate.
- [ ] No term is used before it is defined (traverse in order).
- [ ] No sibling document depends on another sibling.
- [ ] Proofs / numerical examples are in the Derivations tier, not the core.
- [ ] Any relegation preserved a completeness guarantee (nothing normative lost).
- [ ] No normative rule hides in a downstream (testing/impl) doc.

**Style & types**
- [ ] Enumerable things are exhaustive tables/sum types (no "etc.").
- [ ] Every declared type is an honest ADT (sum variants carry their data; no
      product-with-nullable-fields-plus-invariant; no mislabelled product/sum).
- [ ] Ordering-critical procedures are exact agnostic pseudocode, not prose.
- [ ] Decision tables are kept whole, once.
- [ ] Each symbol has one meaning; collisions resolved and recorded.
- [ ] Math renders.

**Correctness**
- [ ] Every "when P, Q" checked: P's definition actually entails Q (no over-claim). Grep
      the set for recurrences of any conflation found.
- [ ] Claims verified against the code (and its constraint checks) where applicable.
- [ ] Invariants live in one disambiguated namespace.

---

## 8. Discrepancy protocol

Keep a **working discrepancy log** — a plain file alongside the spec, explicitly *not* part
of the spec and *not* the project issue tracker (which carries too much unrelated baggage).
Each entry has a stable id, a class, the locations, a description, a disposition, and a
status.

- **GAP** — the spec and the implementation disagree, and neither is obviously wrong.
  Resolution: **note and defer**. Do not change the spec to match the code or vice-versa in
  the same pass. (Includes *spec-ahead-of-code*: a feature the spec describes that isn't
  built yet — a legitimate, tracked state.)
- **CONTRADICTION** — the spec contradicts *itself*. The code **may adjudicate** which
  branch is correct (state the adjudicated branch in the spec), but the formal reconciliation
  is still **noted and deferred** — a contradiction is closed by an approved amendment, not
  an inline guess.
- A **drafting error** — a claim that disagrees with *both* the source spec and the code —
  is not a discrepancy to defer; it is a **fix-now** correction.

When the spec becomes the new source of truth (superseding an older version), the older
version's contradictions are *resolved by the new spec stating the corrected form* — the log
records the rationale. Only genuine spec↔code gaps remain live.
