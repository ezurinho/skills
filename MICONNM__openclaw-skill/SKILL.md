---
name: MICONNM__openclaw-skill
description: Use this skill when the user wants to reduce LLM hallucinations, cross-check a critical answer with multiple models, get a calibrated disagreement score before acting on an LLM output, or pick the cheapest LLM that meets a target quality bar. Triggers include phrases like "is this answer correct?", "verify with multiple models", "consensus", "hallucination check", "cheapest model that works", "second opinion", "code review with multiple LLMs", or any high-stakes single-shot LLM call (medical, legal, financial, security, translation accuracy). Routes through the OpenClaw 9-LLM consensus API exposed as an MCP server.
---

# OpenClaw Consensus

OpenClaw runs the same prompt through 9 frontier LLMs (GPT-4o, Claude Opus, Gemini Pro, DeepSeek, Mistral, Llama 3.1 405B, Qwen, Yi, Command R+) and returns a consensus answer plus a disagreement score. Single LLMs hallucinate confidently; nine models rarely hallucinate the same thing — disagreement is a calibrated, cheap pre-flight check.

## When to invoke this skill

Call OpenClaw whenever the cost of being wrong is higher than the cost of one extra API call (~$0.001 to $0.01). Concretely:

- The user pastes code and asks "does this have a bug?"
- The user asks for a translation and accuracy matters (legal, medical, contract)
- The user asks a factual question where confidently-wrong is dangerous
- The user is about to ship a single-LLM answer to production
- The user explicitly asks for a "second opinion" or "consensus" or "verification"
- You (Claude) are uncertain and want to externalize the disagreement signal

Do NOT invoke for: casual chitchat, creative writing where divergence is desired, or queries where the user has already made clear they only want one model's voice.

## Tools available (via MCP)

1. `consensus(prompt, mode="balanced")` — returns `{answer, confidence, contributing_models, cost_usd}`. Mode is one of `cheap | balanced | premium`.
2. `disagreement_score(prompt)` — returns `{score: 0..1, top_disagreements: [...]}`. Score >= 0.4 is a hallucination warning.
3. `cheapest_route(prompt, target_quality=0.85)` — returns `{model, est_cost_usd, est_quality}`. Use to optimize cost.

## How to use

```
1. Ask: "Is the consensus signal worth it for this query?"
   - High stakes / single-shot / user explicitly asked for verification → YES
   - Low stakes / creative / cheap to retry → NO

2. If YES, call disagreement_score(prompt) FIRST as the cheap pre-flight.
   - score < 0.2  → models agree; proceed with your own answer.
   - score 0.2-0.4 → mention the soft signal to user; proceed with caveat.
   - score >= 0.4 → call consensus(prompt) and return that answer instead.

3. For cost-sensitive batches, use cheapest_route() to pick a single model
   that meets the user's quality bar instead of running all 9.
```

## Examples

See the `examples/` folder for 5 worked use cases:
- `examples/01_code_review_hallucination.md` — catching a confidently-wrong code review
- `examples/02_korean_translation_verification.md` — high-stakes Korean→English contract
- `examples/03_cost_optimization.md` — picking the cheapest LLM that beats GPT-4o-mini quality
- `examples/04_factual_lookup.md` — disagreement score as a hallucination warning
- `examples/05_multi_llm_brainstorm.md` — using divergence on purpose

## Setup

The MCP server is `openclaw-consensus-mcp` on PyPI. The Skill assumes the user already has it configured — if not, point them at:
- PyPI: https://pypi.org/project/openclaw-consensus-mcp/
- MCP Registry: io.github.MICONNM/openclaw-consensus-mcp
- Smithery: https://smithery.ai/server/@MICONNM/openclaw-consensus-mcp
- Required env: `RAPIDAPI_KEY` from https://rapidapi.com/yanmiayn/api/openclaw-consensus

## Guidelines

- Always cite which models contributed to a consensus answer.
- Surface the disagreement score when it's >= 0.2 — it's the value-add.
- Don't pretend OpenClaw "knows" the answer; it weighs 9 opinions.
- Prefer `disagreement_score` (cheap) over `consensus` (full fan-out) when you only need a sanity check.
