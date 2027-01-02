---
name: streaming-kafka
description: Design Kafka topics, partitions, and consumer groups with exactly-once semantics and schema governance.
---

# Streaming with Kafka

## When to Use
- High-throughput event ingestion and processing (millions of events/day+)
- Multiple independent consumers need the same stream with replay capability
- Long retention of the log for reprocessing, audit, or late-arriving consumers
- Stream processing pipelines (aggregations, joins, enrichment)
- Event sourcing, CDC fan-out, metrics pipelines
- Decoupling producers and consumers with durable, ordered delivery per key

## When NOT to Use
- Simple task queues where a dedicated queue (SQS, RabbitMQ) is simpler
- Very low volume where Kafka's operational overhead exceeds benefit
- Strict request/response patterns with single consumers
- Teams without platform engineering capacity to run or pay for managed Kafka

## Core Principles
1. **Topic Per Concept, Partition Per Throughput:** Topics model business concepts; partitions provide parallelism and per-key ordering.
2. **Partition Key Matters:** The key determines both ordering and load distribution. Choose it carefully; changing later reshuffles data.
3. **Consumer Groups Isolate Workloads:** Each group gets its own offset; each partition is consumed by one member at a time within a group.
4. **At-Least-Once by Default:** Exactly-once requires transactional producers and specific consumer patterns; most systems live with at-least-once + idempotency.
5. **Schemas Are Mandatory at Scale:** A schema registry with Avro, Protobuf, or JSON Schema enforces compatibility rules.
6. **Retention and Compaction Are Design Choices:** Time-based retention for event streams; log compaction for keyed state.
7. **Observability Is Non-Negotiable:** Consumer lag, under-replicated partitions, broker health, and ISR shrinkage must be monitored.

## Step-by-Step Execution
1. **Model topics by business event type.** One event type per topic is a common starting point; consolidate if strongly related.
2. **Choose partitions based on target throughput and parallelism.** A partition is the unit of consumer parallelism; err on the side of more (over-partitioning hurts less than under-partitioning later).
3. **Pick partition keys** that give even distribution and the ordering you need (e.g., `userId`, `orderId`, `tenantId`).
4. **Register schemas** and set compatibility rules (backward, forward, or full). Reject producers that don't conform.
5. **Configure retention.** Time-based (`retention.ms`) for events, `cleanup.policy=compact` for keyed state.
6. **Producers:** use idempotent producers (`enable.idempotence=true`) and transactions when writing to multiple partitions atomically.
7. **Consumers:** commit offsets after successful processing, not before. Use `enable.auto.commit=false` for control.
8. **Dead letter topics** catch poison messages after N retries; instrument their depth.
9. **Monitor lag per consumer group per partition.** Alert on sustained lag or abnormal rebalances.
10. **Plan capacity:** replication factor ≥ 3, `min.insync.replicas=2`, rack/AZ awareness, disk and network budgets.

## Key Patterns / Examples

```yaml
# Topic provisioning (terraform-esque sketch)
topic: orders.events
partitions: 24             # room to scale consumers
replication_factor: 3
config:
  retention.ms: 2592000000 # 30 days
  min.insync.replicas: 2
  compression.type: lz4
  max.message.bytes: 1048576

topic: orders.state
partitions: 24
replication_factor: 3
config:
  cleanup.policy: compact   # keyed state, latest value per key
  min.cleanable.dirty.ratio: 0.1
```

```java
// Idempotent, transactional producer
Properties props = new Properties();
props.put("bootstrap.servers", "kafka:9092");
props.put("acks", "all");
props.put("enable.idempotence", "true");
props.put("transactional.id", "orders-producer-1");
props.put("key.serializer", "org.apache.kafka.common.serialization.StringSerializer");
props.put("value.serializer", "io.confluent.kafka.serializers.KafkaAvroSerializer");
props.put("schema.registry.url", "http://schema-registry:8081");

KafkaProducer<String, Order> producer = new KafkaProducer<>(props);
producer.initTransactions();
try {
  producer.beginTransaction();
  producer.send(new ProducerRecord<>("orders.events", order.getId(), order));
  producer.send(new ProducerRecord<>("orders.state",  order.getId(), order));
  producer.commitTransaction();
} catch (KafkaException e) {
  producer.abortTransaction();
  throw e;
}
```

```python
# Manual-commit consumer with dedupe and DLQ
consumer = KafkaConsumer(
    "orders.events",
    group_id="inventory-reservation",
    enable_auto_commit=False,
    isolation_level="read_committed",  # skip aborted transactional writes
    value_deserializer=avro_deserializer,
)
for msg in consumer:
    try:
        if seen(msg.headers["id"]):          # idempotent consumer
            consumer.commit()
            continue
        handle(msg.value)
        mark_seen(msg.headers["id"])
        consumer.commit()
    except PoisonMessage:
        dlq.send("orders.events.dlq", msg)
        consumer.commit()
    except Exception as e:
        logger.error("processing failed", extra={"offset": msg.offset, "err": str(e)})
        # do not commit; will retry on next poll
```

## Anti-Patterns

**Bad:**
```
// Committing offset before processing succeeds — lost messages on crash
for msg in consumer: consumer.commit(); handle(msg)
```
**Good:**
```
// Process first, commit after success
for msg in consumer: handle(msg); consumer.commit()
```

**Bad:**
```
# One partition for everything — no parallelism, no ordering by key
topic: orders  partitions: 1
```
**Good:**
```
# Enough partitions for target consumer parallelism, keyed by aggregate
topic: orders  partitions: 24  key: order_id
```

## Checklist
- [ ] Topic per business concept, naming convention documented
- [ ] Partition count sized for current and anticipated consumer parallelism
- [ ] Partition key provides even distribution and needed ordering
- [ ] Schema registry in place with compatibility rules enforced
- [ ] Retention and compaction configured deliberately per topic
- [ ] Idempotent and transactional producers where writes span partitions
- [ ] Consumers commit offsets only after successful processing
- [ ] Dead-letter topic per consumer group with depth alerting
- [ ] Consumer lag alert per group per partition
- [ ] Replication factor ≥ 3, `min.insync.replicas ≥ 2`
- [ ] Rack/AZ awareness enabled for broker placement
- [ ] Runbook for rebalances, ISR shrink, disk fill

## Common Pitfalls
- **Wrong partition key** — hot partitions starve others; changing the key later reshuffles historical data.
- **Auto-commit** — default Kafka auto-commit can lose messages or double-process; always manage commits explicitly for at-least-once semantics.
- **Too few partitions** — can't scale consumers beyond partition count; add partitions early with headroom.
- **Ignoring schema registry** — schema drift silently breaks consumers; enforce compatibility rules in CI.
- **Writing across topics non-transactionally** — inconsistent state across related topics; use transactions.
- **No DLQ** — poison messages block progress; route after N attempts.

## Further Reading
- Apache Kafka documentation (kafka.apache.org) — normative reference updated with each release.
- Confluent blog and "Designing Event-Driven Systems" (Ben Stopford, free) — modern patterns for Kafka-based architectures.
- "Kafka: The Definitive Guide" 2nd ed. by Shapira, Palino, et al. — comprehensive and reasonably current.
- Confluent Schema Registry docs — compatibility rules and evolution strategies for Avro/Protobuf/JSON Schema.
- Martin Kleppmann's talks and blog — stream processing semantics, exactly-once, and CDC.
