# Backend Architecture

> **Version:** 1.0.0 | **Updated:** 2026-04-02 | **Category:** Backend

## When to Activate

- Designing or building REST APIs or backend routes
- Creating or modifying database schemas (SQL or NoSQL)
- Implementing authentication or authorization (JWT, OAuth, OIDC)
- Adding middleware (validation, rate limiting, logging, error handling)
- Structuring backend error responses or status codes
- Working on SKOUTEX, ExtraNinety, SuperNinety, DIAN, or SerenaTech

## Core Rules (always enforce)

1. **Consistent resource-oriented URLs.** `GET /api/v1/projects/:id/tasks` -- nouns, plural, nested for relationships. Never verbs in URLs.
2. **Correct HTTP methods and status codes.** GET=read, POST=create, PUT=full replace, PATCH=partial update, DELETE=remove. Return the right status (201 Created, 204 No Content, 400, 401, 403, 404, 409, 422, 429, 500). ([MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Status))
3. **Validate at the boundary.** Validate every request body, query param, and path param with a schema (Zod, Joi, AJV). Never trust client input. ([OWASP Input Validation](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html))
4. **Structured error responses.** Every error returns `{ error: { code, message, details? } }` with the correct HTTP status. Never leak stack traces, SQL, or internal paths to the client. ([OWASP Error Handling](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html))
5. **Auth tokens in `Authorization: Bearer` header.** Never in URL query strings. JWTs must be short-lived (15m access, 7d refresh). Validate signature, `exp`, `iss`, and `aud` on every request. ([RFC 7519](https://datatracker.ietf.org/doc/html/rfc7519))
6. **Database constraints enforce invariants.** NOT NULL, UNIQUE, FOREIGN KEY, CHECK constraints live in the DB, not just application code. Use UUIDv7 for primary keys, `snake_case` for column names, `BIGSERIAL` if sequential. ([PostgreSQL docs](https://www.postgresql.org/docs/current/ddl-constraints.html))
7. **Idempotency keys for mutations.** All POST/PATCH/DELETE endpoints must accept an `Idempotency-Key` header. Store the key + response; return cached response on retry.
8. **API versioning from day one.** `/api/v1/...` in the URL path. Never break existing clients -- add new fields, deprecate old ones, version up for breaking changes.
9. **Rate limit every public endpoint.** Sliding window per user/IP. Return `429 Too Many Requests` with `Retry-After` header. Use Redis for distributed rate limiting.
10. **Log every request, audit every mutation.** Structured JSON logs: `{ timestamp, requestId, method, path, userId, statusCode, durationMs }`. Audit trail for create/update/delete with `who`, `what`, `when`, `before`, `after`.

## HTTP Status Code Quick Reference

| Code | When to use |
|---|---|
| 200 | Successful GET, PUT, PATCH |
| 201 | Successful POST (resource created) -- include `Location` header |
| 204 | Successful DELETE (no body) |
| 400 | Malformed request (bad JSON, missing fields) |
| 401 | Missing or invalid auth token |
| 403 | Valid auth but insufficient permissions |
| 404 | Resource not found |
| 409 | Conflict (duplicate, version mismatch) |
| 422 | Validation failed (well-formed but semantically invalid) |
| 429 | Rate limited -- include `Retry-After` |
| 500 | Unexpected server error (log it, don't expose details) |

## Anti-Patterns (never do)

- Verbs in URLs (`/api/getUser`) -- use nouns + HTTP methods
- Leaking stack traces or SQL in error responses
- Storing passwords in plaintext -- bcrypt/argon2 only
- JWT in URL query string -- Authorization header only
- Missing DB constraints (relying on app code alone)
- Unbounded list endpoints -- always paginate (cursor or offset)
- Missing request validation -- validate everything at boundary
- Hardcoded secrets in source code -- env vars or secret manager
- `SELECT *` in production queries -- select explicit columns
- Missing rate limiting on auth endpoints (enables brute force)

## File Map

| What | File | Use for |
|---|---|---|
| REST API patterns | `templates/rest-api-patterns.ts` | Routes, handlers, pagination, versioning, idempotency |
| Database schemas | `templates/database-schemas.ts` | SQL patterns, indexing, migrations, NoSQL patterns |
| Authentication flows | `templates/auth-flows.ts` | JWT, OAuth/OIDC, PKCE, refresh tokens, middleware |
| Middleware & rate limiting | `templates/middleware-patterns.ts` | Validation, rate limiting, logging, CORS, request ID |
| Error handling | `templates/error-handling.ts` | AppError class, error middleware, structured responses |
| Sources | `references/sources.md` | RFCs, OWASP, MDN, Postgres docs |
| Full example | `examples/api-routes.ts` | Complete API with auth, validation, errors, rate limiting |

## Quality Gate

Before shipping any backend feature:

- [ ] Resource-oriented URLs with correct HTTP methods
- [ ] Every endpoint returns correct status codes
- [ ] Request validation via schema (Zod/Joi) on all inputs
- [ ] Structured error responses (no stack traces, no SQL leaks)
- [ ] Auth via `Authorization: Bearer` header, JWT validated (sig, exp, iss, aud)
- [ ] DB constraints enforce invariants (FK, UNIQUE, CHECK, NOT NULL)
- [ ] Idempotency-Key accepted on mutation endpoints
- [ ] API versioned (`/api/v1/...`)
- [ ] Rate limiting on all public endpoints (especially auth)
- [ ] Structured request logging (JSON, requestId, duration)
- [ ] Audit trail for mutations (who, what, when, before/after)
- [ ] Secrets in env vars, never in code
- [ ] List endpoints paginated (cursor or offset+limit)
- [ ] HTTPS only in production

## Authoritative Sources

| Topic | Source |
|---|---|
| HTTP status codes | [MDN: HTTP Status](https://developer.mozilla.org/en-US/docs/Web/HTTP/Status) |
| HTTP methods | [MDN: HTTP Methods](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods) |
| Authorization header | [MDN: Authorization](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Authorization) |
| JWT spec | [RFC 7519](https://datatracker.ietf.org/doc/html/rfc7519) |
| JWT best practices | [RFC 8725bis (draft)](https://datatracker.ietf.org/doc/draft-ietf-oauth-rfc8725bis/) |
| OAuth 2.0 | [RFC 6749](https://datatracker.ietf.org/doc/html/rfc6749) |
| OAuth 2.1 (draft) | [draft-ietf-oauth-v2-1](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-13) |
| PKCE | [RFC 7636](https://datatracker.ietf.org/doc/html/rfc7636) |
| OAuth security BCP | [RFC 9700](https://datatracker.ietf.org/doc/html/rfc9700) |
| REST security | [OWASP REST Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html) |
| Input validation | [OWASP Input Validation](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html) |
| Error handling | [OWASP Error Handling](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html) |
| Authentication | [OWASP Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) |
| PostgreSQL constraints | [postgresql.org/docs/ddl-constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) |
| PostgreSQL indexes | [postgresql.org/docs/indexes](https://www.postgresql.org/docs/current/indexes.html) |
| Rate limiting (Redis) | [redis.io/tutorials/ratelimiting](https://redis.io/tutorials/howtos/ratelimiting/) |

See `references/sources.md` for expanded notes.
