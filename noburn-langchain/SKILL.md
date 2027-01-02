---
name: noburn-langchain
description: Use when adding LLM cost controls or budget caps to a LangChain app (Python or JS) — to stop runaway spend on chains/agents, cap OpenAI/Anthropic/Google costs, and enforce per-user or per-agent-run budgets. Wraps LangChain model calls with noburn's check()-before / record()-after pattern (`noburn` PyPI / `@noburn/sdk` npm).
---

# noburn + LangChain

Add financial guardrails to a [LangChain](https://www.langchain.com) app. noburn wraps your
model calls: `check()` **before** (block if over budget), `record()` **after** (log the real
token cost from the response's `usage_metadata`). noburn doesn't replace LangChain — you keep
your chains/agents. See the base `noburn` skill for the core concepts.

## Python

```bash
pip install noburn langchain-openai
```

```python
from noburn import NoburnGuard
from langchain_openai import ChatOpenAI

guard = NoburnGuard(
    api_key=os.environ["NOBURN_API_KEY"],
    project_id=os.environ["NOBURN_PROJECT_ID"],
    budget_cap_usd=10.0,        # block once monthly spend crosses $10
    on_error="allow",          # or "block" to fail closed if noburn is unreachable
)
model = ChatOpenAI(model="gpt-4o")

def guarded_invoke(messages, *, user_id=None, run_id=None):
    check = guard.check(
        model="gpt-4o",
        estimated_tokens_in=sum(len(str(m)) for m in messages) // 4,
        estimated_tokens_out=500,
        end_user_id=user_id,
        run_id=run_id,
    )
    if check.blocked:
        raise RuntimeError(f"noburn blocked this call: {check.block_reason}")

    res = model.invoke(messages)

    usage = res.usage_metadata or {}   # {'input_tokens', 'output_tokens', 'total_tokens'}
    guard.record(
        model="gpt-4o",
        tokens_in=usage.get("input_tokens", 0),
        tokens_out=usage.get("output_tokens", 0),
        cost_usd=0.0,              # noburn prices recognized models server-side
        was_blocked=False,
        end_user_id=user_id,
        run_id=run_id,
    )
    return res
```

## JavaScript / TypeScript

```bash
npm install @noburn/sdk @langchain/openai @langchain/core
```

```ts
import { NoburnGuard } from '@noburn/sdk';
import { ChatOpenAI } from '@langchain/openai';
import type { BaseMessageLike } from '@langchain/core/messages';

const guard = new NoburnGuard({
  apiKey: process.env.NOBURN_API_KEY!,
  projectId: process.env.NOBURN_PROJECT_ID!,
  budgetCapUsd: 10,
});
const model = new ChatOpenAI({ model: 'gpt-4o' });

export async function guardedInvoke(
  messages: BaseMessageLike[],
  opts?: { endUserId?: string; runId?: string },
) {
  const check = await guard.check({
    model: 'gpt-4o',
    estimatedTokensIn: Math.ceil(JSON.stringify(messages).length / 4),
    estimatedTokensOut: 500,
    endUserId: opts?.endUserId,
    runId: opts?.runId,
  });
  if (check.blocked) throw new Error(`noburn blocked this call: ${check.blockReason}`);

  const res = await model.invoke(messages);

  const u = res.usage_metadata; // { input_tokens, output_tokens, total_tokens }
  await guard.record({
    model: 'gpt-4o',
    tokensIn: u?.input_tokens ?? 0,
    tokensOut: u?.output_tokens ?? 0,
    costUsd: 0,
    wasBlocked: false,
    endUserId: opts?.endUserId,
    runId: opts?.runId,
  });
  return res;
}
```

## Notes

- **Where to put the check:** `check()` must run *before* `invoke`/`ainvoke` so it can block.
  Recording is done from the returned message's `usage_metadata` (token counts are exact).
- **Cost:** `cost_usd=0` for recognized models — noburn recomputes cost from tokens. Pass a
  real cost only for a model noburn doesn't recognize.
- **Agents / multi-step chains:** bound the whole run with `guard.start_run(budget_cap_usd=…)`
  and thread `run_id` through every guarded call, then `guard.end_run(run_id)` — enforces a
  hard per-run cap so one agent can't blow the budget in a loop.
- **Auto-recording:** you can also record from a LangChain `BaseCallbackHandler.on_llm_end`,
  but keep `check()` as an explicit pre-call gate (callbacks can't block the call).

## Checklist

- [ ] `noburn` / `@noburn/sdk` installed; `NOBURN_API_KEY` + `NOBURN_PROJECT_ID` set
- [ ] One shared `guard` instance
- [ ] `check()` before every model `invoke`; bail when `blocked`
- [ ] `record()` after, reading `usage_metadata`
- [ ] `end_user_id` / `run_id` threaded through for per-user and per-run caps
