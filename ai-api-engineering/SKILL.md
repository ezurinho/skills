---
name: ai-api-engineering
description: "Use when working on the PromptForge V2 AI engine: provider adapters, the model catalog, model routing, streaming, timeouts, retries, cancellation, API key resolution, or adding a new provider. Invoke for OpenAI, Anthropic, Gemini, Groq, OpenRouter, DeepSeek, Mistral and xAI integration work, adapter contracts, SSE parsing, capability classification, live model fetching, and provider-specific parameters. Skip for UI work that only calls the engine and for Supabase schema work."
---

# AI API engineering (PromptForge V2)

The AI engine lives in `v2/lib/ai/`. It has a central engine, per-provider
adapters, a model catalog with routing, a key manager and API guards. V1 has its
own AI client and must not be modified.

## Hard rules

- Work only inside `v2/`. Never edit V1 AI files.
- Never put an API key in client code, in a log line, or in an error message that
  reaches the user. Resolve keys on the server only.
- Never mark a provider or integration as complete when it was not exercised
  against the real API. Mock tests prove behaviour, not connectivity.
- Never fake a capability. If a model cannot generate images, do not present it as
  if it can.

## Layout

```
v2/lib/ai/
  types.ts          contracts: AIRequest, AIResult, AIStreamChunk, ModelConfig
  providers.ts      provider configs: baseUrl, authStyle, envKeys, keyPrefix
  errors.ts         AIProviderError, codeForStatus, redactSecrets, toProviderFailure
  ai-engine.ts      runAI, streamAI: timeout, retries, backoff, latency
  adapters/
    types.ts          AIAdapter interface
    openai-compat.ts  shared OpenAI-compatible base (complete + stream)
    openai.ts groq.ts openrouter.ts deepseek.ts mistral.ts xai.ts
    anthropic.ts      Messages API
    gemini.ts         generateContent / streamGenerateContent
    index.ts          createAdapter(providerId) factory
  model-catalog.ts  live /models fetching, TTL cache, bundled fallback
  model-manager.ts  catalog queries, validateModel, defaultModel
  model-router.ts   task and capability based routing
  key-manager.ts    user key → pool key → server env, decrypt on the server
  guards.ts         rate limit, body size, body validation
  crypto.ts         AES-256-GCM + scrypt
```

## Adapter contract

Every adapter implements `AIAdapter`:

```ts
complete(request: AIRequest, apiKey: string): Promise<AIResult>
stream(request: AIRequest, apiKey: string): AsyncGenerator<AIStreamChunk>
```

- `openai-compat.ts` is the base for OpenAI, Groq, OpenRouter, DeepSeek, Mistral
  and xAI. Override `defaultModelId()`, `extraBodyOptions()` and
  `extraHeaders()` instead of copying the whole class.
- Anthropic and Gemini have different wire formats and implement the interface
  directly.
- `createAdapter(providerId)` in `adapters/index.ts` is the only place that maps a
  provider id to a class. Add new providers there.

## Provider specifics that matter

| Provider | Endpoint | Auth | Notes |
|----------|----------|------|-------|
| OpenAI | `/chat/completions` | `Bearer` | `max_tokens` or `max_completion_tokens` |
| Groq | `/openai/v1/chat/completions` | `Bearer` | OpenAI-compatible, fast |
| OpenRouter | `/api/v1/chat/completions` | `Bearer` | send `HTTP-Referer` and `X-Title` |
| DeepSeek | `/chat/completions` | `Bearer` | OpenAI-compatible |
| Mistral | `/chat/completions` | `Bearer` | OpenAI-compatible |
| xAI | `/chat/completions` | `Bearer` | OpenAI-compatible |
| Anthropic | `/messages` | `x-api-key` + `anthropic-version` | `system` is a separate field, `max_tokens` is required |
| Gemini | `/models/{model}:generateContent` | `x-goog-api-key` | `contents`, `systemInstruction`, `generationConfig` |

- Anthropic: `max_tokens` is mandatory. Send `anthropic-version: 2023-06-01`.
  Extract `system` messages into the top-level `system` field.
- Gemini: roles are `user` and `model`. Stream with
  `:streamGenerateContent?alt=sse`. Strip the `models/` prefix from model ids.
- OpenRouter: attribution headers are optional but expected; read them from server
  environment variables, never from the client.

## Streaming

- Parse SSE by buffering until a blank line, then handle each `data:` frame.
- Always terminate on `data: [DONE]` (OpenAI-compatible) or the provider's
  equivalent.
- Emit a final chunk with `done: true` and usage when the provider reports it.
- Never assume a stream is complete because the connection closed; check the
  finish reason.

## Timeouts, retries, cancellation

- Every request takes `timeoutMs` and an `AbortSignal`. Combine the caller's signal
  with a timeout signal so cancellation and timeout both abort the fetch.
- Retry only retryable failures: 429, 5xx, and network errors. Respect
  `Retry-After` when present, otherwise use exponential backoff with jitter.
- Never retry a 400, 401, 403 or 404. Retrying an auth error just burns quota.
- `AbortError` is cancellation, not failure. Do not retry it and do not report it
  as an error.

## Model catalog and routing

- `model-catalog.ts` fetches `/models` per provider, caches for
  `CATALOG_TTL_MS`, and falls back to `BUNDLED_MODELS` when the fetch fails. The
  fallback must be reported as `source: 'bundled'` with a reason, never as live.
- `model-manager.ts` is the single read API over the catalog. `BUNDLED_MODELS` is
  the one static source; do not keep a second list.
- `model-router.ts` selects only models that are actually available. If a provider
  was never verified, do not present its models as usable.
- Classify capabilities from the model id with documented rules, and mark the
  source as heuristic when it is not confirmed by the provider.

## Keys and security

- `key-manager.ts` resolves in order: user key, pool key, server environment.
  Decryption happens on the server only.
- `crypto.ts` uses AES-256-GCM with a scrypt-derived key from a server-only secret.
- `errors.ts` exposes `redactSecrets`, which masks key patterns before a message
  is logged or returned. Run every provider error through it.
- `guards.ts` applies rate limiting and body validation. Do not bypass it in a
  route handler.

## Verification

- Unit tests mock `fetch` and assert request shape, streaming and error handling.
  Keep them in `lib/ai/__tests__/`.
- Live tests are separated: `npm run test:live` and `npm run live:check`. They skip
  with a clear SKIPPED status when no key is present. Never turn a skipped live
  test into a pass.
- Run `npx tsc --noEmit` and `npm test` before reporting.
- State plainly which providers were exercised against a real API and which were
  not.

## Common pitfalls

- Copying an adapter instead of extending `OpenAICompatAdapter`.
- Forgetting `max_tokens` for Anthropic.
- Sending `system` as a message to Anthropic instead of the top-level field.
- Retrying a 401 or 404.
- Reporting a provider as working when only a mock test ran.
- Leaking a key through an error message or a log line.