---
name: noburn
description: Use when adding LLM cost controls, budget caps, or financial guardrails to an AI app — to stop runaway AI spend, cap OpenAI/Anthropic/Gemini costs, enforce per-user or per-agent-run budgets, and block calls before they go over budget. Wires noburn's check()-before / record()-after pattern around the developer's existing LLM calls (Node `@noburn/sdk` or Python `noburn`).
---

# noburn — financial guardrails for LLM agents

noburn enforces budgets on LLM spend. You call it **before** each LLM call to decide
whether the call is allowed (`check`), then **after** the call to record what it actually
cost (`record`). noburn does **not** call the LLM for you — it wraps the developer's own
call. The flow is always:

```
guard.check(...)  →  if blocked, bail out  →  developer's own LLM call  →  guard.record(...)
```

## When to apply this skill

Use it when a developer asks to:
- "add LLM cost controls / budget guardrails / a spend cap"
- "stop runaway AI spend" / "don't let our OpenAI/Anthropic bill blow up"
- "cap cost per user" or "cap cost per agent run"
- "block LLM calls when we go over budget"

## Step 1 — Install the SDK

| Language | Install | Import |
|---|---|---|
| Node.js (18+) | `npm install @noburn/sdk` | `import { NoburnGuard } from '@noburn/sdk'` |
| Python (3.9+) | `pip install noburn` | `from noburn import NoburnGuard` |

Both SDKs are at v0.1.0. The API base is `https://noburn.dev`.

## Step 2 — Get credentials

The developer needs an SDK key (`sk-nb-…`) and a project id from the dashboard at
[noburn.dev/dashboard](https://noburn.dev/dashboard). Store them as env vars — never
hardcode the key:

```
NOBURN_API_KEY=sk-nb-xxxxxxxxxxxxxxxx
NOBURN_PROJECT_ID=your-project-id
```

## Step 3 — Create one guard per project

Instantiate the guard **once** and reuse it across requests.

**Node.js**

```typescript
import { NoburnGuard } from '@noburn/sdk';

export const guard = new NoburnGuard({
  apiKey: process.env.NOBURN_API_KEY!,
  projectId: process.env.NOBURN_PROJECT_ID!,
  budgetCapUsd: 10.0,        // block once monthly project spend exceeds $10
  onError: 'allow',          // 'allow' = fail open (default), 'block' = fail closed
});
```

**Python**

```python
import os
from noburn import NoburnGuard

guard = NoburnGuard(
    api_key=os.environ["NOBURN_API_KEY"],
    project_id=os.environ["NOBURN_PROJECT_ID"],
    budget_cap_usd=10.00,     # block once monthly project spend exceeds $10
    on_error="allow",         # "allow" = fail open (default), "block" = fail closed
)
```

`on_error` controls behavior when noburn is unreachable: `'allow'` lets the call through
(never breaks the app), `'block'` blocks with `block_reason="noburn_unreachable"`.

## Step 4 — Wrap each LLM call: check before, record after

Find every place the code calls an LLM provider and bracket it. **Do not** remove or
replace the developer's existing call — wrap it.

**Node.js (OpenAI shown; the pattern is the same for any provider)**

```typescript
import OpenAI from 'openai';
import { guard } from './noburn';

const openai = new OpenAI();
const model = 'gpt-4o';

// 1. CHECK before the call
const check = await guard.check({
  model,
  estimatedTokensIn: 1500,
  estimatedTokensOut: 500,
  endUserId: userId,          // optional — enforces this user's per-user cap
});

if (check.blocked) {
  // Handle gracefully — do NOT make the LLM call
  return Response.json(
    { error: 'Budget exceeded', reason: check.blockReason },
    { status: 402 },
  );
}

// 2. The developer's own LLM call
const response = await openai.chat.completions.create({
  model,
  messages: [{ role: 'user', content: prompt }],
});

// 3. RECORD the actual cost after the call
await guard.record({
  model,
  tokensIn: response.usage!.prompt_tokens,
  tokensOut: response.usage!.completion_tokens,
  costUsd: response.usage!.prompt_tokens * 0.0000025
         + response.usage!.completion_tokens * 0.00001,
  wasBlocked: false,
  endUserId: userId,
});
```

**Python**

```python
import openai
from noburn_guard import guard   # wherever you created the guard

model = "gpt-4o"

# 1. CHECK before the call
check = guard.check(
    model=model,
    estimated_tokens_in=1500,
    estimated_tokens_out=500,
    end_user_id=user_id,        # optional — enforces this user's per-user cap
)

if check.blocked:
    # Handle gracefully — do NOT make the LLM call
    raise BudgetExceeded(check.block_reason)

# 2. The developer's own LLM call
response = openai.chat.completions.create(
    model=model,
    messages=[{"role": "user", "content": prompt}],
)

# 3. RECORD the actual cost after the call
guard.record(
    model=model,
    tokens_in=response.usage.prompt_tokens,
    tokens_out=response.usage.completion_tokens,
    cost_usd=response.usage.prompt_tokens * 0.0000025
            + response.usage.completion_tokens * 0.00001,
    was_blocked=False,
    end_user_id=user_id,
)
```

### Costing rule

Recognized models (gpt-4o / 4.1, o3 / o4, claude 3.5 / 3.7 / 4, gemini, deepseek,
mistral, llama) are priced **automatically server-side** — you can omit `costUsd` on
`check()`. For any **unrecognized** model, pass `costUsd` (Node) / `cost_usd` (Python)
explicitly on both `check()` and `record()`.

## Step 5 (optional) — Bound agent loops with a per-run cap

For agent loops that make many LLM calls, wrap the whole loop in a run with its own cap,
separate from the project and per-user caps. Thread `runId` through every `check`/`record`.

**Node.js**

```typescript
const run = await guard.startRun({ budgetCapUsd: 0.5 }); // cap this agent run at $0.50

try {
  while (!done) {
    const check = await guard.check({
      model: 'gpt-4o',
      estimatedTokensIn: 1000,
      estimatedTokensOut: 300,
      runId: run.runId,
    });
    if (check.blocked) break;   // e.g. blockReason === 'run_budget_exceeded'

    const response = await openai.chat.completions.create({ /* ... */ });

    await guard.record({
      model: 'gpt-4o',
      tokensIn: response.usage!.prompt_tokens,
      tokensOut: response.usage!.completion_tokens,
      costUsd: estimateCost(response),
      wasBlocked: false,
      runId: run.runId,
    });
  }
} finally {
  await guard.endRun(run.runId);  // { status: 'completed' | 'budget_exceeded', spendUsd }
}
```

**Python**

```python
run = guard.start_run(budget_cap_usd=0.50)  # cap this agent run at $0.50

try:
    while not done:
        check = guard.check(
            model="gpt-4o",
            estimated_tokens_in=1000,
            estimated_tokens_out=300,
            run_id=run.run_id,
        )
        if check.blocked:        # e.g. block_reason == "run_budget_exceeded"
            break

        response = openai.chat.completions.create(...)

        guard.record(
            model="gpt-4o",
            tokens_in=response.usage.prompt_tokens,
            tokens_out=response.usage.completion_tokens,
            cost_usd=estimate_cost(response),
            was_blocked=False,
            run_id=run.run_id,
        )
finally:
    guard.end_run(run.run_id)    # status: "completed" | "budget_exceeded"
```

`start_run()` / `startRun()` **raises/throws** on network or auth failure (a run must be
registered before you proceed), unlike `check()`.

## block_reason values

When `blocked` is true, `blockReason` / `block_reason` is one of:

| Value | Meaning |
|---|---|
| `budget_exceeded` | The project's monthly cap was hit |
| `user_budget_exceeded` | The `endUserId`'s per-user cap was hit |
| `run_budget_exceeded` | The agent run's `budgetCapUsd` was hit |
| `policy_rule` | A server-side policy rule blocked the call |
| `plan_limit_exceeded` | The noburn plan's limit was reached |
| `noburn_unreachable` | API unreachable and `onError: 'block'` was set |

## Framework shortcut — Next.js middleware (Node)

Gate a whole route group before any handler runs:

```typescript
// middleware.ts
import { NoburnGuard } from '@noburn/sdk';

const guard = new NoburnGuard({
  apiKey: process.env.NOBURN_API_KEY!,
  projectId: process.env.NOBURN_PROJECT_ID!,
  budgetCapUsd: 50,
});

export async function middleware(request: NextRequest) {
  if (request.nextUrl.pathname.startsWith('/api/ai')) {
    const check = await guard.check({
      model: 'gpt-4o',
      estimatedTokensIn: 1000,
      estimatedTokensOut: 500,
      endUserId: request.headers.get('x-user-id') ?? undefined,
    });
    if (check.blocked) {
      return Response.json(
        { error: 'Budget exceeded', code: 'BUDGET_EXCEEDED' },
        { status: 402 },
      );
    }
  }
}
```

## Checklist for the integration

- [ ] SDK installed (`@noburn/sdk` or `noburn`)
- [ ] `NOBURN_API_KEY` + `NOBURN_PROJECT_ID` in env (key never hardcoded)
- [ ] One shared `NoburnGuard` instance with a `budgetCapUsd`
- [ ] Every LLM call has `check()` before it that bails out when `blocked`
- [ ] Every LLM call has `record()` after it with the real token counts / cost
- [ ] Unrecognized models pass an explicit `costUsd` / `cost_usd`
- [ ] (Agents) loops wrapped in `startRun` / `endRun` with `runId` threaded through
- [ ] `record()` is fire-and-forget — call `guard.flush()` before the process exits to drain queued events

## Reference

- Full SDK reference: `reference.md` (in this skill)
- Live docs: https://noburn.dev/docs/sdk-reference
