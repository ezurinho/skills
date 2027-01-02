---
name: data-warehousing
description: Design analytical warehouses with dimensional modelling, star schemas, and slowly changing dimensions
---

# Data Warehousing

## When to Use
- You need to run analytics on historical data across multiple source systems.
- OLTP queries are slowing production because they join across many tables for reporting.
- You need a single source of truth for metrics shared across teams.
- Point-in-time accuracy matters (what was the customer's plan on 2024-06-15?).
- You are standing up a BI layer, self-serve dashboards, or a semantic layer.

## When NOT to Use
- A handful of small OLTP tables and weekly queries do not justify a warehouse.
- You need sub-second live metrics on the write path (use an OLAP store like ClickHouse or real-time stream processing).
- Data volume fits comfortably in a read replica of the OLTP database.
- Unstructured blobs dominate (use a data lake with query-in-place instead).

## Core Principles
1. **Model for the question, not the source:** Star schemas serve business questions. Don't copy OLTP shapes and call it analytics.
2. **Facts and dimensions are different beasts:** Facts are measurable events (tall, narrow, additive). Dimensions are descriptive context (wide, slowly changing).
3. **Grain first, columns second:** Every fact table needs a declared grain sentence ("one row per order line per day") before any column is added.
4. **Conformed dimensions win:** Shared dimensions (Customer, Date, Product) make cross-process analysis possible. Enforce them.
5. **Track history explicitly:** Decide SCD type per dimension attribute. Overwriting is a choice with consequences.
6. **ELT over ETL in modern warehouses:** Load raw, then transform with SQL in the warehouse (dbt pattern). Columnar engines make this cheap.
7. **Separate staging, core, and marts:** Raw lands in staging; conformed facts/dims live in core; business-oriented marts are read by BI.

## Step-by-Step Execution
1. Interview stakeholders and write 5-10 representative business questions with required grain and history depth.
2. Identify source systems and candidate facts (measurable events) and dimensions (the nouns of the business).
3. Declare the grain of each fact table in one sentence and enforce it via a surrogate key or unique constraint.
4. Design conformed dimensions: Customer, Date, Product, Geography, Employee, etc. Give each a surrogate key.
5. Choose SCD type per dimension attribute (Type 1 overwrite, Type 2 new row with effective dates, Type 3 prior-value column).
6. Build a dim_date table with attributes for fiscal calendars, weekdays, holidays.
7. Load raw source into staging with minimal transformation, then build core facts/dims with clear tests.
8. Materialise business-facing marts per domain (finance, marketing, product) on top of core models.
9. Add data tests (not null, uniqueness, referential integrity, freshness) on all core models.
10. Document the grain, owner, and refresh cadence of every model in a data catalogue.

## Key Patterns / Examples

```sql
-- Star schema: one fact table, several conformed dimensions
CREATE TABLE fact_order_line (
  order_line_key    BIGINT PRIMARY KEY,   -- surrogate
  order_date_key    INT    NOT NULL REFERENCES dim_date(date_key),
  customer_key      BIGINT NOT NULL REFERENCES dim_customer(customer_key),
  product_key       BIGINT NOT NULL REFERENCES dim_product(product_key),
  store_key         BIGINT NOT NULL REFERENCES dim_store(store_key),
  quantity          INT    NOT NULL,
  unit_price_pence  INT    NOT NULL,
  discount_pence    INT    NOT NULL DEFAULT 0,
  gross_sales_pence INT    NOT NULL,       -- additive
  net_sales_pence   INT    NOT NULL        -- additive
);
-- Grain: one row per order line per product per customer.
```

```sql
-- Type 2 slowly changing dimension
CREATE TABLE dim_customer (
  customer_key       BIGINT PRIMARY KEY,   -- surrogate, stable
  customer_id        TEXT   NOT NULL,      -- natural key from OLTP
  email              TEXT   NOT NULL,
  plan               TEXT   NOT NULL,      -- tracked with Type 2
  country            TEXT   NOT NULL,      -- tracked with Type 2
  effective_from     DATE   NOT NULL,
  effective_to       DATE   NOT NULL,      -- 9999-12-31 for current row
  is_current         BOOLEAN NOT NULL
);
-- On change: close old row (effective_to = today), insert new row (effective_from = today).
```

```sql
-- dim_date is a one-time build, queried in nearly every star query
CREATE TABLE dim_date (
  date_key      INT PRIMARY KEY,       -- yyyymmdd
  full_date     DATE NOT NULL,
  day_of_week   SMALLINT NOT NULL,
  is_weekend    BOOLEAN NOT NULL,
  iso_week      SMALLINT NOT NULL,
  month_name    TEXT NOT NULL,
  quarter       SMALLINT NOT NULL,
  fiscal_year   SMALLINT NOT NULL,
  is_holiday    BOOLEAN NOT NULL
);
```

## Anti-Patterns
**Bad:**
```sql
-- OLTP shape dragged into the warehouse: snowflaked, normalised, painful to query
SELECT ... FROM orders o
  JOIN customers c ON ... JOIN addresses a ON ... JOIN plans p ON ...
```
**Good:**
```sql
SELECT d.fiscal_year, SUM(f.net_sales_pence)
FROM fact_order_line f
JOIN dim_date d ON d.date_key = f.order_date_key
JOIN dim_customer c ON c.customer_key = f.customer_key
WHERE c.country = 'GB'
GROUP BY d.fiscal_year;
```

**Bad:**
```
Dimension attribute "plan" is overwritten in place; historical reports drift.
```
**Good:**
```
Type 2 SCD with effective_from/effective_to; reports can ask "what plan on date X?".
```

**Bad:**
```
Different teams define "active customer" three different ways in three dashboards.
```
**Good:**
```
One conformed dim_customer with a single definition of is_active; all marts reuse it.
```

## Checklist
- [ ] Grain declared for every fact table in writing.
- [ ] Surrogate keys used for all dimensions (never natural keys).
- [ ] dim_date built with fiscal and holiday attributes.
- [ ] SCD type decided per dimension attribute.
- [ ] Conformed dimensions shared across facts.
- [ ] Staging / core / marts layering enforced.
- [ ] Data tests (unique, not null, relationships, freshness) on core models.
- [ ] Business metric definitions centralised (semantic layer or shared macros).
- [ ] Incremental models where full refresh is expensive.
- [ ] Ownership and refresh cadence documented per model.
- [ ] PII classification and access controls applied.
- [ ] Backfill procedure documented for each fact table.

## Common Pitfalls
- **Grain drift:** A fact table starts at one grain and accumulates columns from finer/coarser events. Mitigation: reject any PR that changes grain without a new table.
- **Natural keys as primary keys:** Dimension natural keys change, breaking foreign keys. Mitigation: always surrogate-key dimensions.
- **Forgetting late-arriving facts:** Source events arrive after the reporting window. Mitigation: design facts to accept updates by event_time, not ingestion time.
- **Unbounded Type 2 history:** Every tiny attribute change creates a row. Mitigation: only track attributes that matter for historical analysis.
- **Metric duplication:** Each dashboard defines `revenue` differently. Mitigation: centralise in a semantic layer or shared dbt metric definitions.
- **Warehouse as dumping ground:** No tests, no docs, no ownership. Mitigation: gate merges on test passes and require a model owner.

## Further Reading
- Ralph Kimball, "The Data Warehouse Toolkit" — the canonical reference for dimensional modelling.
- dbt documentation and "How we structure our dbt projects" — modern ELT conventions and layering.
- "Agile Data Warehouse Design" by Lawrence Corr — practical workshops for grain and dimension discovery.
- Snowflake / BigQuery / Redshift best practices guides — engine-specific clustering, partitioning, and cost tuning.
- The Analytics Engineering Roundup — ongoing industry discussion of modern warehouse practice.
