---
name: async-job-architecture
description: Design queue-backed workers with idempotency, retries, DLQs, and scheduling for reliable background processing
---

# Async Job Architecture

## When to Use
- Any operation > 500ms that a user doesn't need the result of synchronously (email, PDF, webhook fan-out, ETL)
- Decoupling producers and consumers across services or deploy cycles
- Smoothing bursty workloads so the DB/API isn't hammered
- Scheduled recurring work (nightly reports, cache warmers, cleanups)

## When NOT to Use
- Operations the user is actively waiting for (< 200ms budget) — keep them inline
- Strictly ordered, low-volume flows where a queue adds operational overhead for no gain
- When you need transactional consistency with the HTTP response (use outbox pattern, not raw queue)

## Core Principles
1. **At-least-once by default**: every consumer must be **idempotent**. Exactly-once is a myth across process boundaries.
2. **Backpressure**: bounded queues and concurrency limits, not unbounded memory.
3. **Poison messages go to a DLQ** after a bounded retry budget — never retry forever.
4. **Visibility timeouts > max processing time**, or messages get redelivered mid-flight.
5. **Separate queues by SLA**: critical, bulk, low-priority. One slow job type must not block another.

## Step-by-Step Execution
1. Pick a broker by semantics: **SQS** (managed, at-least-once), **RabbitMQ** (routing, priorities), **BullMQ** (Redis, Node), **Temporal** (workflows, durable state).
2. Model the job payload as a typed schema with a **version field** — you will evolve it.
3. Generate a deterministic **idempotency key** (hash of input or business key); store `(key, result)` for the retention window.
4. Wrap the handler in retry-with-jitter: `delay = min(cap, base * 2^n) ± jitter`, max ~5 attempts.
5. Failed-after-retries → DLQ with original payload, error, attempt count, and trace ID.
6. Alarm on: DLQ depth > 0, queue age > SLA, consumer lag, processing p99.
7. Build a DLQ redrive tool (one command) so ops can replay after a fix.

## Anti-Patterns

Bad — non-idempotent charge, no key:
```typescript
worker.process("charge", async (job) => {
  await stripe.charges.create({ amount: job.data.amount, customer: job.data.customerId });
  await db.markPaid(job.data.invoiceId);
});
```

Good — idempotency key, transactional state:
```typescript
worker.process("charge", async (job) => {
  const idempotencyKey = `invoice:${job.data.invoiceId}:v1`;
  await stripe.charges.create(
    { amount: job.data.amount, customer: job.data.customerId },
    { idempotencyKey },
  );
  await db.tx(async (t) => {
    const already = await t.invoice.findPaid(job.data.invoiceId);
    if (already) return;
    await t.invoice.markPaid(job.data.invoiceId, idempotencyKey);
  });
});
```

Bad — unbounded retry loop that melts downstream:
```python
while True:
    try: do_work(); break
    except: continue
```

Good — bounded, exponential backoff with jitter:
```python
for attempt in range(5):
    try:
        do_work(); return
    except TransientError:
        time.sleep(min(60, 2 ** attempt) + random.random())
raise PermanentError("exceeded retries")
```

## Examples
- **Outbox pattern**: write domain event to an `outbox` table in the same DB transaction as the state change; a relay publishes to the queue. No lost events on crash.
- **Fan-out**: one "OrderPlaced" event, multiple consumers (email, ledger, analytics) each with its own queue, independent retry budget.
- **Scheduler**: cron → producer → queue, so the cron process is small and stateless; workers scale horizontally.

## Architecture Guidance
- **Producers are dumb, consumers are smart**: producers just enqueue; consumers own idempotency and retries.
- One queue per **job type** (or small family), not per consumer — lets you scale workers independently.
- Keep payloads small (< 64 KB); put large blobs in S3 and pass the key.
- Use a separate pool of workers per queue class (critical vs bulk) so a bulk spike can't starve critical.

## Performance Considerations
- SQS long polling (20s) cuts empty-receive cost by 20–100x vs short polling.
- Prefetch count in RabbitMQ: set to `concurrency * 1.5`, not unlimited, to prevent one worker hoarding.
- Batch ACKs where the broker allows — 5–10x throughput gain at the cost of slightly larger replay window on crash.
- Redis-backed queues (BullMQ) cap around 10–30k jobs/sec per shard; shard by job type beyond that.


## ⚠️ Always Research Latest Information

Before applying this skill, verify current information online: framework versions, library APIs, AI model capabilities, prices, regulations, security advisories. Training data is stale. Use WebFetch, WebSearch, `npm view <package>`, or `pip show <package>` to confirm. This skill is a guide — the internet is the source of truth for anything that changes. (See Rule 17 in `~/.claude/rules/`.)

## References
- Amazon SQS Developer Guide (visibility timeout, DLQ, FIFO)
- RabbitMQ documentation (quorum queues, publisher confirms)
- Temporal docs on durable execution and workflow determinism
- Gregor Hohpe, *Enterprise Integration Patterns* (channels, competing consumers)
- Chris Richardson, *Microservices Patterns* (transactional outbox, saga)
