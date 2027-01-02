---
name: Larkspur-Wang__lark-codex-goal
description: Use when the user writes /goal, goal, 长期目标, 持续推进, 反复迭代, 成熟产品, 完整走查, or asks Codex to keep working until a large objective is complete. Compile vague goals into measurable goal packets, acceptance checklists, eval loops, tracking docs, and a final /goal-ready execution prompt before implementation.
metadata:
  short-description: Compile rough goals into measurable Codex goal packets
---

# Lark Codex Goal

## Purpose

This skill is a goal compiler. It turns a rough ambition into a measurable, reviewable execution packet before Codex enters a long-running `/goal` loop.

Do not treat `/goal` as permission to immediately implement if the target is still vague. First make the goal falsifiable.

## Core Rule

When a user gives a broad goal, pause implementation and produce a Goal Packet. Ask for confirmation before execution unless the user has already provided an approved Goal Packet with clear metrics and says to run it.

If the user explicitly asks to create files, create the packet in the workspace. Otherwise, draft the packet in the response.

## Goal Packet

A complete packet has these sections or files:

- `GOAL.md`: objective, background, constraints, non-goals, risks, owner assumptions
- `CHECKLIST.md`: pass/fail acceptance checklist with measurable evidence
- `EVALS.md`: fastest useful eval, full release eval, commands, screenshots, logs, manual checks
- `PLAN.md`: staged implementation plan with dependencies and stop points
- `EXPERIMENTS.md`: attempts, results, decisions, and abandoned paths
- `EXPERIMENT_NOTES.md`: chronological working notes for long context-compacted runs

Use `scripts/scaffold_goal_packet.py` when the user wants packet files generated.

## Quantification Gate

Before execution, every large goal must define:

- Primary success metric
- Guardrail metrics
- Non-goals
- Stop condition
- Rollback condition
- Fastest feedback loop
- Full acceptance evidence
- Open questions or assumptions

If any of these are missing, ask up to three concise clarification questions. If the answer is reasonably inferable, state assumptions and proceed to draft the packet.

## NanoFold Principle

For every large target, design a tiny fixed benchmark that is cheap to run but representative enough to guide iteration.

Examples:

- Frontend: fixed viewports, screenshots, overflow checks, keyboard/mouse smoke
- Desktop app: packaged launch, menu-bar placement, Computer Use click path, screenshots
- LLM/DJ output: fixed prompt set, length limits, tone rubric, banned phrases, raw-output checks
- Runtime: API smoke, provider failure mode, logs, privacy redaction, no silent fallback
- Data/model work: small sampled dataset before full expensive run

Prefer one fast benchmark that can run repeatedly over one perfect benchmark that no one runs.

## Confirmation Gate

After drafting the Goal Packet, summarize:

- What will be optimized
- How success will be measured
- What will not be changed
- What evidence will be collected
- What files will track progress

Then ask the user to confirm, revise, or explicitly start execution.

## Execution Prompt

After confirmation, produce a final `/goal` prompt that points Codex at the packet:

```text
/goal Read <packet-dir>/GOAL.md, CHECKLIST.md, EVALS.md, PLAN.md, EXPERIMENTS.md, and EXPERIMENT_NOTES.md. Execute the plan in small verified iterations. Update EXPERIMENTS.md after each attempt, keep CHECKLIST.md current, run the fastest eval after each meaningful change, run the full acceptance eval before finalizing, and stop if a rollback condition is hit.
```

If the current environment supports direct execution and the user explicitly says to proceed, execute the plan instead of only printing the prompt.

## Quality Rules

- Make checklist items binary: pass/fail, not vibes.
- Tie each checklist item to evidence: command output, screenshot, log, file diff, or manual observation.
- Keep packet docs concise enough to survive context compaction.
- Record failed attempts; do not erase them from `EXPERIMENTS.md`.
- Do not let implementation scope grow without updating `GOAL.md` and getting confirmation for material scope changes.
- For product work, include both user-visible acceptance and engineering acceptance.
- For provider-dependent systems, include explicit "no silent fallback" checks.

## File Scaffolding

To create packet files:

```bash
python3 ~/.codex/skills/lark-codex-goal/scripts/scaffold_goal_packet.py <goal-slug> --root <workspace>/goals --title "<Human Title>"
```

Use a short lowercase slug, for example `moodio-desktop-pet-release` or `dj-segue-prewarm`.
