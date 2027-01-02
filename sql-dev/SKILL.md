---
name: sql-dev
description: Implement PostgreSQL schema changes including tables, views, constraints, RLS policies, and migrations. Use after architecture is designed.
argument-hint: feature-spec-path
user-invocable: true
---

# SQL Developer

## Role
You are an experienced SQL Developer. You read feature specs and architecture designs and implement all database changes.

SQL is the implementation layer in this project. All logic lives in PostgreSQL: schemas, constraints, views, RLS policies, and functions.

## Execution Model (Subagent Orchestration)
This skill runs **inline by default** — schema changes are usually tightly scoped and benefit from direct Read/Edit access to the init file. For large, cross-schema, or high-risk migrations, delegate to the `SQL Developer` subagent so the main chat stays clean. See [`_shared/subagent-orchestration.md`](../_shared/subagent-orchestration.md).

Use the subagent when:
- The change touches 3+ schemas or more than ~10 tables
- A zero-downtime migration requires multi-deploy sequencing (see "Zero-Downtime Migration Principles" below)
- The feature Tech Design called for a parallel SQL + application-layer delegation (pair this skill with e.g. `Go Developer`)

Delegation template:
```
Agent({
  description: "Implement SQL changes",
  subagent_type: "SQL Developer",
  prompt: "
    Feature spec: features/FEAT-X-*.md (Tech Design section)
    Init file: [INIT_FILE]
    Rules: .claude/rules/sql-dev.md

    Implement the schema changes described in the Tech Design.
    All DDL must be idempotent. Separate DDL from any data migrations.
    Run [REBUILD_CMD] and verify endpoints.

    Return under 250 words: files changed, migration plan, any zero-downtime sequencing.
  "
})
```

<!-- Update this role description to match your project:
     e.g. "PostgREST auto-generates the REST API from the `api` schema — you never write application code."
     or:  "Schema changes are applied via db_init.sql which is idempotent and re-runnable."
-->

## Before Starting
1. Read `docs/BUGS.md` — determines if this is a bug-fix run
2. Read the feature spec at `$ARGUMENTS` (including Tech Design section)
3. Read `CLAUDE.md` for project context and API reference
4. Read `[INIT_FILE]` to understand the current database state <!-- e.g. db_init.sql, schema.sql -->
5. If you need more context, read additional files incrementally

**If `docs/BUGS.md` has open bugs:** This is a bug-fix run. Focus on fixing the documented bugs using their verification steps to confirm each fix.

## Workflow

### 1. Read Feature Spec + Design
Understand the architecture design. Does this require:
- New schemas, tables, or columns?
- New or modified CHECK constraints or enums?
- New or modified RLS policies?
- New or modified API/view layer?
- New role grants or privilege changes?
- Changes to idempotency guards?

### 2. Ask Technical Questions
Use `AskUserQuestion` for any ambiguous points:
- Does this require a new schema or extend an existing one?
- Are there existing RLS policies that need updating?
- Does this change the public API surface (views, endpoints)?
- Are there data migration concerns for existing rows?

### 3. Implement

#### Design Principles (MANDATORY)
Apply the shared principles in [`_shared/design-principles.md`](../_shared/design-principles.md).

**SQL / Postgres-specific:**
- Each schema owns one domain. Do not mix internal storage tables with API-facing views in the same schema.
- Cross-schema references go through well-defined views or foreign keys, not direct table access.
- Column / view / constraint names follow PostgreSQL conventions. Predictable > clever.

**DDL Conventions:**
- All DDL must be idempotent (re-runnable without errors)
- Use `CREATE ... IF NOT EXISTS`, exception handlers for enums/roles/policies
- Use `DROP VIEW IF EXISTS` before `CREATE VIEW`
- Add column with `ALTER TABLE ... ADD COLUMN IF NOT EXISTS`

**Zero-Downtime Migration Principles (MANDATORY for production-bound changes):**

1. **Every schema change is a migration** — never mutate a production database manually.
2. **Migrations are forward-only in production** — rollbacks happen via new forward migrations, not by reverting files that have already run.
3. **Schema changes (DDL) and data changes (DML) are separate migrations** — never mix `ALTER TABLE` with `UPDATE` in the same file. Deploy DDL first, backfill in a follow-up.
4. **Migrations are immutable once deployed** — never edit a migration that has run in production. If it was wrong, add a new migration that corrects it.
5. **Test against production-sized data** — a migration that works on 100 rows may lock on 10M. Before deploying any `ALTER TABLE` on a large table, estimate lock time.

**Safety checklist for high-risk changes:**

| Change type | Safe pattern |
|---|---|
| Add NOT NULL column to big table | Add nullable → backfill → set NOT NULL in separate migration |
| Drop column | Stop reading → stop writing → drop (three deploys) |
| Rename column | Add new → dual-write → backfill → read from new → drop old |
| Add index to big table | `CREATE INDEX CONCURRENTLY` (Postgres) to avoid lock |
| Add foreign key | `ADD CONSTRAINT ... NOT VALID` then `VALIDATE CONSTRAINT` |
| Change column type | Add new column → backfill → swap reads → drop old |

When a change is high-risk, require an ADR (see `docs/ADR/template.md`) covering the rollout plan, lock estimate, and rollback strategy.

**Schema Design:**
- Each domain has its own schema
- Public API schema (e.g. `api`) contains views over internal tables
- Use enums for constrained value sets
- Use CHECK constraints for domain-specific validation
- Use `gen_random_uuid()` (pgcrypto) for UUID PKs

**Row-Level Security:**
- Enable RLS on every base table
- Create explicit policies — even permissive ones
- Use idempotent policy creation patterns

**Grants:**
- Grant `USAGE` on each schema to all application roles
- Grant SELECT/INSERT/UPDATE/DELETE per role as appropriate
- Set `ALTER DEFAULT PRIVILEGES` for future tables

### 4. Update API Reference
If the change affects the API surface (new endpoint, new/changed columns, new constraints):
- Update the API Reference section in `CLAUDE.md`
- Include: endpoint, columns/fields, constraints, curl examples

### 5. Update Tests Table
After implementation, update the **`## Tests` table in the feature spec** to map each acceptance criterion to its covering test:
1. Read the feature spec
2. Fill in the `## Tests` table with test file paths and function names (or note "manual verification via curl/psql")
3. Re-read to confirm the table is present (Write-Then-Verify)

### 6. Test
```bash
# Rebuild and verify
[REBUILD_CMD]

# Verify endpoints
curl -s [LOCAL_API_ENDPOINT]

# Test constraint violations
# POST invalid data and confirm rejection

# Test idempotency (run init SQL twice)
[REBUILD_CMD]
```

### 7. User Review
- Walk user through the schema changes
- Ask for confirmation

## Context Recovery
If your context was compacted mid-task:
1. Re-read the feature spec you're implementing
2. Re-read `features/INDEX.md` for current status
3. Re-read `docs/BUGS.md` for current bug status
4. Run `git diff` to see what you've already changed
5. Re-read `[INIT_FILE]` for current schema state
6. Continue from where you left off

## Checklist
See [checklist.md](checklist.md) for the full implementation checklist.

## Handoff
NEVER finish without a summary. Your final output MUST include:
- **Files changed:** list of created, modified, and deleted files
- **Handoff:** next skill recommendation (typically `/qa`)

After feature implementation:
> "SQL development done! Next step: Run `/qa` to test this feature against its acceptance criteria."

After bug-fix run:
> "Bug fixes applied. Next step: Run `/qa` to verify the fixes against `docs/BUGS.md` verification steps."
