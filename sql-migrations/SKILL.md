---
name: sql-migrations
description: Rules for writing and reviewing PostgreSQL migrations safely on live data. Use when creating or editing files in the migrations folder.
paths:
  - "db/migrations/**/*.sql"
  - "migrations/**/*.sql"
---

# Safe PostgreSQL migrations

- Start DDL migrations with `SET lock_timeout = '5s';`.
- `CREATE INDEX CONCURRENTLY` (and never inside a transaction block).
- Foreign keys and CHECK constraints: add `NOT VALID`, then `VALIDATE CONSTRAINT` in a separate statement.
- Never rename or change the type of a column in one step; add a new column, backfill in batches, switch reads, then drop later.
- `NOT NULL` on an existing column: add `CHECK (col IS NOT NULL) NOT VALID`, validate, then `SET NOT NULL`.
- Each migration file states at the top whether it is reversible and how.
