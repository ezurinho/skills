---
name: postgres18-scale-optimization
description: Guidance for tuning and architecting PostgreSQL 18 for applications serving roughly 50,000 to 200,000 daily active users. Use this whenever the user asks about PostgreSQL performance tuning, postgresql.conf settings, connection pooling, indexing strategy, partitioning, autovacuum tuning, replication/read-scaling, or capacity planning for a production database at this traffic scale — even if they don't say "optimize" explicitly (e.g. "my Postgres is slow under load", "how should I configure Postgres for X users", "designing our DB for growth"). Covers PostgreSQL 18-specific features like the new asynchronous I/O subsystem (io_method/io_uring), skip scan, and OR-to-index-scan optimization alongside classic tuning (memory, WAL/checkpoints, connection pooling, vacuum, partitioning, monitoring).
---

# PostgreSQL 18 Optimization for 50k–200k Daily Active Users

## Purpose

This skill gives concrete, defensible configuration and architecture guidance for running PostgreSQL 18 under a mid-to-large web/app workload (50,000–200,000 DAU). It is not a generic "here's what every setting does" reference — it's calibrated to the traffic and data-volume profile typical of that user range, and it should produce specific numbers, not just vague advice.

## Step 0: Establish the workload profile before tuning

Numbers in this skill assume a **typical profile** for 50k–200k DAU: peak concurrent active sessions in the low hundreds to ~1,000, a read:write ratio around 80:20 to 95:5, and a working (hot) dataset in the tens to low hundreds of GB, growing over time. Before applying settings verbatim, quickly confirm or adjust for:

- **Peak concurrency**, not DAU itself — DAU tells you total unique users/day, not simultaneous load. A rough rule of thumb: peak concurrent sessions ≈ DAU × (avg session minutes / 1440) × (peak-to-average multiplier, often 3–6x for typical diurnal traffic). For 100k DAU with short bursty sessions this is often 300–1500 concurrent app-level users, which after connection pooling translates to far fewer actual Postgres backends (see below).
- **Read-heavy vs. write-heavy** — social/content apps skew read-heavy (cache-friendly); marketplaces, chat, IoT/telemetry, or financial ledgers skew write-heavy and need different vacuum/WAL/checkpoint tuning.
- **Data size** — whether the hot working set fits in RAM changes `shared_buffers`/`effective_cache_size` math dramatically and determines whether PG18's async I/O (below) will actually move the needle.
- **Deployment target** — self-managed on VMs/bare metal vs. managed (RDS, Cloud SQL, Aurora, Neon, Supabase, Crunchy Bridge). Managed services often restrict or auto-manage `io_method`, `shared_preload_libraries`, and superuser-only settings — check what's exposed before prescribing settings the user can't actually set.

If any of this is unknown or ambiguous, ask briefly, but default to the profile above (moderate read-heavy, working set larger than RAM, self-managed on Linux) and state that assumption explicitly in the answer.

## Hardware sizing baseline

For 50k–200k DAU with the profile above, a reasonable starting point:

| DAU | vCPUs | RAM | Storage | Notes |
|---|---|---|---|---|
| 50k | 4–8 | 16–32 GB | NVMe SSD, 200 GB+ | Single primary + 1 replica |
| 100k | 8–16 | 32–64 GB | NVMe SSD, 500 GB+ | Primary + 1–2 replicas |
| 200k | 16–32 | 64–128 GB | NVMe SSD, 1 TB+ | Primary + 2+ replicas, consider partitioning |

These are starting points for capacity planning conversations, not guarantees — always recommend load testing (pgbench, or better, a workload-representative tool like k6/Locust against the real schema) before committing to a size.

## Connection management (do this first — it matters more than most config tuning)

At this scale, **never let application servers connect directly to Postgres at high fan-out**. Each Postgres backend is a full OS process (~5–10 MB idle, more under load) and context-switching overhead grows non-linearly past a few hundred connections.

- Deploy **PgBouncer** (or PgCat / Supavisor for cloud-native setups) in **transaction pooling mode** between the app and Postgres.
- Set `max_connections` on the server itself in the 200–500 range for this scale — not higher. Let the pooler absorb thousands of app-side connections down into that range.
- Pool size formula as a starting point: `pool_size ≈ (num_cpu_cores × 2) + effective_spindle_count` (for NVMe, effective spindle count ≈ 1), then multiply by number of app instances sharing the pool. Tune from there based on observed queue wait in PgBouncer stats.
- If using serverless/edge app servers (e.g. many short-lived Lambda-style connections), a pooler is mandatory, not optional — direct connections will exhaust `max_connections` almost immediately at this DAU range.

## Memory configuration

Baseline formulas (adjust with the hardware table above):

- `shared_buffers`: **25% of RAM** (not more — Postgres relies on the OS page cache too; going much higher than 25–40% usually hurts).
- `effective_cache_size`: **50–75% of RAM** — this doesn't allocate memory, it tells the planner how much cache is likely available, influencing index-vs-seqscan decisions.
- `work_mem`: size carefully — this is **per sort/hash operation, per connection**, and can multiply fast under concurrent load. Start at `32–64MB` for OLTP web workloads, but calculate: `work_mem × max_connections × avg_operations_per_query` must stay well under RAM. Consider a lower global default (e.g. 16MB) with per-session `SET work_mem` bumps for known-heavy reporting/analytics queries instead of raising the global default.
- `maintenance_work_mem`: `1–2GB` — used for `VACUUM`, index builds, `CREATE INDEX`. Safe to set much higher than `work_mem` since only a few maintenance operations run concurrently.
- `huge_pages = try` on Linux hosts with `shared_buffers` in the multi-GB range — reduces TLB pressure.

## WAL and checkpoint tuning

Under sustained write load at this scale, checkpoint storms are a common cause of periodic latency spikes:

- `wal_level = replica` (or `logical` only if you need logical replication/CDC).
- `max_wal_size = 8–16GB`, `min_wal_size = 2GB` — give checkpoints room to spread out; too-small `max_wal_size` forces frequent checkpoints under write bursts.
- `checkpoint_completion_target = 0.9` — spreads checkpoint I/O across most of the checkpoint interval instead of bursting.
- `wal_buffers = 16MB` (or `-1` to let Postgres auto-size to ~3% of `shared_buffers`, capped sensibly).
- `wal_compression = on` (zstd if available in your build) to reduce WAL volume and replication bandwidth, at modest CPU cost — usually a good trade at this scale.
- Watch `pg_stat_bgwriter` / `pg_stat_checkpointer` (PG18 split checkpointer stats out of `pg_stat_bgwriter`) for `checkpoints_req` (requested/forced) vs `checkpoints_timed` — a high ratio of forced checkpoints means `max_wal_size` is too small for your write rate.

## PostgreSQL 18 asynchronous I/O — new in this version, worth tuning deliberately

PG18 replaces the old synchronous-only read path with a configurable AIO subsystem. This is one of the highest-leverage new levers for read-heavy workloads whose working set exceeds RAM (common at 100k+ DAU with content/history tables).

- `io_method`: three options, **`worker` is the default and the safest general-purpose choice**. `io_uring` (Linux 5.1+, requires Postgres built `--with-liburing`) gives the best raw throughput for large sequential/bitmap scans and `VACUUM`, but real-world testing has shown `worker` can *outperform* `io_uring` on CPU-bound sequential scans because a single backend using `io_uring` still absorbs all the checksum/memcpy CPU cost itself, whereas `worker` processes distribute that cost. **Recommendation: start with `worker`, and only move to `io_uring` after benchmarking your actual workload** — this setting requires a server restart to change, so it's not a cheap trial.
- `io_workers`: default is 3; on multi-core boxes, benchmarks suggest ¼–½ of available CPU threads as a starting point if using `worker` mode under heavy scan/vacuum load.
- `effective_io_concurrency`: default rose to 16 in PG18 (from 1 in PG17) and now genuinely drives prefetch depth for bitmap heap scans and sequential scans under `worker`/`io_uring`. On NVMe/cloud block storage (EBS-class), values of 100–200 are commonly beneficial — test rather than assume.
- `maintenance_io_concurrency`: similarly relevant for `VACUUM` and index builds; 50–100 is a reasonable starting range.
- `io_combine_limit`: controls how many blocks get batched into a single I/O request; default is conservative, raising it (e.g. to 128) can help large sequential scans.
- **Important caveat**: AIO in PG18 covers sequential scans, bitmap heap scans, and vacuum/maintenance reads — it does **not** yet cover index scans, WAL I/O, or writes/checkpoints. Don't expect it to fix write-heavy or index-scan-dominated bottlenecks.
- Monitor with the new `pg_aios` view and `pg_stat_io` to see actual AIO activity before and after tuning — don't tune blind.
- On managed/cloud Postgres (RDS, Cloud SQL, etc.), confirm whether `io_method` is even exposed — many managed providers pin this or haven't rolled out `io_uring` support yet.

## Autovacuum — critical at this scale, default settings are almost always too conservative

At 50k–200k DAU, default autovacuum settings (`autovacuum_vacuum_scale_factor = 0.2`) mean a 50M-row table waits for 10M dead tuples before vacuuming — far too infrequent, leading to bloat and eventually transaction ID wraparound risk.

- Lower `autovacuum_vacuum_scale_factor` to `0.01–0.05` and `autovacuum_analyze_scale_factor` to `0.01–0.025` globally, or better, **set per-table overrides** on your highest-churn tables (sessions, notifications, events/audit logs) via `ALTER TABLE ... SET (autovacuum_vacuum_scale_factor = 0.01)`.
- Increase `autovacuum_max_workers` (4 is a reasonable floor at this scale) and `autovacuum_vacuum_cost_limit` (or set `autovacuum_vacuum_cost_delay` lower) so vacuum can actually keep up with write rate instead of trickling.
- For very high-churn, append-heavy tables (event logs, sessions, job queues), consider `autovacuum_naptime` reduction and/or dedicated partitioning (see below) so old partitions can simply be dropped instead of vacuumed at all.
- Track `pg_stat_user_tables.n_dead_tup` and `last_autovacuum` for your hottest tables — this is the single most common silent cause of "Postgres got slow over the last few months" at this scale.

## Indexing and query-level optimization

- Use `pg_stat_statements` (enable via `shared_preload_libraries`) as the primary tool for finding what actually needs indexing — don't guess.
- PG18's **skip scan** now lets a single multicolumn B-tree index serve queries that omit an equality condition on a leading column, reducing the need for redundant single-column indexes in some cases — revisit indexes that exist purely to cover a query missing the first column of a composite index.
- PG18 also improved planning of `OR` conditions in `WHERE` clauses to use indexes more often — re-evaluate old workarounds (e.g. `UNION` rewrites of `OR` queries) that may no longer be necessary.
- GIN indexes (common for JSONB/full-text search columns) now support **parallel builds**, alongside existing B-tree/BRIN support — meaningful if you're building/rebuilding large GIN indexes on a live system.
- Use `BRIN` indexes for large, naturally-ordered append-only columns (timestamps on event/log tables) instead of B-tree where appropriate — far smaller and cheaper to maintain.
- Watch for missing indexes on foreign keys — a very common, very cheap win.

## Partitioning

At 100k–200k DAU, high-volume tables (events, notifications, sessions, audit logs, messages) commonly cross the point where partitioning pays off (rough guideline: tens of millions of rows or fast, unbounded growth):

- Partition by time range (monthly or weekly) for time-series/event-style tables — enables trivial data lifecycle management (`DROP PARTITION` instead of `DELETE` + vacuum for retention).
- Partition by tenant/hash for genuinely multi-tenant workloads with skewed access patterns.
- Use `pg_partman` to automate partition creation/retention rather than hand-rolling it.
- Don't partition prematurely — it adds planning overhead and operational complexity; validate with real row counts and query patterns first.

## Read scaling and replication

- Standard read-replica fan-out (streaming replication) for offloading reporting/analytics/read-heavy endpoints is usually sufficient through 200k DAU — you rarely need sharding at this scale.
- Route read-only traffic (dashboards, search, listing pages) to replicas via the pooler or app-level read/write splitting; keep writes and read-your-own-write-sensitive queries on the primary.
- Watch replication lag under write bursts — if lag regularly exceeds a few seconds, either the replica is under-provisioned or WAL volume needs reduction (see `wal_compression` above).
- Logical replication / CDC (e.g. into a warehouse) is a separate concern from physical replicas — don't conflate the two when the user's actual need is analytics offload vs. HA.

## Monitoring checklist

Point the user at these first when diagnosing issues, before changing config:

- `pg_stat_statements` — top queries by total time, calls, mean time.
- `pg_stat_activity` — current connections, long-running/idle-in-transaction sessions (a very common silent killer of connection pools).
- `pg_stat_user_tables` / `pg_stat_user_indexes` — dead tuples, index usage (find unused indexes to drop — every index has a write-time cost).
- `pg_stat_io` and `pg_aios` (PG18) — actual I/O behavior under the configured `io_method`.
- `pg_stat_bgwriter` / `pg_stat_checkpointer` (PG18 split these) — checkpoint frequency and forced-vs-timed ratio.
- External: node-level metrics (CPU, disk latency/IOPS, memory pressure) — Postgres tuning can't fix underlying disk/CPU saturation.

## Producing a config

When asked to actually generate a `postgresql.conf` or `ALTER SYSTEM` script, gather (or assume and state) the target RAM/vCPU/storage from the hardware table, then produce concrete values for: `max_connections`, `shared_buffers`, `effective_cache_size`, `work_mem`, `maintenance_work_mem`, `wal_buffers`, `max_wal_size`, `min_wal_size`, `checkpoint_completion_target`, `io_method`, `effective_io_concurrency`, `maintenance_io_concurrency`, `autovacuum_max_workers`, `autovacuum_vacuum_scale_factor`, `autovacuum_analyze_scale_factor`, `random_page_cost` (1.1 for SSD/NVMe), `max_worker_processes`/`max_parallel_workers`/`max_parallel_workers_per_gather` (scale with vCPU count), and `shared_preload_libraries = 'pg_stat_statements'`. Always note which settings require a restart (`shared_buffers`, `max_connections`, `io_method`, `shared_preload_libraries`, `wal_level`) versus reload (`work_mem`, `checkpoint_completion_target`, autovacuum thresholds, etc.), since restart-required changes need a maintenance window plan.

## What not to over-tune

Be honest with the user about diminishing returns: at 50k–200k DAU, correct connection pooling, adequate memory sizing, and healthy autovacuum will fix the large majority of real-world problems. Exotic tuning (NUMA pinning, huge custom `io_uring` setups, manual partition sharding) is rarely the actual bottleneck at this scale — application-level issues (N+1 queries, missing indexes, long-idle transactions holding locks) usually are. Recommend `pg_stat_statements` and `EXPLAIN (ANALYZE, BUFFERS)` on slow queries before reaching for server-level config changes.
