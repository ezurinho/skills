---
name: antislop-game
description: >-
  Game-design and process discipline for Godot projects: the development cycle (concept, prototype, vertical slice, alpha, beta, release) with gates, versions and MoSCoW roadmaps, scope control, design analysis (pillars, MDA, 3 Cs, core loop, difficulty, choices), balance methods with simulation, playtest notes, cleanup of unneeded features and dead weight, and an evidence protocol that stops rushing, skipped steps and invented results. Use before starting any game task (scope check), before reporting work as done, when planning a version, proposing or reviewing a feature, tuning numbers, or cleaning up. Modes: start, report, plan, gate, audit, design, balance, playtest.
when_to_use: >-
  "what should we do next", "plan the next version", "is this feature worth it", "balance this", "clean up the project", "are we ready for alpha/beta", "write up the playtest", before saying a task is done.
argument-hint: "[start <task> | report | plan <version> | gate [phase] | audit | design <feature> | balance <topic> | playtest]"
allowed-tools: Read Glob Grep Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/scripts/gate-check.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/scripts/antislop-audit.mjs *) Bash(node ${CLAUDE_SKILL_DIR}/../../scripts/install-template.mjs *)
---

# ANTISLOP-GAME — build the right game, honestly

## Project process (live)

!`node ${CLAUDE_SKILL_DIR}/../../scripts/gate.mjs antislop-game || echo GATE_UNAVAILABLE`

- `NO_CONFIG` → stop and run the devinit skill first.
- `CONFIG_ERROR` → repair and validate the policy before continuing; do not substitute defaults.
- Copy a template into the project with `node ${CLAUDE_SKILL_DIR}/../../scripts/install-template.mjs <skill>/templates/<file> <destination>` (it never overwrites). Templates with `{{placeholders}}` are read, filled and written instead.
- The `stopgen` section shows what you may decide yourself. Design decisions beyond it belong to the user.

## Modes (`$ARGUMENTS`)

| Argument | What to do |
|---|---|
| `start <task>` (default for a new task) | The pre-flight check below; produce a task card from [templates/task-card.md](templates/task-card.md) |
| `report` | The self-audit in [references/evidence-protocol.md](references/evidence-protocol.md), then the final report |
| `plan <version>` | Create or update `docs/roadmap/v<version>.md` from [templates/roadmap-version.md](templates/roadmap-version.md) together with the user: goal, Must/Should/Could/Won't, acceptance criteria, risks. The user decides priorities |
| `gate [phase]` | Run `node ${CLAUDE_SKILL_DIR}/scripts/gate-check.mjs [phase]`. Add `--strict` for automation: it exits 1 for any FAIL or unresolved MANUAL item. Report every FAIL and MANUAL item. Never change `process.current_phase` yourself |
| `audit` | Run `node ${CLAUDE_SKILL_DIR}/scripts/antislop-audit.mjs` (scope creep, priority violations, undocumented features, dead weight, debt). Propose a cleanup plan ranked by impact; delete nothing without approval |
| `design <feature>` | Run the feature through [references/design-analysis.md](references/design-analysis.md) and give the user a recommendation: build / shrink / postpone / cut, with reasons |
| `balance <topic>` | Follow [references/balance.md](references/balance.md): hypothesis → formula → data change → simulation ([templates/balance_sim_template.gd](templates/balance_sim_template.gd)) or playtest → changelog |
| `playtest` | Help the user record a playtest from [templates/playtest-note.md](templates/playtest-note.md) in `paths.playtests`, then triage the issues (severity × frequency) into the roadmap. You never invent observations or the verdict |

## The development loop

`roadmap item → task card → implement (ecspowerup, stopgen, gameui) → verify with evidence → report → playtest / external review → triage → next item`

Phases, gates, versioning and prioritization: [references/dev-cycle.md](references/dev-cycle.md). In short:
- **Core loop first, riskiest assumption first, vertical before horizontal.**
- All **Must** items verified before any Should or Could. Respect the WIP limit.
- Each phase has things that are not allowed. No polish in the prototype, no new features after alpha, only fixes in the RC.

## Pre-flight (before writing anything for a task)

1. **Is it in scope?** Match the current user request to the roadmap. An explicit request authorizes work within its stated scope; record a missing task without asking the user to authorize the same work again. Ask when it conflicts with approved priorities, design or content policy.
2. **Is it designed?** Find its GDD section (gdddocs `read`). Missing or `draft` → ask (standard rigor and above).
3. **Does it serve a pillar** and avoid every anti-goal? If not, say so before building.
4. **Set acceptance criteria and verification.** For a small fix, a brief note is enough. Use the task card for work that needs coordination. More than `process.max_files_per_task` files → explain the plan; request a decision only if scope or authorization is missing.
5. **Check the content policy** for every asset, text or design decision involved (stopgen).

## Evidence protocol (every report)

- **No evidence, not done.** Every claim points to real output from this session: check-only/import, test runner, `verify_scenes`, MCP screenshot or log, or a human's confirmation. Otherwise write `NOT VERIFIED: <what> — <why>`.
- **Format:** Done · Verified how (evidence) · Not done · Risks/assumptions · Next step. "Not done" includes anything asked for that you did not do.
- **Never** fabricate output, playtest results or quotes; claim fun or balance without data; weaken tests or silence warnings to get green; mark anything `verified` or `approved` yourself without the required evidence or role; rewrite acceptance criteria after the fact; shrink or expand scope silently.
- **Stuck?** Use failures to narrow the cause. If further progress needs missing information, access or a user decision, show the evidence and ask for that specific input. Continue independent work that remains possible.

The Stop hook checks successful tool results after the final observed edit. It rejects failed, unfinished and stale checks and version probes; it does not prove that a check covers the whole requested change. Inspect the output yourself. `NOT VERIFIED` admits the limitation; it does not make the work verified.

## Stop and ask the user when

- the design is ambiguous, or the GDD is silent or draft;
- the requested work conflicts with approved priorities or needs a decision outside the user's stated scope;
- the change would cut, delete or replace content, or alter an approved doc or balance outside the policy;
- a gate shows FAIL items, or MANUAL items need a human;
- checks fail for reasons you do not understand.

## Red flags

| Thought | Reality |
|---|---|
| "This small extra feature will delight players" | Unrequested extra scope needs a user decision |
| "The Must item is hard; I'll do the Could one first" | Priority violation. Musts first |
| "It probably works" | Run it, or write `NOT VERIFIED` |
| "The test is flaky; I'll skip it" | Report it. Never weaken tests to pass |
| "I'll mark it verified, it's obviously fine" | Verified needs evidence you observed |
| "Players will love this" | Only a human playtest can say that |
| "Let me tweak the numbers until it feels right" | A hypothesis, a data change, a simulation or playtest, a changelog entry |
| "Let me polish the menu" (in the prototype) | Not allowed in this phase. Find the fun first |
