---
name: sql-optimize
description: Diagnoses and speeds up slow SQL queries using EXPLAIN plans, indexing strategy, and query rewrites for PostgreSQL and MySQL, and reviews schema migrations for safety. Use when the user has a slow query, high database load, an N+1 problem, or asks to review indexes or a migration.
---

# SQL Optimize

Measure, find the expensive step in the plan, fix that step, and measure again.

## 1. Gather facts

- The exact query with realistic parameter values, the database and version, and the table sizes (`SELECT count(*)` or table statistics).
- The current schema and indexes: `\d table` (PostgreSQL) or `SHOW CREATE TABLE` / `SHOW INDEX` (MySQL).
- How often it runs and how slow it is. Check `pg_stat_statements` or the slow query log if available: a 50 ms query run 10,000 times a minute matters more than a 5 s nightly report.

## 2. Read the plan

- PostgreSQL: `EXPLAIN (ANALYZE, BUFFERS) <query>`. MySQL 8: `EXPLAIN ANALYZE <query>`.
- `ANALYZE` executes the query; on production, run it only for reads, or wrap writes in `BEGIN; ... ROLLBACK;`, and ask the user first.
- Look for: sequential/full scans on large tables, estimated vs. actual row counts that are far apart (stale statistics → `ANALYZE table`), nested loops over many rows, sorts or hashes spilling to disk, and filters that discard most of the rows they read.

## 3. Fix, cheapest first

**Query rewrites**
- Select only the needed columns (enables index-only scans).
- Make predicates sargable: no functions or casts on indexed columns (`WHERE created_at >= '2026-01-01'`, not `WHERE date(created_at) = ...`); no leading-wildcard `LIKE '%x'`.
- Replace `OFFSET` pagination on large tables with keyset pagination (`WHERE (created_at, id) < (?, ?) ORDER BY created_at DESC, id DESC LIMIT 50`).
- `EXISTS` instead of `IN (subquery)` or `COUNT(*) > 0` for existence checks; `UNION ALL` instead of `UNION` when duplicates are impossible.
- Fix N+1 patterns in application code with a join or batched `WHERE id IN (...)` / `= ANY($1)`.

**Indexes**
- Composite index column order: equality columns first, then range/sort columns (`(tenant_id, status, created_at)`).
- Covering indexes (`INCLUDE (...)` in PostgreSQL) for hot read paths; partial indexes for skewed filters (`WHERE deleted_at IS NULL`).
- Every index slows writes and uses memory: check for unused and duplicate indexes before adding more, and index foreign keys that are used in joins or cascading deletes.

**Schema / data**: correct column types (no numeric IDs stored as text), denormalized or materialized aggregates for heavy dashboards, partitioning only for very large, time-series tables.

## 4. Migrations must be safe

- PostgreSQL: `CREATE INDEX CONCURRENTLY` (outside a transaction); add columns without volatile defaults; add constraints with `NOT VALID`, then `VALIDATE CONSTRAINT`; set a `lock_timeout`.
- MySQL: prefer `ALGORITHM=INPLACE, LOCK=NONE` where supported, or online schema tools (gh-ost, pt-online-schema-change) for big tables.
- Backfill in batches, never one giant `UPDATE`.

## Report

Show the before/after plan summary and timing, the exact DDL/query change, and the trade-offs (write cost, storage, lock risk).
