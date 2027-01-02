---
name: change-data-capture
description: Stream row-level changes from OLTP databases to downstream systems using log-based CDC tools like Debezium
---

# Change Data Capture (CDC)

## When to Use
- You need to sync a transactional database to a warehouse, search index, cache, or another service in near real-time.
- Dual-writes from the application are causing drift, lost updates, or inconsistency under failure.
- You want an audit log of every insert, update, and delete without modifying application code.
- Downstream consumers need event-driven reactions to row changes (e.g., fan-out to notifications, analytics).
- You are moving from a monolith to microservices and need the strangler pattern with eventual consistency.

## When NOT to Use
- A single nightly batch ETL meets freshness requirements and operational overhead is not justified.
- You only need aggregate metrics, which are cheaper via scheduled warehouse queries.
- The source system is not a database (use outbox or direct event publishing instead).
- Downstream latency requirement is sub-millisecond; CDC typically adds seconds of lag.

## Core Principles
1. **Prefer log-based over trigger-based:** Log-based CDC (reading the DB WAL/binlog) is non-intrusive, lower latency, and captures deletes cleanly. Triggers couple CDC to schema and slow writes.
2. **Treat the log as the source of truth:** Downstream consumers must tolerate replays; idempotency on the sink is mandatory.
3. **Preserve ordering per key:** Changes to the same row must arrive in commit order. Partition Kafka topics by primary key.
4. **Schema evolution is a first-class concern:** Producers and consumers must agree on a schema registry with backward-compatible changes.
5. **Snapshot + stream:** A consistent initial snapshot must precede the log tail so consumers see complete state.
6. **Exactly-once is a myth without effort:** Design for at-least-once + idempotent consumers, not exactly-once magic.
7. **Monitor lag, not just throughput:** End-to-end lag (commit time to sink apply time) is the SLO that matters.

## Step-by-Step Execution
1. Inventory the source tables, row volumes, change rates, and downstream consumers you actually need.
2. Enable the required replication settings on the database (e.g., `wal_level=logical` for Postgres, row-based binlog for MySQL, CDC feature for SQL Server).
3. Create a dedicated replication user with minimum privileges; set retention on WAL/binlog so the connector cannot fall off the tail.
4. Deploy a connector (Debezium on Kafka Connect, AWS DMS, Fivetran, Airbyte) with explicit include/exclude table lists.
5. Configure a schema registry (Confluent, Apicurio) and choose Avro/Protobuf/JSON Schema with compatibility mode set to BACKWARD.
6. Run an initial consistent snapshot, then transition to streaming from the snapshot LSN.
7. Implement idempotent sinks: upsert by primary key, track the source LSN/position to detect replays.
8. Add alerts on replication slot lag, connector task failures, and schema registry incompatibilities.
9. Test failure recovery: kill the connector, restart, verify no gaps or duplicates beyond sink idempotency.
10. Document the contract each downstream consumer depends on and review before any source schema change.

## Key Patterns / Examples

```yaml
# Debezium Postgres source connector (abbreviated)
name: orders-cdc
config:
  connector.class: io.debezium.connector.postgresql.PostgresConnector
  database.hostname: db.internal
  database.dbname: shop
  plugin.name: pgoutput
  slot.name: debezium_orders
  publication.autocreate.mode: filtered
  table.include.list: public.orders,public.order_items
  tombstones.on.delete: true
  snapshot.mode: initial
  key.converter: io.confluent.connect.avro.AvroConverter
  value.converter: io.confluent.connect.avro.AvroConverter
  value.converter.schema.registry.url: http://registry:8081
  transforms: unwrap
  transforms.unwrap.type: io.debezium.transforms.ExtractNewRecordState
  transforms.unwrap.drop.tombstones: false
```

```sql
-- Idempotent upsert sink (Postgres target)
INSERT INTO orders_mirror (id, customer_id, status, total, source_lsn, updated_at)
VALUES ($1, $2, $3, $4, $5, $6)
ON CONFLICT (id) DO UPDATE
SET customer_id = EXCLUDED.customer_id,
    status      = EXCLUDED.status,
    total       = EXCLUDED.total,
    source_lsn  = EXCLUDED.source_lsn,
    updated_at  = EXCLUDED.updated_at
WHERE orders_mirror.source_lsn < EXCLUDED.source_lsn;
```

```text
Architecture:
  [Postgres WAL] -> [Debezium] -> [Kafka topic (partitioned by PK)] -> [Consumer]
                                                                     \-> [Warehouse via sink]
                                                                     \-> [Search index sink]
  Schema Registry governs value schemas for each topic.
  Monitoring: replication slot lag, connector task state, consumer lag per sink.
```

## Anti-Patterns
**Bad:**
```
Application dual-writes: db.save(order); kafka.send("orders", order);
```
**Good:**
```
Application writes only to the DB; Debezium publishes commit log to Kafka.
```

**Bad:**
```sql
-- Trigger writes to an "events" table on every UPDATE
CREATE TRIGGER t AFTER UPDATE ON orders FOR EACH ROW EXECUTE FUNCTION log_change();
```
**Good:**
```sql
-- Use logical replication (pgoutput) so writes stay fast and the log is authoritative
ALTER SYSTEM SET wal_level = 'logical';
```

**Bad:**
```
Consumer assumes exactly-once delivery and inserts without deduplication.
```
**Good:**
```
Consumer upserts by primary key, guarded by the source LSN to reject stale events.
```

## Checklist
- [ ] Database replication settings enabled and tested under load.
- [ ] Dedicated replication user with least privilege.
- [ ] Replication slot / binlog retention sized against worst-case connector downtime.
- [ ] Initial snapshot completed and verified against source counts.
- [ ] Kafka topics partitioned by primary key to preserve ordering.
- [ ] Schema registry configured with BACKWARD compatibility.
- [ ] Sinks implement idempotent upsert using source LSN/position.
- [ ] Tombstone handling explicit for deletes.
- [ ] Alerts on slot lag, task failures, DLQ depth, schema incompatibilities.
- [ ] Runbook for connector restart, snapshot re-run, and schema change.
- [ ] Consumer contracts documented and versioned.
- [ ] End-to-end lag SLO defined and measured.

## Common Pitfalls
- **Replication slot fills disk:** An orphaned slot pins WAL forever. Monitor slot lag and drop unused slots promptly.
- **Schema drift breaks consumers:** Enforce backward-compatible changes via the registry and reject incompatible producer updates.
- **Large transactions stall the connector:** Break up bulk updates or tune memory buffers; otherwise a single big commit can block the stream.
- **Snapshot races with ongoing writes:** Use consistent snapshot modes and avoid manual tuning that skips the snapshot step.
- **Sink consumes out of order:** Not partitioning by primary key causes last-writer-wins races. Always key by PK.
- **Silent task failures:** Kafka Connect retries forever by default. Alert on `FAILED` task state and DLQ depth, not just throughput.

## Further Reading
- Debezium documentation — canonical open-source log-based CDC connectors and reference architectures.
- Martin Kleppmann, "Designing Data-Intensive Applications" — chapters on replication and stream processing cover CDC theory.
- Confluent blog, "No More Silos" — introduction to log-based CDC patterns with Kafka Connect.
- Postgres docs, "Logical Decoding" — authoritative reference for `pgoutput` and replication slots.
- "Turning the Database Inside-Out" — the foundational talk on treating the log as the system of record.
