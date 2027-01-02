---
name: prompt-router
description: Optimize a user's rough prompt and recommend relevant registered Skills or Tools when they ask for prompt improvement, capability selection, or routing guidance. Do not use for ordinary tasks that can be answered directly without routing help.
---

# Prompt Router

Turn a rough request into a clear, copy-ready prompt and explain the smallest set of registered capabilities that can help. Do not execute the underlying request in the same turn.

## Sources

Before routing, read these project files:

- `docs/MISSION.md` for intent and boundaries.
- `docs/ROADMAP.md` for phase priorities and acceptance gates.
- `config/skill-map.yaml` for capability availability and invocation.
- `docs/SKILL_MAP.md` for status and recommendation policy.

Treat the YAML registry as authoritative. Recommend `available` capabilities as ready to use. Present `optional` capabilities only with their prerequisites. Never present `planned` capabilities as usable.

## Response

Respond in the user's language. Keep the user's original goal and scope; do not invent deliverables or authorization. Return:

1. A one- or two-sentence intent summary.
2. Only the prompt gaps that materially affect the result.
3. A copy-ready optimized prompt in a fenced text block.
4. A compact recommendation table with capability, kind, reason, invocation, and availability.
5. A confirmation line asking whether to proceed with the optimized prompt and selected capabilities.

Ask a question before producing the final optimized prompt only when a missing choice would materially change the task. Otherwise make conservative assumptions and label them.

Stop after requesting confirmation. Do not call recommended tools, invoke other skills, edit files, send messages, publish, or execute the optimized task until the user confirms.
