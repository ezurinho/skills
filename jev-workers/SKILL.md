---
name: jev-workers
description: "Use when calling Jev from a Cloudflare Worker: copying the dependency-free fetch client, caching Jev answers in KV, packing many small items into one request, batching calls through a Queue consumer, or rate limiting Jev calls with a Durable Object token bucket. Load this before wiring Jev into a Worker, a Queue consumer, or any edge runtime with no Node built-ins."
metadata:
  group: runtime
  wave: 1
  requires: [jev-core]
---

# Calling Jev from a Cloudflare Worker

A Cloudflare Worker has no Node runtime under it by default: no `node:`
built-ins, no filesystem, and a cold start on every isolate. Calling Jev
from one needs a client built for that environment, plus a few
operational habits a client file alone cannot cover. This skill ships
both: `templates/jev-client.ts`, and the concerns in
[references/scaling.md](references/scaling.md) that only show up once a
Worker is actually taking traffic.

## Why the client has no dependency

The vendor's JavaScript SDK, `@typesafe-ai/sdk`, documents a Node 20 and
up requirement and says nothing about the Workers runtime. That gap is
why `templates/jev-client.ts` exists: a `fetch`-only client with no
import at all, so it drops into a Worker unchanged.

This repository inspected the published package rather than deploying
it: deploying to a Cloudflare account is not something a skills
repository can do for a reader. Version 0.6.0 declares an engines floor
of Node 20 and zero dependencies. Neither its ESM nor its CommonJS bundle
imports a `node:` built-in or any external module, and every network call
goes through the global `fetch`, with no `XMLHttpRequest`, no Node HTTP
client, and no `axios`, `undici`, or `node-fetch` anywhere in either
bundle. Nothing in the published code requires `nodejs_compat`. That is
an inspection result, not a deployment result: nobody here ran the SDK on
a live Worker, and reading a bundle cannot see a runtime behaviour
difference a real request might expose. The dependency-free template
stays the documented default regardless of how that question eventually
settles, for the reason that holds either way: it has no dependency at
all, so a reader can read the whole thing before trusting it.

## Copy the template

Copy `templates/jev-client.ts` into your Worker project unchanged. It
exports `JevClient`, `JevError`, the `choice`/`score`/`noul` question
builders, and the response types. Construct a client with a key read from
a Worker secret, call `systemOne(state, questions)`, and read `JevError`'s
`retryable` field to decide what to do with a failure; the file's own
header comment explains the full retry policy, the Retry-After ceiling,
and the optional abort signal.

Run its self-check with Node 24's native TypeScript support:

```bash
node --test skills/runtime/jev-workers/templates/*.test.ts
```

## The 5 scaling concerns

| Concern | Covers |
|---|---|
| [Secrets](references/scaling.md#secrets) | Where the API key lives, and where it never does |
| [KV cache](references/scaling.md#kv-cache) | A cache key identical to the fixture-contract cassette key |
| [Packing](references/scaling.md#packing) | How many items fit one request, and the arithmetic behind that number |
| [Queues and rate limiting](references/scaling.md#queues-and-rate-limiting) | Per-message acknowledgement and a Durable Object token bucket |
| [Observability](references/scaling.md#observability) | What is safe to log, and what never is |

## The example

`examples/queue-consumer/` is a Queue consumer that asks Jev, per queued
message, whether the message needs a person to read it. It packs
messages into a `state` array up to the same budget the reference
derives: roughly 102,400 usable characters, shared between the packed
state and 1 reserved question, which is generous for a short record and
not enough for a pasted thread. When the next message would overflow
that budget, or when 20 items are already packed, the Worker closes the
call there and starts another; a single message too large to fit even
alone is never truncated and sent anyway, it is recorded as skipped and
acknowledged, because a fragment invites a wrong answer, not a smaller
right one. Every processed message writes 1 row to D1, keyed on the
queue message id with an upsert, and is acknowledged on its own, so 1 bad
item never replays a batch that mostly succeeded and a redelivered
message updates its own row rather than duplicating it; `schema.sql` in
the same directory is the table that upsert expects, and it must be
applied before the first deploy. A retryable `JevError` requeues the
messages in the chunk that actually failed, after writing a row for each
one recording that a retry is happening: an exhausted message still
leaves evidence in D1 even if the dead letter queue below is ever
misconfigured. That write is guarded, so a database hiccup on 1 attempt
retries the message anyway rather than aborting the rest of the chunk;
it cannot promise a row for a message whose entire retry lifetime
coincides with the database itself being unreachable.

`wrangler.jsonc` in the same directory declares the Queue consumer, its
`dead_letter_queue`, the D1 binding, the KV namespace the caching pattern
uses, and `compatibility_date`. A queue consumer with retries and no dead
letter queue discards a message outright once its retries run out;
Cloudflare deletes it, with nothing left to show it ever existed. This
example's rate limiting stays reactive: it never calls
`references/scaling.md`'s Durable Object rate limiter, so it depends
entirely on backing off a real `429` rather than staying under Jev's
1200-per-minute ceiling in advance. Wire that limiter in before this
handles sustained load near that ceiling.

## Do not

- Log the full `state`. It carries user content; log question ids,
  confidence, and `usage.input_tokens` instead.
- Cache a state that still carries a volatile field, such as a request id
  or a timestamp. The cache key changes every call and never hits.
- Exceed the state budget by packing a fixed count of items regardless of
  size. Measure the serialised size of what you are about to send.
- Retry a 400. `jev-client.ts` already marks it `retryable: false`;
  do not build a second retry loop around it that ignores that.
- Configure a Queue consumer's retries with no `dead_letter_queue`.
  Cloudflare deletes an exhausted message outright when there is nowhere
  for it to land, with no trace left behind.

## Related skills

- `jev-core` for the primitives, the state rules, and the 32k/64k budget
  this skill's packing arithmetic is built on.
- `jev-eval` for the fixture contract this skill's cache key matches
  exactly, so a cache entry and a recorded fixture stay interchangeable.
