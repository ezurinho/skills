---
name: owasp-check
description: Audits code for common security vulnerabilities (OWASP Top 10 style) such as injection, broken access control, secrets in code, SSRF, and unsafe deserialization, and proposes concrete fixes. Use when the user asks for a security review or audit, or before shipping code that handles user input, auth, files, or payments.
---

# Security Check

Find exploitable problems, not theoretical ones. Every finding needs a concrete attack path.

## Scope

Default to the current diff (`git diff` plus `git diff --cached`, or `<base>...HEAD` on a branch). If the user asked for a full audit, map the attack surface first: HTTP handlers, RPC endpoints, CLI args, file uploads, message consumers, webhooks, cron jobs, and anything that reads environment variables or config.

## What to check

For each entry point, trace untrusted input to where it is used (the "sink"):

| Category | Look for |
|----------|----------|
| Injection | String-built SQL/NoSQL queries, shell commands (`exec`, `os.system`, `subprocess(shell=True)`), LDAP, template rendering of user input, `eval` |
| Broken access control | Missing authz checks, IDOR (object IDs from the request used without an ownership check), admin routes without role checks, trusting client-sent user IDs or roles |
| Authentication | Plaintext or fast-hash passwords (use bcrypt/scrypt/argon2), missing rate limiting on login/OTP, JWT `alg: none` or unverified signatures, long-lived tokens, session fixation |
| Secrets | API keys, passwords, private keys committed to code or config; secrets written to logs or error messages |
| SSRF | Server fetching user-supplied URLs without an allowlist; access to cloud metadata (`169.254.169.254`) or internal hosts |
| Path traversal | User input in file paths without normalization and a base-directory check; zip-slip on archive extraction |
| XSS | Unescaped user content in HTML, `dangerouslySetInnerHTML`, `innerHTML`, `v-html`, `\|safe`, markdown rendered without sanitizing |
| Deserialization | `pickle`, `yaml.load` (not `safe_load`), Java native serialization, `gob`/`encoding` of untrusted data into interfaces |
| Crypto | MD5/SHA1 for security purposes, ECB mode, hardcoded IVs/keys, `math/rand` / `random` used for tokens (use `crypto/rand` / `secrets`) |
| Web config | Permissive CORS (`*` with credentials), missing CSRF protection on cookie-authenticated state changes, cookies without `HttpOnly`/`Secure`/`SameSite` |
| Resource abuse | Unbounded request bodies, uploads or pagination; regex with catastrophic backtracking; missing timeouts on outbound calls |
| Dependencies | Known-vulnerable versions: run the ecosystem's audit tool if available (`govulncheck ./...`, `pip-audit`, `npm audit`) |

## Report

Only report issues you can tie to a concrete attack path. For each finding:

```
[HIGH] SQL injection in order search — api/orders.go:88
Attack: GET /orders?sort=id;DROP TABLE users-- is concatenated into the ORDER BY clause.
Fix: map `sort` through an allowlist of column names; values still go through placeholders.
```

Severity: **CRITICAL** (remote, unauthenticated, data or system compromise), **HIGH**, **MEDIUM**, **LOW**. Order findings by severity, and end with what you checked and found clean, so the user knows the coverage. Offer to apply the fixes; prefer the safest fix over the smallest one.
