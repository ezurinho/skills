---
name: llm-app-development
description: Use when building production LLM-backed products — architecture, streaming, state, fallbacks, evaluation
---

# LLM Application Development

## When to Use
- Building a product feature backed by a large language model (chat, summarization, extraction, agents)
- Integrating multiple providers (OpenAI, Anthropic, Google, open models) behind one interface
- Introducing streaming responses, tool use, or stateful multi-turn conversations
- Designing failure handling, retries, rate limits, and cost controls for LLM calls
- Planning offline and online evaluation of model-generated outputs
- Moving a prototype notebook into a real application

## When NOT to Use
- Simple deterministic tasks where a regex, SQL query, or rules engine is sufficient
- Pure research or one-off data exploration in a notebook
- Batch ETL where no natural-language reasoning is needed
- Hard real-time systems with sub-100ms latency budgets and no room for fallback

## Core Principles
1. **Treat the model as an untrusted dependency:** assume outputs are occasionally wrong, malformed, or unsafe, and validate everything.
2. **Separate policy from transport:** keep prompts, model selection, and tool definitions out of HTTP handlers; put them in an application service.
3. **Stream by default:** users judge LLM products by time-to-first-token, not total latency.
4. **Observable by design:** log prompts, responses, token counts, latency, and model/version for every call.
5. **Evaluate continuously:** ship a golden set of inputs and run them on every prompt or model change.
6. **Budget every call:** set max tokens, timeouts, per-user quotas, and cost alarms from day one.
7. **Provider portability:** abstract the model interface so swapping vendors is a config change, not a rewrite.

## Step-by-Step Execution
1. Define the use case as a typed contract: input schema, output schema, success criteria, latency and cost budgets.
2. Draft a structured prompt (system + user + optional few-shot) and validate it against 10–20 representative inputs by hand.
3. Introduce a `LlmClient` interface with `complete`, `stream`, and `tool` methods; implement one adapter per provider.
4. Wrap the client in a `PromptService` that owns prompt templates, schema validation, retries, and metrics.
5. Add streaming with server-sent events or WebSockets; design the UI for partial tokens and graceful cancellation.
6. Implement structured output using JSON mode, schema-constrained decoding, or tool calling; validate with zod/pydantic.
7. Add fallbacks: cheaper model on first attempt, stronger model on parse failure, hard cap on retries.
8. Build a golden-set evaluator that runs on CI with pass/fail thresholds per metric.
9. Instrument tracing (one span per LLM call), log token counts, and export cost per request.
10. Harden: prompt-injection tests, rate limits per user, PII redaction, content filters on input and output.

## Key Patterns / Examples

```typescript
// Provider-neutral LLM interface
export interface LlmClient {
  complete(input: LlmRequest): Promise<LlmResponse>;
  stream(input: LlmRequest): AsyncIterable<LlmChunk>;
}

export interface LlmRequest {
  readonly system: string;
  readonly messages: ReadonlyArray<{ role: "user" | "assistant"; content: string }>;
  readonly maxTokens: number;
  readonly temperature: number;
  readonly stopSequences?: readonly string[];
  readonly tools?: readonly ToolDefinition[];
}

// Application service — owns prompt, validation, retries
export class ExtractInvoiceService {
  constructor(
    private llm: LlmClient,
    private log: Logger,
    private metrics: Metrics,
  ) {}

  async extract(raw: string, requestId: string): Promise<Invoice> {
    const prompt = buildExtractPrompt(raw);
    const started = Date.now();

    const response = await this.withFallback(prompt);

    const parsed = InvoiceSchema.safeParse(JSON.parse(response.text));
    if (!parsed.success) {
      this.log.error("llm.extract.parse_failed", { requestId, err: parsed.error });
      throw new ExtractionError("invalid model output");
    }

    this.metrics.record("llm.extract", {
      model: response.model,
      inputTokens: response.usage.input,
      outputTokens: response.usage.output,
      latencyMs: Date.now() - started,
    });
    return parsed.data;
  }

  private async withFallback(prompt: LlmRequest): Promise<LlmResponse> {
    try {
      return await this.llm.complete({ ...prompt, model: "cheap-fast" });
    } catch (err) {
      this.log.warn("llm.fallback", { err });
      return this.llm.complete({ ...prompt, model: "strong-slow" });
    }
  }
}
```

## Anti-Patterns

**Bad:**
```typescript
const result = await openai.chat.completions.create({ model: "gpt-4", messages });
return JSON.parse(result.choices[0].message.content); // no schema, no retry, no logging
```

**Good:**
```typescript
const response = await llm.complete(request);
const parsed = OutputSchema.parse(JSON.parse(response.text));
metrics.record("llm.call", response.usage);
return parsed;
```

**Bad:** Hardcoding prompts inside controllers mixed with HTTP parsing.
**Good:** Prompt templates live in a `prompts/` module, versioned and unit-tested.

## Checklist
- [ ] Typed request/response contract for every LLM feature
- [ ] Provider-neutral client interface with at least two adapters
- [ ] Streaming path tested end-to-end with cancellation
- [ ] Structured output validated against a schema
- [ ] Retries with exponential backoff and max attempts
- [ ] Timeouts on every call (network and total deadline)
- [ ] Per-user rate limits and cost budgets
- [ ] Tracing span per call with model, tokens, latency
- [ ] Golden-set evaluation wired into CI
- [ ] Prompt and model version logged for every request
- [ ] PII scrubbing on inputs and outputs where required
- [ ] Fallback model path exercised by tests

## Common Pitfalls
- **Silent JSON parse failures** — always schema-validate and alert on invalid output.
- **Retrying on non-retriable errors** — 400s from the provider mean your prompt is broken; fix it, don't retry.
- **Measuring only average latency** — track p50/p95/p99 and time-to-first-token separately.
- **Forgetting to cancel streams** — users navigating away should not keep burning tokens.
- **Prompt drift** — prompts changed without re-running evals; pin prompt versions.
- **Unbounded context** — message history grows until requests fail; implement summarisation or sliding windows.

## Further Reading
- Anthropic and OpenAI prompt engineering and tool-use documentation — authoritative current best practices
- "Building LLM-powered Applications" papers and posts from Eugene Yan and Chip Huyen
- OpenTelemetry GenAI semantic conventions — standard attributes for LLM spans
- Hamel Husain's evaluation posts — practical offline and online LLM eval techniques
- LangSmith and Langfuse documentation — reference architectures for LLM observability
