---
name: atlas-multi-agent-trading-system
description: 4-layer progressive filtering multi-agent system for trading signal generation, validation, and execution.
title: ATLAS Multi-Agent Trading System
category: finance-legal
author: NeuroCluster
tags:
  - trading
  - multi-agent
  - finance
  - orchestration
metadata:
  surfaces:
    - ide
    - cli
  compatible_agents:
    - cursor
    - claude-code
    - generic
---

# ATLAS: Multi-Agent Trading System

## Overview
ATLAS is a 4-layer progressive filtering multi-agent system designed to generate, validate, and execute trading signals. Each layer specializes in a specific domain, reducing noise and increasing conviction before reaching the final decision layer.

## Architecture & Layers

### Layer 1: Macro (10 Agents)
**Purpose:** Assess the global macro environment and produce a regime signal (`RISK_ON`, `RISK_OFF`, `NEUTRAL`).
**Agents:** Central Bank, Geopolitical, China, Dollar, Yield Curve, Commodities, Volatility, Emerging Markets, News Sentiment, Institutional Flow.
**Output Format:**
```json
{
  "signal": "BULLISH | BEARISH | NEUTRAL",
  "conviction": 1-100,
  "rationale": "key reasoning"
}
```

### Layer 2: Sector Desks (7 Agents)
**Purpose:** Identify long/short opportunities within sectors, calibrated by the Layer 1 regime.
**Agents:** Semiconductor, Energy, Biotech, Consumer, Industrials, Financials, Relationship Mapper.
**Output Format:**
```json
{
  "sector_view": "OVERWEIGHT | NEUTRAL | UNDERWEIGHT",
  "top_long": {"ticker": "XXXX", "conviction": 80, "thesis": "..."},
  "top_short": {"ticker": "YYYY", "conviction": 60, "thesis": "..."}
}
```

### Layer 3: Superinvestors (4 Agents)
**Purpose:** Filter sector picks through distinct investment philosophies.
**Agents:** Druckenmiller (Macro/Momentum), Aschenbrenner (AI/Compute), Baker (Deep Tech), Ackman (Quality).
**Output Format:**
```json
{
  "portfolio_review": [{"ticker": "XXXX", "verdict": "HOLD | ADD | TRIM | EXIT", "rationale": "..."}],
  "missing_name": {"ticker": "YYYY", "thesis": "..."}
}
```

### Layer 4: Decision (4 Agents)
**Purpose:** Final synthesis, adversarial risk review, and execution.
**Agents:** CRO (Risk/Adversarial), Alpha Discovery (Idea Generation), Autonomous Execution (Sizing), CIO (Final Decision).
**Output Format:**
```json
{
  "actions": [{"ticker": "XXXX", "action": "BUY", "shares": 100, "rationale": "..."}],
  "portfolio_exposure": {"gross": 0.8, "net": 0.3},
  "risk_commentary": "..."
}
```

## Execution Workflow
1. **06:00** Market data refresh
2. **06:05** Layer 1 runs in parallel → Regime signal published
3. **06:15** Layer 2 runs in parallel → Sector picks published
4. **06:30** Layer 3 runs in parallel → Filtered ideas published
5. **06:45** CRO adversarial review
6. **06:50** CIO synthesises weighted views → Final decisions
7. **07:00** Trade execution (if market open)

## Cross-Layer Communication
Layers communicate via structured JSON state files in `data/state/`:
- `macro_regime.json`
- `sector_picks.json`
- `superinvestor_views.json`
- `cro_review.json`
- `portfolio_actions.json`

## Self-Improvement: Autoresearch Loop
Inspired by Karpathy's autoresearch, ATLAS optimizes agent prompts based on performance (Sharpe ratio).
1. Identify lowest-performing agent (rolling 60-day Sharpe).
2. Generate ONE targeted prompt modification.
3. Create git branch, run for 5 trading days.
4. Calculate new Sharpe. If improved → merge; else → revert.
5. Update Darwinian weights: Top quartile agents get weight up to 2.5, bottom quartile down to 0.3.

## Technology Stack
- **LLM:** Claude Sonnet via Anthropic API
- **Orchestration:** Python async pipeline
- **State:** JSON files for positions, scores, prompts
- **Version Control:** Git for prompt evolution tracking
