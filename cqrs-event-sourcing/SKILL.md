---
name: cqrs-event-sourcing
description: Separate writes from reads with commands and projections, persist state as an append-only event log, and replay for audit and recovery.
---

# CQRS and Event Sourcing

## When to Use
- Complex domains where audit trails and temporal queries ("what did we know at 3pm?") matter
- Read and write workloads have very different shapes (heavy reads, low writes, or vice versa)
- Multiple read models are needed from the same write data (search, analytics, reporting)
- Regulatory requirements demand a full history of every state change
- Collaborative or concurrent editing where conflicts must be reasoned about precisely
- You already have aggregates with clear command boundaries and want temporal decoupling

## When NOT to Use
- Simple CRUD apps where history is not needed and a single read model is enough
- Teams unfamiliar with eventual consistency — projections lag writes by design
- Low-volume admin tools where the operational cost outweighs the benefit

## Core Principles
1. **Commands Express Intent:** Commands are imperative (`CancelOrder`), validated against invariants, and either accepted or rejected. They are never stored.
2. **Events Are Facts:** Events are past-tense (`OrderCancelled`), immutable, and stored forever. They are the source of truth; everything else is derived.
3. **Write Model is Authoritative:** The aggregate rebuilt from events decides whether a command is valid. Projections are eventually consistent caches.
4. **Projections Are Disposable:** Any read model can be rebuilt from the event log. Breaking changes to a projection mean rebuild, not migration.
5. **Schema Evolution Matters Forever:** Events live forever. Use versioning, upcasting, or event copy/rewrite strategies from day one.
6. **Snapshots Are an Optimisation, Not Truth:** Snapshots speed up replay but must always be re-derivable from events.
7. **Idempotent Consumers:** Projection builders must tolerate replay and at-least-once delivery.

## Step-by-Step Execution
1. **Identify the aggregate** and the invariants it must enforce. Commands act on it; events record the results.
2. **Define commands and events.** Commands are verbs (`PlaceOrder`), events are past participles (`OrderPlaced`). Name them in business language.
3. **Implement the aggregate** as a function: `(state, command) -> events`. A separate function folds events into state: `(state, event) -> state`.
4. **Choose an event store.** Options: dedicated stores (EventStoreDB, Marten, Axon), relational tables with an append-only schema, or Kafka with compaction.
5. **Write the command handler** that loads events for an aggregate, applies the command, and appends new events atomically with an optimistic concurrency check.
6. **Build projections** as separate services or processes that subscribe to the event stream and populate read models (Postgres, Elastic, materialised views).
7. **Add snapshots** once replay time becomes unacceptable. Store them out-of-band and version them.
8. **Plan event versioning** before v1 ships: upcasters, weak schemas, or copy-transform rewrites.
9. **Instrument lag.** Monitor projection offset vs event store head; alert on sustained lag.
10. **Rebuild projections** from scratch in staging regularly to prove the pipeline still works.

## Key Patterns / Examples

```typescript
// Commands — intent
type PlaceOrder = { type: "PlaceOrder"; orderId: string; customerId: string; lines: Line[] };
type CancelOrder = { type: "CancelOrder"; orderId: string; reason: string };
type Command = PlaceOrder | CancelOrder;

// Events — facts
type OrderPlaced = { type: "OrderPlaced"; v: 1; orderId: string; customerId: string; lines: Line[]; at: string };
type OrderCancelled = { type: "OrderCancelled"; v: 1; orderId: string; reason: string; at: string };
type Event = OrderPlaced | OrderCancelled;

// State reconstruction from events (left fold)
type State = { exists: boolean; status: "pending" | "cancelled"; lines: Line[] };
const empty: State = { exists: false, status: "pending", lines: [] };

function apply(state: State, event: Event): State {
  switch (event.type) {
    case "OrderPlaced":    return { exists: true, status: "pending", lines: event.lines };
    case "OrderCancelled": return { ...state, status: "cancelled" };
  }
}

// Decide — pure, deterministic
function decide(state: State, cmd: Command): Event[] {
  switch (cmd.type) {
    case "PlaceOrder":
      if (state.exists) throw new OrderAlreadyExistsError(cmd.orderId);
      if (cmd.lines.length === 0) throw new EmptyOrderError();
      return [{ type: "OrderPlaced", v: 1, orderId: cmd.orderId, customerId: cmd.customerId, lines: cmd.lines, at: now() }];
    case "CancelOrder":
      if (!state.exists) throw new OrderNotFoundError(cmd.orderId);
      if (state.status === "cancelled") return []; // idempotent
      return [{ type: "OrderCancelled", v: 1, orderId: cmd.orderId, reason: cmd.reason, at: now() }];
  }
}

// Command handler with optimistic concurrency
async function handle(cmd: Command, store: EventStore): Promise<void> {
  const stream = `order-${cmd.orderId}`;
  const { events, version } = await store.load(stream);
  const state = events.reduce(apply, empty);
  const newEvents = decide(state, cmd);
  if (newEvents.length === 0) return;
  await store.append(stream, newEvents, { expectedVersion: version });
}

// Projection — subscribes, writes read model, tracks offset
async function projectToReadModel(event: Event, db: ReadDb) {
  if (event.type === "OrderPlaced")    await db.upsert("orders_view", { id: event.orderId, status: "pending" });
  if (event.type === "OrderCancelled") await db.update("orders_view", event.orderId, { status: "cancelled" });
}
```

## Anti-Patterns

**Bad:**
```
// Mutating events after the fact — catastrophic for audit and replay
await eventStore.update(eventId, { amount: 100 });
```
**Good:**
```
// Append a corrective event and let projections react
await eventStore.append(`order-${id}`, [{ type: "OrderAmountCorrected", correctTo: 100, at: now() }]);
```

**Bad:**
```
// Reading from the write store to satisfy queries — defeats CQRS
const orders = await eventStore.query("status = pending");
```
**Good:**
```
// Query the dedicated read model; accept eventual consistency
const orders = await readDb.query("SELECT * FROM orders_view WHERE status='pending'");
```

## Checklist
- [ ] Commands and events named in business language, separated in code
- [ ] Aggregate decision function is pure and deterministic
- [ ] Event store appends use optimistic concurrency
- [ ] Each projection tracks its own offset/checkpoint
- [ ] Projections can be rebuilt from scratch on demand
- [ ] Events are versioned and upcasting is documented
- [ ] Snapshots (if used) are regeneratable from events
- [ ] Lag between event store and projections is monitored and alerted
- [ ] Idempotency verified for at-least-once delivery
- [ ] PII in events is handled per retention/GDPR rules
- [ ] Replay tested end-to-end in staging regularly

## Common Pitfalls
- **Storing state, not events** — writing current state "plus an audit log" is not event sourcing; events must be the source of truth.
- **Breaking event schemas** — renaming fields or types without versioning poisons the log forever; always add, never rename in place.
- **Synchronous read-after-write** — expecting a projection to be current immediately after a command creates race bugs; return the write model's new state or a correlation token.
- **Huge aggregates** — loading 100k events for one decision kills latency; split the aggregate or snapshot.
- **PII embedded in events** — GDPR erasure is hard when the log is append-only; encrypt PII per subject with a key you can destroy ("crypto-shredding").
- **One projection per query** — proliferation of projections becomes a maintenance burden; consolidate where shapes are similar.

## Further Reading
- Greg Young's "CQRS Documents" and talks — the original articulation of CQRS and event sourcing.
- Vaughn Vernon, "Implementing Domain-Driven Design" — aggregates and events in practice.
- EventStoreDB and Marten documentation — modern event store semantics and projection APIs, kept up to date.
- Martin Kleppmann, "Designing Data-Intensive Applications" — chapters on logs, stream processing, and consistency.
- Oskar Dudycz's blog (event-driven.io) — contemporary patterns, pitfalls, and versioning strategies.
