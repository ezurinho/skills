---
name: backend-standards
description: Backend API and service standards - the mandatory signup/OTP/profile, forgot-password/OTP/reset, and login/2FA flows, plus auth security, API conventions, data access, Stripe payments via MCP, and testing. Use when building or reviewing a backend, API, auth system, OTP or 2FA flow, password reset, session handling, webhooks, or Stripe integration.
---

# Backend standards

Companion to the backend module constitution (`.magician/templates/backend-constitution.md`). The constitution states the gates; this skill says how to satisfy them.

Language rules still apply on top of this — for a Node backend, also follow `javascript-standards`.

## Default stack

**Express + TypeScript + PostgreSQL + Redis** unless the module constitution records a different choice. Layering runs one way: `routes -> controllers -> services -> repositories`. HTTP types stop at the controller; SQL and Redis calls stop at the repository. For a Node backend, `javascript-standards` applies on top of this skill.

Every module is a folder under `src/modules/` named after the module:

```text
./src/
  modules/
    auth/
      auth.route.ts        # required - paths + middleware
      auth.controller.ts   # required - HTTP in, HTTP out
      auth.service.ts      # required - business rules, no req/res
      auth.repository.ts   # optional but preferred - SQL / Redis
      auth.schema.ts       # optional - validation schemas
```

Other modules import through the route file only. Shared infrastructure (`config/`, `db/`, `middleware/`, `lib/`) lives outside `modules/`.

## Default helpers

Four helpers exist in every backend, in `src/lib/` and `src/middleware/`. Modules use them; they never re-implement them locally.

| Helper | File | Job |
|--------|------|-----|
| Unified response | `lib/response.ts` | one success and one failure envelope for the whole API |
| Async handler | `lib/async-handler.ts` | forward a rejected promise to the error middleware |
| Auth middleware | `middleware/auth.middleware.ts` | authenticate, then authorize |
| Upload middleware | `middleware/upload.middleware.ts` | multer config with limits and a type allowlist |

### Unified response

Success: `{ success: true, data, meta? }`. Failure: `{ success: false, error: { code, message, details? } }`.

1. Controllers return through the helper - a bare `res.json(...)` in a controller is a defect
2. `code` is stable and machine-readable; `message` never leaks SQL, a stack trace, or credential material
3. `meta` carries pagination only
4. Status code and envelope always agree

### Async handler

1. Wrap every async route handler so a rejection reaches the error middleware
2. Express 5 propagates rejected promises natively - keep the wrapper for one consistent call shape; on Express 4 it is mandatory, since an unwrapped rejection hangs the request
3. The wrapper forwards only - it never swallows, logs, or reshapes the error
4. `try/catch` in a controller adds context and rethrows; it never converts a failure into a 200

### Auth middleware

1. Deny by default - a route is authenticated unless explicitly registered as public
2. `authenticate` verifies the access token, loads the actor, attaches a typed `req.user`, and issues nothing
3. `authorize(...)` runs after it and is separate: 401 is authentication, 403 is authorization, never conflated
4. Reject expired, revoked, or wrong-type tokens - a refresh or 2FA challenge token is not an access token - and pin the expected algorithm
5. Read from the `Authorization` header or the session cookie only; never from a query string, where tokens land in logs
6. Attach identity only - business rules stay in the service

### Upload middleware (multer)

1. Configure once, apply per route with an explicit field name and file count; never mount it globally
2. Always set `limits` for file size and count - no unbounded upload
3. Sniff the content to determine type; never trust `mimetype` or the extension. Allowlist, never denylist
4. Generate the stored filename - never use the client-supplied name, never interpolate a client value into a path
5. Prefer memory storage streamed to object storage; local disk is for development or a justified exception
6. Uploads are authenticated and rate limited like any other credentialed route
7. Clean up rejected or failed uploads - no orphaned temp files

## Redis

Redis is the ephemeral store; PostgreSQL stays the source of truth. Losing Redis degrades the service, it never corrupts it.

| Use | Key | TTL |
|-----|-----|-----|
| OTP hash | `auth:otp:<userId>:<purpose>` | 10 min |
| OTP attempt counter | `auth:otp:attempts:<userId>` | matches the OTP |
| 2FA challenge | `auth:2fa:challenge:<token>` | 5 min |
| Refresh family / revocation | `auth:refresh:<familyId>` | refresh lifetime |
| Rate limit counter | `rl:<action>:<ip or userId>` | window length |

1. Every key is written with a TTL; a persistent key needs a stated reason
2. Never store raw OTPs, password hashes, card data, or unencrypted PII
3. Never `KEYS` in a request path - use `SCAN` or a tracked set
4. Counter updates are atomic - `INCR` + `EXPIRE` in one round trip, or a Lua script
5. One shared client with reconnect and an error handler; a dropped connection must not kill the process
6. Invalidate cache entries explicitly on write

## Default backend modules

Every backend has `auth`, `profile`, and `notifications` — these three are required. `payments` is optional: add it only when the product takes money. Scaffold each with its own `constitution.md` from the backend template and register it in `.magician/memory/modules.md`.

## Flow 1 — signup

```text
POST /auth/signup  ->  POST /auth/verify-otp  ->  profile created
```

| Step | Behavior |
|------|----------|
| signup | Validate input. Create user `status=unverified`. Issue OTP (`purpose=signup`). Return 202 with no token. |
| existing unverified email | Re-issue OTP. Do **not** create a second user, do not error in a way that confirms the address. |
| existing verified email | Same 202 response. Send a "someone tried to sign up" notice to the owner instead of an OTP. |
| verify-otp | Check hash, expiry, attempts, purpose. On success: `status=verified` **and** create the profile in one transaction. Then issue the session. |
| failure | Increment attempts. After 5, invalidate the OTP and require a resend. |

Do not create the profile at signup time. Do not issue a session before verification. A verified user with no profile means the transaction boundary is wrong.

## Flow 2 — forgot password

```text
POST /auth/forgot-password  ->  POST /auth/verify-otp  ->  POST /auth/reset-password
```

| Step | Behavior |
|------|----------|
| forgot-password | Always return the same 202 body and comparable timing. Issue an OTP (`purpose=password_reset`) only for a real verified account. |
| verify-otp | On success return a single-use reset token, TTL 10 minutes, bound to the user and purpose. Do not change the password here. |
| reset-password | Require the reset token, not the OTP. Enforce password policy. Reject reuse of the current password. |
| after reset | Consume the token, revoke every session and refresh token, and email the owner "your password changed". |

The three steps stay separate. Collapsing verify and reset into one endpoint makes the OTP a bearer credential for an unbounded window.

## Flow 3 — login

```text
POST /auth/login  ->  (2FA enabled?)  ->  POST /auth/2fa/verify  ->  session
```

| Case | Behavior |
|------|----------|
| bad credentials | Generic 401. Same shape and timing as an unknown account. Always run the hash comparison, even for a missing user, to avoid a timing oracle. |
| unverified user | Generic 401 plus a fresh OTP; do not describe the state in the response. |
| 2FA disabled | Issue access + refresh token. |
| 2FA enabled | Issue a challenge token only (TTL 5 minutes, single use, not a session). No access token yet. |
| 2fa/verify | Accept a TOTP code (RFC 6238, 30s step, +/-1 window) or a single-use recovery code. On success exchange the challenge for a session. |
| 2fa failures | Rate limit hard — 5 attempts, then invalidate the challenge and force a new login. |

Enrolment: `2fa/enable` returns the secret and recovery codes **once**, and is only complete after the user confirms a valid code. `2fa/disable` requires a fresh second factor. Recovery codes are hashed like passwords.

## OTP rules

1. Six digits from a cryptographically secure RNG — never `Math.random`
2. Store a hash, never the code itself
3. TTL 10 minutes, single use, invalidated when a new one is issued
4. Max 5 verification attempts, then dead
5. Constant-time comparison
6. Scoped by `purpose` — a signup OTP must not satisfy a password reset
7. Never logged, never in a response body, never in a URL
8. Rate limit issue and verify per account and per IP

## Sessions and tokens

1. Short-lived access token (15 minutes), long-lived rotating refresh token
2. Refresh rotation with reuse detection — a replayed refresh token revokes the whole family
3. Server-side revocation list; logout, password reset, and 2FA changes revoke sessions
4. Refresh tokens in httpOnly, secure, sameSite cookies for browser clients
5. Never put a secret, password hash, or full profile in a JWT payload
6. Verify `alg` explicitly; never accept `none`

## API conventions

1. RESTful resource paths, plural nouns, verbs only for actions like `/auth/verify-otp`
2. Correct status codes: 400 validation, 401 unauthenticated, 403 unauthorized, 404 missing, 409 conflict, 422 semantic, 429 rate limited
3. One error shape across the API, via the unified response helper: `{ success: false, error: { code, message, details? } }` — stable machine-readable `code`
4. Validate and parse every request body into a typed shape at the boundary
5. Pagination is cursor-based with a hard maximum page size
6. Idempotency keys on any endpoint that creates money or messages
7. Version the public surface before the first external consumer

## Data access

1. Parameterized queries only — never string-built SQL; on Postgres use numbered placeholders, never interpolation
2. Migrations are versioned, reviewed, and forward-only; no destructive migration without an explicit plan step
3. Transactions wrap multi-write invariants (verification + profile creation, reset + revocation)
4. Index every foreign key and every column used for lookup by credential or token
5. Soft-delete user data where regulation requires recovery; hard-delete on request where it requires erasure
6. No PII in logs — hash or redact emails and phone numbers

## Payments (Stripe)

The plugin ships the Stripe MCP server (`https://mcp.stripe.com/`, OAuth). Use it when the work touches Stripe.

1. Use MCP tools (`stripe_api_search`, `stripe_api_details`, `search_stripe_documentation`) to find the right API and its exact parameters instead of guessing from memory
2. Use MCP reads to inspect real objects in a sandbox while debugging
3. Runtime code calls the Stripe SDK — MCP is a development-time tool, not a request-path dependency
4. Keys come from env; use a restricted key in development; never commit one
5. Verify every webhook signature before acting, and make handlers idempotent — Stripe retries
6. Treat the webhook, not the client redirect, as the source of truth for fulfilment
7. Amounts are integer minor units; never floats, never client-supplied prices — look the price up server-side
8. Money paths carry tests, including the duplicate-webhook case

## Testing

1. Every mandatory flow gets an end-to-end test through the public API
2. Test the failure modes explicitly: expired OTP, reused OTP, wrong purpose, attempt cap, replayed refresh token, 2FA bypass attempt, duplicate webhook
3. Assert on what is absent — no session before verification, no profile before OTP, no token before the second factor
4. Fake the clock for expiry; never sleep
5. Never call live Stripe in tests — use fixtures or a sandbox with test clocks

## Review checklist

- [ ] Flows implemented in the mandated order, no step merged or skipped
- [ ] No profile before verification; no session before the second factor
- [ ] OTPs hashed, scoped by purpose, expiring, single-use, attempt-capped, constant-time compared
- [ ] Passwords Argon2id/bcrypt; recovery codes hashed
- [ ] No account-existence leak in body, status, or timing
- [ ] Rate limits on signup, login, OTP issue/verify, reset
- [ ] Refresh rotation with reuse detection; reset revokes all sessions
- [ ] Parameterized queries; transactions around multi-write invariants
- [ ] Stripe keys from env, webhooks signature-verified and idempotent, amounts in minor units
- [ ] No PII or credentials in logs
- [ ] Module layout is `src/modules/<name>/` with route/controller/service; no cross-layer leakage
- [ ] Redis keys namespaced and TTL-bound; no credential material in Redis; counters atomic
- [ ] Responses go through the unified envelope; no bare `res.json` in a controller
- [ ] Async handlers wrapped; uploads bounded, type-sniffed, filename generated
- [ ] Routes authenticated by default; 401 vs 403 correct; token type and algorithm checked
- [ ] Failure-mode tests present
