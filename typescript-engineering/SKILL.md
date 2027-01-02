---
name: typescript-engineering
description: "Use when writing or changing TypeScript in PromptForge V2: types, interfaces, generics, unions, narrowing, error handling, async code, or when tsc reports errors. Invoke for adapter and engine contracts (AIRequest, AIResult, ModelConfig, AIStreamChunk), discriminated unions for provider results, replacing 'any', fixing type inference failures, tsconfig changes, and keeping strict mode clean. Skip for plain JavaScript with no type surface and for CSS or markup work."
---

# TypeScript engineering (PromptForge V2)

PromptForge V2 is strict TypeScript. `v2/tsconfig.json` has `strict: true`,
`noEmit`, `isolatedModules` and the `@/*` path alias mapped to the project root.

## Hard rules

- Work only inside `v2/`. Never edit V1 TypeScript files.
- Do not weaken the configuration to make an error disappear. Do not turn off
  `strict`, do not add `@ts-ignore`, and do not cast to `any` to silence a real
  type problem.
- Never report a typecheck as passing unless `npx tsc --noEmit` actually exited
  cleanly.

## Core AI types

The AI engine contracts live in `v2/lib/ai/types.ts`. Read that file before
changing an adapter, the engine or the router.

- `ProviderId` — union of the eight providers: `openai`, `anthropic`, `gemini`,
  `groq`, `openrouter`, `deepseek`, `mistral`, `xai`.
- `ModelCapability` — `chat`, `vision`, `code`, `embedding`, `image_gen`,
  `audio_gen`, `video_gen`.
- `ModelConfig` — catalog entry: id, provider, capabilities, context length,
  `available`, `capabilitiesSource`, `source`.
- `AIRequest` — model selection (`provider`, `model`, `task`), `messages`,
  `providerOptions`, `timeoutMs`, `retries`, `signal`.
- `AIResult` — `text`, `model`, `provider`, `usage`, `latencyMs`, `finishReason`.
- `AIStreamChunk` — `delta`, `done`, `usage`, `finishReason`.
- `CatalogStatus` — live catalog outcome: `source` (`live` | `bundled`),
  `available`, `reason`, `fetchedAt`.

When you add a field, update every producer and consumer. The compiler will point
at them; follow it instead of casting.

## Discriminated unions for provider outcomes

Provider calls either succeed or fail in a known way. Model the result as a union
rather than returning a loose object with optional fields:

```ts
type CatalogResult =
  | { ok: true; models: ModelConfig[]; status: CatalogStatus }
  | { ok: false; status: CatalogStatus }
```

Narrow on the discriminant (`if (result.ok)`) so the compiler proves which fields
exist. Never add a field that is only meaningful in one branch to the shared shape.

## Narrowing instead of casting

- Prefer `typeof`, `in`, `Array.isArray` and explicit predicates over `as`.
- When parsing untrusted JSON (provider responses), narrow field by field. A
  provider may omit a field or change its type; assume nothing.
- Use `unknown` for values that come from outside the program, then narrow. Do not
  use `any` for external data.
- For optional provider fields, check presence before use rather than using a
  non-null assertion (`!`).

## Async and errors

- Every network call takes an `AbortSignal` and a timeout. Thread the signal
  through instead of creating a fresh one deep in the call stack.
- Model errors as a typed class (`AIProviderError`) with a stable `code`
  (`AIErrorCode`), a status and a safe message. Never put a raw provider error
  message into a user-facing string without redaction.
- Do not swallow errors. If a catch block cannot recover, rethrow a typed error
  with context.
- `AbortError` is not a failure. Distinguish cancellation from a real error before
  deciding whether to retry.

## Immutability and reuse

- Treat `ModelConfig` and `ProviderConfig` as read-only. Build new objects with
  spread instead of mutating shared catalog entries.
- Keep helpers pure where possible. `model-manager.ts` and `model-router.ts` are
  pure functions over the catalog; keep them that way so they stay testable.

## tsconfig notes

- `types: ["vitest/globals", "node"]` is required so the Vitest suites typecheck.
  Do not remove it.
- The `@/*` alias points at the `v2/` root. Use it for cross-module imports.
- `exclude` covers `node_modules`, `playwright-report` and `test-results`.

## Verification

- Run `npx tsc --noEmit` (with a raised heap in a small sandbox) and fix every
  error before moving on.
- Run `npm test` and keep the existing suites green.
- Do not delete or skip a test to make the typecheck pass.

## Common pitfalls

- `any` spreading through an adapter and hiding a real contract break.
- Non-null assertions on provider fields that are genuinely optional.
- Forgetting to update a consumer when a field is added to `AIRequest`.
- Using `as` to force a provider payload into `ModelConfig` without validating it.
- Claiming a typecheck passed when the command was killed or never run.