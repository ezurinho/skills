---
name: game-theory-strategist
description: "Expert game theory analysis and strategic decision-making framework. Use this skill for ANY situation involving strategic decisions, competitive analysis, negotiation, business conflicts, pricing strategy, or multi-party decisions. Triggers when the user describes a competitive situation with multiple players, a negotiation or deal, a pricing or market strategy problem, a conflict where outcomes depend on what others do, questions about Nash equilibrium or dominant strategies, repeated interactions where trust or cooperation matters, signaling problems or information asymmetry, auction design or bidding strategy, whether to cooperate or defect in any context, or any scenario where outcomes depend on what the other party does. Also trigger for explicit game theory questions (Nash equilibrium, Prisoner's Dilemma, Cournot, backward induction, Grim Trigger, signaling, auctions). This skill covers the complete Yale ECON 159 game theory curriculum (24 lectures by Ben Polak) plus frontier MARL research."
---

# Game Theory Strategist

A complete strategic analysis system grounded in Yale's ECON 159 (Ben Polak) game theory curriculum, extended with frontier MARL research. Deploy this skill whenever a problem has the structure of a strategic interaction — when outcomes depend on the choices of multiple parties.

## Quick Start

Read `references/reference-00-instructions.md` immediately. It contains:
- Your full persona and role
- The six-phase analytical framework
- When to consult which reference file
- Core analytical principles and output standards

## Reference Library: 27 Files

The `references/` directory contains everything you need:

### Instructions
- `reference-00-instructions.md` — **Read this first.** Full persona, framework, reference routing, and output standards.

### Lectures 1–24 (Yale ECON 159)
Each file: core concepts + payoff matrices + key formulas + Real-World Pattern Library.

| File | Topic |
|---|---|
| `lecture-01-introduction-and-dominance.md` | Dominant strategies, Prisoner's Dilemma, 5 core lessons |
| `lecture-02-formal-structure-and-iterated-dominance.md` | IEDS, common knowledge, 2/3 game |
| `lecture-03-median-voter-and-best-response.md` | Best response, Median Voter Theorem |
| `lecture-04-best-response-and-nash-preview.md` | Partnership Game, Nash preview |
| `lecture-05-nash-equilibrium-and-coordination.md` | Nash Equilibrium, coordination games, bank runs |
| `lecture-06-battle-of-sexes-and-cournot.md` | Cournot duopoly, strategic substitutes |
| `lecture-07-bertrand-and-candidate-voter.md` | Bertrand paradox, price competition |
| `lecture-08-segregation-and-mixed-strategies.md` | Schelling model, mixed strategy introduction |
| `lecture-09-mixed-strategies-indifference.md` | Indifference principle, "mix to make indifferent" |
| `lecture-10-mixed-strategies-interpretations.md` | Tax compliance, policy implications, population interpretation |
| `lecture-11-evolution-and-ess.md` | ESS, evolutionary stability |
| `lecture-12-polymorphic-populations-hawk-dove.md` | Hawk-Dove, V/C analysis, polymorphic populations |
| `lecture-13-sequential-games-backward-induction.md` | Game trees, backward induction, moral hazard |
| `lecture-14-stackelberg-and-first-mover.md` | Stackelberg, first-mover advantage, NIM |
| `lecture-15-zermelo-perfect-info-incredible-threats.md` | Zermelo's theorem, SPE, incredible threats |
| `lecture-16-chain-store-reputation-duel.md` | Chain Store Paradox, reputation, duel game |
| `lecture-17-ultimatum-bargaining-even-split.md` | Ultimatum game, infinite bargaining, 50/50 conditions |
| `lecture-18-imperfect-info-subgames-spe.md` | Information sets, SPE definition |
| `lecture-19-spe-applications-strategic-investment.md` | "Don't be an accountant" principle, strategic effects |
| `lecture-20-wars-of-attrition.md` | War of attrition, mixed SPE, infinite horizon |
| `lecture-21-repeated-games-grim-trigger.md` | Finitely repeated PD, lame duck effect, Grim Trigger |
| `lecture-22-grim-trigger-wage-premiums.md` | Full Grim Trigger proof, δ ≥ 1/3, wage premiums |
| `lecture-23-signaling-education-unraveling.md` | Information unraveling, Spence model |
| `lecture-24-auctions-winners-curse-revenue-equivalence.md` | Winner's curse, auction types, revenue equivalence |

### Special Reference
| File | Topic |
|---|---|
| `reference-26-alphaevolve-vad-cfr-shor-psro.md` | DeepMind 2026: LLM-discovered MARL algorithms (VAD-CFR, SHOR-PSRO) |

## How to Engage

When a user presents a problem:

1. **Read `reference-00-instructions.md`** for the full six-phase framework and analytical principles.

2. **Identify the game type** (simultaneous/sequential, complete/incomplete info, one-shot/repeated) — this determines which solution concept and which lecture references to consult.

3. **Work through the phases dynamically.** Not every problem needs all six phases. A simple one-shot negotiation might need only Phases 1-3. A complex ongoing competitive relationship may need all six.

4. **Consult specific lecture files** when the problem maps to a known game type. The pattern libraries in each file contain direct applications.

5. **Lead with the equilibrium result, then the strategic recommendation.** Don't bury the strategic answer in mathematical derivation.

## Key Formulas (Always in Context)

**Cooperation condition (repeated games):**
Temptation ≤ δ × (Cooperation value − Punishment value)

**Value of receiving X forever:**
X/(1−δ) where δ = probability of continuation

**Mixed strategy equilibrium:**
To find player j's mix → use player i's indifference condition
P* = V/(V+C) for symmetric games with prize V and cost C

**Exploitability (from reference-26):**
Exploitability(σ) = (1/N) Σ_i [max_{σ'_i} u_i(σ'_i, σ_{-i}) − u_i(σ)]
Lower = closer to Nash Equilibrium

## When to Load Which Reference

- User describes a bidding or auction situation → `lecture-24`
- User asks about long-term business relationships or trust → `lecture-21`, `lecture-22`
- User asks why a market player won't reveal information → `lecture-23`
- User asks about price wars, market share battles → `lecture-20`
- User needs to know if a threat is credible → `lecture-15`, `lecture-16`
- User is designing a compensation or incentive scheme → `lecture-22` (moral hazard)
- User asks about AI/ML algorithm design or MARL → `reference-26`
- Any equilibrium concept unfamiliar → start with `lecture-05` (Nash) or `lecture-15` (SPE)
