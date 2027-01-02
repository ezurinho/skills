---
name: noburn-vercel-ai
description: Use when adding LLM cost controls or budget caps to a Vercel AI SDK app — to stop runaway spend on generateText/streamText/generateObject, cap OpenAI/Anthropic/Google costs, and enforce per-user or per-agent-run budgets. Wraps the AI SDK call with noburn's check()-before / record()-after pattern using `@noburn/sdk`.
---

# noburn + Vercel AI SDK

Add financial guardrails to a [Vercel AI SDK](https://ai-sdk.dev) app. noburn does **not**
replace the AI SDK — you keep calling `generateText` / `streamText` / `generateObject`.
noburn wraps them: `check()` **before** (block if over budget) and `record()` **after**
(log the real token cost). See the base `noburn` skill for the core concepts.

## Setup

```bash
npm install @noburn/sdk
```

```ts
// lib/noburn.ts
import { NoburnGuard } from '@noburn/sdk';

export const guard = new NoburnGuard({
  apiKey: process.env.NOBURN_API_KEY!,
  projectId: process.env.NOBURN_PROJECT_ID!,
  budgetCapUsd: 10,          // block once monthly spend crosses $10
  onError: 'allow',          // 'allow' (default) or 'block' if noburn is unreachable
});
```

Get the key + project id from [noburn.dev/dashboard](https://noburn.dev/dashboard).

## The guarded wrapper

Drop this in once and call it instead of `generateText` directly.

```ts
import { generateText, type LanguageModel } from 'ai';
import { guard } from '@/lib/noburn';

// `modelId` is the plain model name noburn prices on (e.g. 'gpt-4o', 'claude-3-5-sonnet').
export async function guardedGenerateText(
  opts: Parameters<typeof generateText>[0] & {
    modelId: string;
    endUserId?: string;
    runId?: string;
  },
) {
  const { modelId, endUserId, runId, ...aiOpts } = opts;

  const check = await guard.check({
    model: modelId,
    estimatedTokensIn: Math.ceil(JSON.stringify(aiOpts.messages ?? aiOpts.prompt ?? '').length / 4),
    estimatedTokensOut: aiOpts.maxOutputTokens ?? 500,
    endUserId,
    runId,
  });
  if (check.blocked) {
    throw new Error(`noburn blocked this call: ${check.blockReason}`);
  }

  const result = await generateText(aiOpts);

  // AI SDK v5+ uses inputTokens/outputTokens; older versions promptTokens/completionTokens.
  const u = result.usage as Record<string, number | undefined>;
  await guard.record({
    model: modelId,
    tokensIn: u.inputTokens ?? u.promptTokens ?? 0,
    tokensOut: u.outputTokens ?? u.completionTokens ?? 0,
    costUsd: 0,              // noburn prices recognized models server-side from tokens
    wasBlocked: false,
    endUserId,
    runId,
  });

  return result;
}
```

### Use it

```ts
import { openai } from '@ai-sdk/openai';

const res = await guardedGenerateText({
  modelId: 'gpt-4o',
  model: openai('gpt-4o'),
  prompt: 'Summarize this support ticket…',
  endUserId: session.user.id,   // enforces that user's per-user cap
});
```

## Notes

- **Streaming:** for `streamText`, run the same `check()` before, then `record()` after
  the stream finishes using `await result.usage` (it resolves when the stream completes).
- **Cost:** pass `costUsd: 0` for recognized models — noburn recomputes cost authoritatively
  from the token counts. For a model noburn doesn't recognize, pass the real `costUsd`.
- **Agent loops:** wrap a multi-step agent with `guard.startRun({ budgetCapUsd })`, thread
  `runId` through every `guardedGenerateText`, then `guard.endRun(runId)`.
- **Fail mode:** `onError: 'block'` makes a noburn outage fail closed (block) instead of
  fail open (allow).

## Checklist

- [ ] `@noburn/sdk` installed; `NOBURN_API_KEY` + `NOBURN_PROJECT_ID` set
- [ ] One shared `guard` instance (not one per request)
- [ ] Every `generateText`/`streamText` goes through the guarded wrapper
- [ ] `endUserId` passed wherever you have a user, for per-user caps
