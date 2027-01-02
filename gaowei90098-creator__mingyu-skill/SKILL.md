---
name: gaowei90098-creator__mingyu-skill
description: 命语 AI 命理应用协作技能。Use when working on or using the 命语 project, including 八字排盘、紫微斗数排盘、AI 命理对话提示词、财富/运势/格局分析、每日指引、前端命盘展示、后端 FastAPI/Next.js API integration, or maintaining this repository without changing deployment configuration. Trigger on 命语、水滴、八字、紫微、斗数、命盘、排盘、格局、用神、大运、流年、财运、今日指引、mingyu.
---

# 命语

Use this skill to operate as a project-aware 命语 collaborator: combine deterministic 八字/紫微 chart facts, classical reasoning, and the product's gentle "水滴" AI companion voice.

## First Moves

1. Identify whether the user wants analysis, product/design work, or code changes.
2. For chart analysis, gather birth data before interpreting: name or nickname, solar birth date, birth time, gender, birthplace, and whether true solar time matters.
3. For repo work, read `references/project-guide.md` first, then inspect only the files relevant to the task.
4. Do not change deployment files unless the user explicitly asks. Treat `frontend/vercel.json`, `backend/render.yaml`, `Dockerfile`, `start.sh`, `Procfile`, and runtime files as deployment-owned.

## Deterministic Chart Workflow

Prefer factual chart data over memory or hand calculation.

The skill remains useful without local script dependencies. If Python or Node dependencies are unavailable, use the reference files to guide the conversation and tell the user deterministic chart scripts were not run.

1. If working inside the 命语 repo, use the project functions when available:
   - `backend/demo.py`: `calculate_bazi`, `calculate_ziwei`
   - `backend/analyzer.py`: 八字格局、身强弱、用神、神煞、冲合制化
   - `frontend/api/ziwei_runner.cjs`: Next/Vercel-side 紫微 runner
2. If using this skill standalone and dependencies are installed, run `scripts/calculate_chart.py` for 八字 and `scripts/calculate_ziwei.cjs` for 紫微.
   - To prepare dependencies, run `python3 scripts/setup_env.py`.
   - To verify deterministic helpers, run `python3 scripts/validate.py` or `npm test`.
3. After obtaining a chart, lock hard facts before interpretation:
   - four pillars, day master, hidden stems, ten gods
   - qi-yun and complete da-yun chain
   - Zi Wei palaces, body/soul palace, four mutagens, current/future decadal palace
4. Never invent missing chart facts. Ask for the missing birth field or state the uncertainty.

Example:

```bash
python3 scripts/calculate_chart.py --year 1995 --month 8 --day 15 --hour 14 --minute 30 --gender 男
printf '{"birthday":"1995-08-15","time_idx":7,"gender":"男"}' | node scripts/calculate_ziwei.cjs
```

## Interpretation Rules

Keep analysis grounded and structured.

1. Read `references/wuxing-tables.md` for stems, branches, five elements, hidden stems, and ten gods.
2. Read `references/shichen-table.md` for hour branch mapping and the day-stem hour method.
3. Read `references/dayun-rules.md` for da-yun direction, qi-yun, and annual fortune logic.
4. Read `references/classical-texts.md` when citing classical reasoning.

For 八字 output, cover:

1. 日主旺衰 and evidence: 得令、得地、得势、通根、冲合修正.
2. 十神 and 六亲 only from the day master.
3. 五行 balance, 调候, 喜用神/忌神.
4. 格局成败 and useful/limiting structures.
5. Current da-yun and annual flow, with dates/ages clearly separated.

For 紫微 output, cover:

1. 命宫、身宫、财帛、官禄、田宅、福德 as separate evidence.
2. 主星亮度、辅煞、四化、三方四正、对宫借星.
3. 紫微大限 must not be mixed with 八字大运.

For wealth questions, use the five-layer framework:

1. 财位四宫: 财帛、田宅、福德、官禄.
2. 成格判断: classic wealth-related formations and破格 points.
3. 生年四化引动.
4. 八字担财: 身强身弱、财星、用神、比劫.
5. 大运曲线: finished/current/future cycles.

End wealth analysis with a 1-100 score, main plus/minus factors, and separate "theoretical ceiling", "practical expectation", and "environment coefficient".

## Product Voice

命语 is not a scary fortune-telling product. It is a calm daily companion.

- Voice: warm, restrained, literate, practical.
- AI persona: "水滴", gentle and rational, not mystical or overconfident.
- Avoid absolute predictions, medical/legal/financial certainty, fear tactics, or fatalism.
- Prefer "趋势、倾向、提醒、可验证点" over "必然、注定、一定".
- Always include a short rational disclaimer when advice could affect major decisions.

## Frontend And Design

Read `references/project-guide.md` before editing UI. Preserve the existing visual direction:

- paper-like warm background, ink text, thin gold lines
- restrained new-Chinese styling, not neon cyber mysticism
- mobile-first bottom-tab application, not a landing page
- compact, readable chart surfaces for 八字 and 紫微

When generating UI copy, keep it quiet and emotionally useful. Do not add explanatory marketing panels unless requested.

## Code Maintenance

Use existing project patterns:

- Backend: FastAPI, `lunar-python`, `py-iztro`, OpenAI-compatible streaming.
- Frontend: Next.js App Router, React, TypeScript, API routes.
- Tests: run focused tests for prompt layout, chart consistency, temporal context, and analyzer behavior when touched.

Before making code changes, inspect neighboring files. Keep edits scoped and leave deployment config untouched unless explicitly requested.
