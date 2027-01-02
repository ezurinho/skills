---
name: ai-cost-optimization
description: Use to reduce LLM spend — prompt caching, routing, compression, batching, semantic cache
---

# AI Cost Optimization

## When to Use
- LLM bill is growing faster than revenue and needs structural reduction
- Planning capacity for a feature at launch and budgeting per-user cost
- Choosing between a cheap small model and an expensive large one for a workload
- Introducing caching, batching, or routing without hurting quality
- Migrating workloads to exploit prompt caching or batch APIs
- Negotiating self-hosting vs API economics

## When NOT to Use
- The bill is trivial relative to revenue — optimise for latency and quality first
- Quality is already on the edge — cost cuts that regress accuracy are usually a net loss
- The workload is one-off — save engineering effort for recurring spend

## Core Principles
1. **Measure before optimising:** attribute cost to feature, route, user, and prompt version.
2. **Most savings come from not calling the model:** cache, batch, or short-circuit.
3. **Right-size the model per task:** cheap models for easy cases, expensive models for the hard ones.
4. **Input tokens usually dominate:** trimming context beats shortening outputs.
5. **Prompt caching is free money:** put the stable part of the prompt first and reuse it.
6. **Latency and cost often trade off with quality:** optimise the Pareto frontier, not one axis.
7. **Budget and alarm:** no feature ships without a per-request cost ceiling and anomaly alerts.

## Step-by-Step Execution
1. Instrument token usage and cost per request; tag by feature, user, model, and prompt version.
2. Identify the top 3 cost drivers; most spend concentrates in a few hot paths.
3. Enable provider prompt caching by moving stable instructions and few-shot examples to the front.
4. Introduce a semantic cache keyed on normalized input embeddings for frequently repeated queries.
5. Build a routing layer: cheap/fast model tries first, escalate to stronger model on low confidence or parse failure.
6. Compress context: remove redundant whitespace, summarize chat history, drop unused metadata.
7. Move non-interactive workloads to batch APIs where available (often 50% cheaper, higher latency).
8. Trim output tokens: set `max_tokens` honestly, ask for concise formats, avoid chain-of-thought in production when not needed.
9. Set per-user and per-feature rate limits and spend caps to contain runaway loops.
10. Re-run the golden set after each optimization to confirm quality hasn't regressed.

## Key Patterns / Examples

```typescript
// Prompt caching — stable prefix first, dynamic input last
const system = STABLE_INSTRUCTIONS + "\n" + FEW_SHOT_EXAMPLES;   // cached
const user = `<input>${freshInput}</input>`;                     // fresh each call

// Model routing
async function route(req: Request): Promise<Response> {
  const cheap = await llm.complete({ ...req, model: "small" });
  if (isConfident(cheap)) return cheap;
  return llm.complete({ ...req, model: "large" });
}

// Semantic cache
async function answer(question: string): Promise<string> {
  const key = await embed(normalize(question));
  const hit = await cache.findNearest(key, threshold: 0.96);
  if (hit) { metrics.incr("cache.hit"); return hit.answer; }
  const answer = await llm.complete(buildPrompt(question));
  await cache.put(key, answer, ttlSeconds: 86_400);
  return answer;
}

// Cost guard
function assertBudget(estimatedInputTokens: number, estimatedOutputTokens: number) {
  const cost = estimatedInputTokens * IN_PRICE + estimatedOutputTokens * OUT_PRICE;
  if (cost > PER_REQUEST_CEILING) throw new BudgetExceededError(cost);
}
```

## Anti-Patterns

**Bad:**
```typescript
// Stuffing the entire conversation history on every turn
const messages = [...allPreviousMessages, newMessage]; // O(n) tokens per call
```

**Good:**
```typescript
// Summarise old turns; keep a short rolling window verbatim
const messages = [summaryOfOldHistory, ...lastNTurns, newMessage];
```

**Bad:** Using the flagship model for a classification task a small model handles at 99% accuracy.
**Good:** Route classification to a small model; escalate only on low confidence.

**Bad:** No observability on spend; monthly surprise.
**Good:** Daily cost dashboard by feature; alert on 2x of rolling median.

## Checklist
- [ ] Token usage and cost logged per request with tags
- [ ] Top 3 cost drivers identified and documented
- [ ] Prompt caching enabled with stable prefix ordering
- [ ] Semantic cache for repeatable queries
- [ ] Model routing with confidence-based escalation
- [ ] Context compression (history summarization, whitespace)
- [ ] Batch API used for non-interactive workloads
- [ ] Per-user and per-feature budgets and alarms
- [ ] Cost dashboard reviewed weekly
- [ ] Quality regression tests run after each optimization
- [ ] `max_tokens` set realistically per call
- [ ] Self-host vs API economics evaluated annually

## Common Pitfalls
- **Caching wrong things** — caching outputs that depend on fresh state produces stale answers.
- **Hidden retries** — exponential backoff on transient errors can double spend silently.
- **Over-summarising** — compressing chat history too aggressively loses important context.
- **Ignoring rerank and embedding cost** — retrieval can cost more than generation on large corpora.
- **One-model monoculture** — locking into a single model blocks cheaper options.
- **Cost-first regressions** — shipping a cost win that breaks quality and back-out is painful.

## Further Reading
- Anthropic and OpenAI prompt caching and batch API documentation — current pricing and mechanics
- "LLM Economics" essays from Chip Huyen and others — structural framing of cost vs quality
- Papers on model distillation and routing — academic grounding for routing strategies
- Provider pricing pages — always check current per-token rates before making claims
- Vendor-neutral tools like LiteLLM — reference implementations of multi-provider routing
