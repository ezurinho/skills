---
name: multi-user-api-design
description: Use when designing or changing backend endpoints or database queries that several users can hit at once. Covers race conditions, idempotency, pagination, N+1 queries, and shared state. Do not use for auth, CORS, or CAPTCHA work (use api-security-and-bot-protection).
---

# Multi-User API Design

Code that works for one developer often breaks when hundreds of users hit the same endpoint. Assume concurrent traffic, and add only the protection the endpoint needs.

## Rules

- Prevent races on shared state. Do not read a balance, quota, or stock level and write it back from application code. Use an atomic update, a unique constraint, or a transaction with the right lock.
- A transaction alone does not stop two requests from reading the same old value. Use a conditional `UPDATE` and check the affected row count, or lock the row.
- Make writes safe to repeat. Use idempotency keys or unique constraints for payments, orders, and similar requests.
- Limit every list query and request body. Prefer cursor pagination for large or changing tables. `limit`/`offset` is fine for small ones.
- Avoid N+1 queries. Use joins, eager loading, or batched `IN` lookups.
- Check that the columns you filter and sort by are indexed. Propose an index when a query scans a large table.
- Reuse the connection pool. Set timeouts on database and external calls, and do not hold a transaction open during an external call.
- Scope every query to the authenticated user or tenant.
- Do not keep per-user or changing state in process memory. With several workers, each one has its own copy.
- Move slow work to a background job if the project already has a queue. Ask before adding one.

## Verify

For code that changes shared state, run a test that sends the same request in parallel and checks that only the correct number succeed.

## Example

Bad:
`GET /orders` loads every row and queries the user table once per order. `POST /redeem` checks `coupon.used == False` and updates it in a separate query.

Good:
`GET /orders` filters by `user_id`, uses a cursor and a single joined query. `POST /redeem` runs `UPDATE coupons SET used = true WHERE id = :id AND used = false` and returns `409` when no row changed. A test sends 20 parallel redeem requests and expects one success.
