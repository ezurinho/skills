---
name: time-series-data
description: Store and query time-series data efficiently with partitioning, retention, downsampling, and continuous aggregates
---

# Time-Series Data

## When to Use
- You are ingesting metrics, sensor readings, financial ticks, logs, or events at high write volume.
- Most queries filter by a time range and aggregate (sum, avg, percentile) over time windows.
- Data is append-only or near append-only and older data is queried less frequently.
- You need retention policies that drop or compress old data automatically.
- You want to keep decades of history cheaply via downsampling.

## When NOT to Use
- Low-volume relational data with complex joins across non-time dimensions.
- Transactional workloads that update arbitrary rows frequently.
- Small datasets where a regular indexed table works fine.
- Workloads that need full-text search or graph traversal as the primary access pattern.

## Core Principles
1. **Time is the primary index:** Partition (chunk/shard) by time so queries prune entire ranges and writes hit the newest chunk.
2. **Append-first, update-rare:** Write paths should be optimised for inserts. Updates to historical rows should be the exception.
3. **Retention and downsampling are design decisions:** Decide day one what raw retention, rollup intervals, and archive tiers look like.
4. **Cardinality is the silent killer:** Every unique tag combination is a series. Bound labels aggressively or the index explodes.
5. **Pre-aggregate hot queries:** Continuous aggregates, materialised views, or rollup tables turn expensive scans into index hits.
6. **Compress cold data:** Columnar compression on old chunks reduces storage cost by 10-20x with negligible query impact.
7. **Monotonic clocks and ingestion time matter:** Decide whether the timestamp is event time or ingestion time, and handle late arrivals explicitly.

## Step-by-Step Execution
1. Profile the workload: write rate, read patterns, cardinality, retention requirement, freshness SLA.
2. Choose the engine: TimescaleDB, InfluxDB, ClickHouse, Prometheus, QuestDB, or Druid based on query shape and scale.
3. Define the schema with explicit types; put the timestamp as the partition key and high-cardinality IDs in indexed columns.
4. Set chunk/partition interval to target chunks that fit in memory (typical: 1 day to 1 week).
5. Define retention policy: drop chunks older than N days after downsampling them.
6. Define continuous aggregates / rollup tables for the top query shapes (per-minute, per-hour, per-day).
7. Enable compression on chunks older than the hot window (e.g., 7 days).
8. Add ingestion idempotency: a unique (timestamp, source, series) constraint or deduplication in the pipeline.
9. Monitor write latency, compression ratio, chunk count, and query p99 by chunk age.
10. Document retention and rollup tiers so analysts know which table to query for what age of data.

## Key Patterns / Examples

```sql
-- TimescaleDB hypertable with retention, compression, and continuous aggregate
CREATE TABLE metrics (
  ts         TIMESTAMPTZ NOT NULL,
  device_id  BIGINT      NOT NULL,
  metric     TEXT        NOT NULL,
  value      DOUBLE PRECISION NOT NULL
);
SELECT create_hypertable('metrics', 'ts', chunk_time_interval => INTERVAL '1 day');
CREATE INDEX ON metrics (device_id, ts DESC);

-- Keep raw data for 14 days
SELECT add_retention_policy('metrics', INTERVAL '14 days');

-- Compress chunks older than 1 day
ALTER TABLE metrics SET (
  timescaledb.compress,
  timescaledb.compress_segmentby = 'device_id,metric',
  timescaledb.compress_orderby   = 'ts DESC'
);
SELECT add_compression_policy('metrics', INTERVAL '1 day');

-- Hourly continuous aggregate, kept for 2 years
CREATE MATERIALIZED VIEW metrics_hourly
WITH (timescaledb.continuous) AS
SELECT time_bucket('1 hour', ts) AS bucket,
       device_id, metric,
       avg(value)  AS avg_value,
       max(value)  AS max_value,
       count(*)    AS sample_count
FROM metrics
GROUP BY bucket, device_id, metric;

SELECT add_continuous_aggregate_policy('metrics_hourly',
  start_offset => INTERVAL '2 days',
  end_offset   => INTERVAL '1 hour',
  schedule_interval => INTERVAL '15 minutes');
```

```text
Retention tiers:
  raw              14 days   uncompressed, write-optimised
  metrics_hourly    2 years  compressed
  metrics_daily    10 years  compressed, archive tier
Query routing: dashboard picks the coarsest table that covers the range.
```

```text
Cardinality budget example:
  labels: region (5) * service (40) * host (500) * endpoint (200) = 20M series
  This will break most TSDBs. Drop `host` from labels, aggregate at ingestion.
```

## Anti-Patterns
**Bad:**
```
One giant table, no partitioning, PRIMARY KEY (id). Deletes lock for hours.
```
**Good:**
```
Hypertable partitioned by day; DROP CHUNK is instant and blocks nothing.
```

**Bad:**
```
Labels include userId and requestId; cardinality explodes into billions of series.
```
**Good:**
```
High-cardinality IDs are stored as data columns, not label dimensions.
```

**Bad:**
```
Dashboard queries raw table for a 1-year range; query times out scanning 5B rows.
```
**Good:**
```
Dashboard queries continuous aggregate at hourly grain; scans 9K rows.
```

## Checklist
- [ ] Timestamp is the partition key with an explicit chunk interval.
- [ ] Indexes align with (entity, time DESC) access patterns.
- [ ] Retention policy set on raw data.
- [ ] Compression policy on chunks older than the hot window.
- [ ] Continuous aggregates or rollups for top dashboard queries.
- [ ] Cardinality budget defined and enforced.
- [ ] Late-arrival handling documented (reject, upsert, or separate table).
- [ ] Backfill procedure tested without blocking writes.
- [ ] Monitoring on write latency, chunk count, compression ratio.
- [ ] Query router selects coarsest table covering the range.
- [ ] Backup and disaster recovery tested including compressed chunks.
- [ ] Time zone handling explicit (UTC storage, local presentation).

## Common Pitfalls
- **High-cardinality labels:** Encoding IDs as tags blows up the index. Mitigation: store high-cardinality fields as columns, not labels.
- **Chunks too small:** Millions of tiny chunks increase planning time. Mitigation: target chunks of a few hundred MB; adjust interval.
- **No retention:** Tables grow unbounded until the disk fills. Mitigation: enforce retention from day one.
- **Late events silently dropped:** Continuous aggregates may skip late arrivals. Mitigation: configure refresh windows or use ingestion-time partitioning.
- **Querying raw when rolled up exists:** Dashboards pin to the raw table out of habit. Mitigation: document the rollup tier per query and teach the team.
- **Compression before the data cools:** Compressing the hot chunk hurts writes. Mitigation: only compress chunks older than the hot window.

## Further Reading
- TimescaleDB documentation — hypertables, continuous aggregates, compression, retention policies.
- Prometheus "Storage" and "Cardinality" docs — canonical reference on label cardinality discipline.
- ClickHouse MergeTree engine documentation — partitioning, TTL, and materialised views at scale.
- "Designing Data-Intensive Applications" chapters on storage engines and log-structured merge trees.
- InfluxData blog series on TSDB architecture — covers write path, compaction, and downsampling patterns.
