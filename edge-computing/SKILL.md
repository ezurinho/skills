---
name: edge-computing
description: Use when designing edge workloads — edge functions, CDN logic, data locality, cache patterns
---

# Edge Computing

## When to Use
- Reducing end-to-end latency by running logic close to the user
- Offloading work from origin: auth, personalization, A/B splits, header rewrites, bot protection
- Streaming responses from an edge close to the user while doing heavier work at origin
- Enforcing geo-based routing, compliance, or data residency
- Caching personalized or semi-dynamic content that cannot be handled by naive CDN caching
- Handling spikes that would overwhelm a regional origin

## When NOT to Use
- Workloads with tight coupling to a central database far from the edge — latency moves, not disappears
- Long-running, CPU-heavy processing — edge runtimes have strict CPU/time limits
- Stateful features needing strong consistency across regions
- Complex orchestration that depends on unavailable SDKs in the edge runtime

## Core Principles
1. **Latency is the feature:** only put at the edge what users notice getting faster.
2. **Stateless-first:** edge code is replicated; state belongs in edge KV, D1/DO-like stores, or origin.
3. **Cache intentionally:** design cache keys, TTLs, and purges as carefully as database schemas.
4. **Coordinate, don't centralise:** use origin for strong consistency; edge for soft state.
5. **Small runtimes, strict limits:** respect CPU time, memory, and request-size budgets.
6. **Observability across regions:** traces must span edge and origin as one transaction.
7. **Progressive enhancement:** the feature should still work if the edge layer is bypassed.

## Step-by-Step Execution
1. Identify latency-sensitive paths: TTFB, auth, personalization, header/cookie rewrites.
2. Choose the edge platform (Cloudflare Workers, Vercel Edge, Fastly Compute, AWS Lambda@Edge, Netlify Edge).
3. Split concerns: what runs at edge (fast, stateless) vs origin (heavy, consistent).
4. Design cache keys including the variables that vary the response (auth status, locale, A/B bucket).
5. Use edge KV (Cloudflare KV, Durable Objects, Vercel KV) for reads; write at origin where possible.
6. Implement streaming responses so users see first bytes while the edge assembles the rest.
7. Add request signing and auth at edge to reject bad traffic before it hits origin.
8. Instrument with request-scoped IDs propagated to origin traces.
9. Test cold starts, CPU limits, and region failover explicitly.
10. Plan cache invalidation: tag-based purges, soft-purge plus revalidation, or short TTLs with stale-while-revalidate.

## Key Patterns / Examples

```typescript
// Cloudflare Worker: auth + cache + streaming origin
export default {
  async fetch(req: Request, env: Env, ctx: ExecutionContext): Promise<Response> {
    const user = await verifyJwt(req.headers.get("authorization"), env.JWT_PUBKEY);
    if (!user) return new Response("unauthorized", { status: 401 });

    const cacheKey = new Request(`${new URL(req.url).pathname}?bucket=${user.bucket}`, req);
    const cache = caches.default;
    const cached = await cache.match(cacheKey);
    if (cached) return cached;

    const origin = await fetch(env.ORIGIN_URL + new URL(req.url).pathname, {
      headers: { "x-user": user.id, "x-request-id": crypto.randomUUID() },
    });

    const response = new Response(origin.body, origin);
    response.headers.set("cache-control", "public, s-maxage=60, stale-while-revalidate=300");
    ctx.waitUntil(cache.put(cacheKey, response.clone()));
    return response;
  },
};
```

```text
# Cache key design
/products/123  -> key: path + locale + currency + auth_tier
Do not include: session id, raw tokens, PII, unless it actually varies the body
```

```text
# Edge + origin split
edge:  auth, rate-limit, personalize header, A/B assignment, cache lookup, streaming
origin: DB writes, heavy compute, strong consistency, long-running jobs
```

## Anti-Patterns

**Bad:**
```ts
// Session id in cache key → explodes cardinality
const key = `${url}|${sessionId}`;
```

**Good:**
```ts
const key = `${url}|${auth ? "auth" : "anon"}|${locale}`;
```

**Bad:** Fat edge handler that waits for a cross-continent DB query — latency worse than origin-only.
**Good:** Edge returns cached or personalized content; async revalidation to origin.

## Checklist
- [ ] Latency-sensitive paths identified and measured
- [ ] Edge platform chosen based on limits and ecosystem
- [ ] Cache keys designed with variables that truly vary the body
- [ ] TTL and stale-while-revalidate policies documented
- [ ] Invalidation strategy (tags, purge API) in place
- [ ] Edge code stateless; state in edge KV or origin
- [ ] Streaming responses enabled where supported
- [ ] Auth and signing enforced at edge
- [ ] Tracing spans edge and origin with shared request ID
- [ ] CPU and memory limits tested
- [ ] Fallback to origin if edge is degraded
- [ ] Data residency and compliance requirements verified

## Common Pitfalls
- **Cache key cardinality explosion** — every unique user gets a unique cached copy, filling storage.
- **Edge holds session tokens** — replicated globally; think about exposure and rotation.
- **Skewed clocks** — edges run on varied hardware; use monotonic or provider-supplied time.
- **Origin melt-down on invalidation** — purging a tag stampedes origin; use SWR or locks.
- **Debugging in the dark** — edge platforms have limited logging; ship structured logs out.
- **Platform lock-in** — runtime differences (standard fetch vs Node APIs) make migration painful.

## Further Reading
- Cloudflare Workers, Fastly Compute, Vercel Edge, AWS Lambda@Edge, Netlify Edge documentation
- "HTTP caching" on MDN — semantics of cache-control, ETag, Vary, stale-while-revalidate
- Fastly "Caching tutorial" — precise reasoning about TTL and purge design
- WinterCG proposals — common web-standard runtime for cross-edge portability
- Google Web.dev performance guides — latency and Core Web Vitals framing
