---
name: api-security-and-bot-protection
description: Use when building or changing authentication, sessions, JWT handling, permissions, CORS, security headers, or public forms, or when reviewing an endpoint for security. Do not use for concurrency, pagination, or query performance (use multi-user-api-design).
---

# API Security and Bot Protection

Coding agents often make endpoints "work" by skipping JWT verification, ownership checks, or server-side CAPTCHA checks. Those shortcuts lead to account takeover, data leaks, and bot abuse.

Apply the sections that match the task. Report other weaknesses you notice instead of fixing them unasked.

## 1. Authentication
- Use the project's existing auth library. Do not write your own token or password scheme.
- For a browser app on your own domain, prefer a server session in a `Secure`, `HttpOnly`, `SameSite` cookie, with CSRF protection on state-changing requests. Use OpenID Connect for sign-in through another provider.
- Use API keys for server-to-server calls. Keep them out of URLs and browser code.
- Hash passwords with Argon2id or bcrypt.
- Verify a JWT's signature, expiry, issuer, and audience, and fix the allowed algorithm in code. Passing only a key and an algorithm is not enough: PyJWT then accepts a token with any issuer or with no expiry.

```python
claims = jwt.decode(
    token,
    key,
    algorithms=["HS256"],
    issuer=EXPECTED_ISSUER,
    audience=EXPECTED_AUDIENCE,
    options={"require": ["exp", "iss", "aud"]},
)
```

Use the algorithm your identity provider signs with, such as `RS256`. Never take it from the token.

## 2. Authorization
- Check on the server, for every record, that the user may access it. Put the check in the query: `filter_by(id=order_id, user_id=current_user.id)`.
- Return `404` for another user's record, so the response does not confirm that it exists.
- Check roles on admin actions. Hiding a button is not a permission check.

## 3. Rate Limits and Bots
- Limit by account and IP on login, signup, password reset, and expensive endpoints. Choose the numbers from real traffic, and return `429` with `Retry-After`.
- On repeated login failures, slow down or challenge the attempt. A hard account lockout lets an attacker lock out real users.
- Verify Turnstile or reCAPTCHA tokens on the server with a timeout. Check `success`, `hostname`, and `action`, and reject the request if verification fails.
- Trust `X-Forwarded-For` only when your own proxy sets it.

## 4. Input
- Validate types, lengths, and formats with a schema. Reject unexpected fields on write requests to block mass assignment.
- Use parameterized queries or the ORM. Never build SQL from strings.
- If the server fetches a URL the user supplied, allow only expected hosts and block private addresses.

## 5. Transport, CORS, and Headers
- Serve production over HTTPS and redirect HTTP.
- List the allowed CORS origins. Never reflect any origin while allowing credentials. CORS only limits browsers, so it does not replace authentication.
- Every response: `X-Content-Type-Options: nosniff`.
- HTTPS sites: `Strict-Transport-Security: max-age=31536000`. Browsers remember it, so confirm HTTPS works first.
- JSON-only APIs: `Content-Security-Policy: default-src 'none'; frame-ancestors 'none'`.
- HTML pages: write a policy that lists the scripts, styles, and connections the page uses, then load the page and check the browser console. `default-src 'none'` alone breaks pages.

## 6. Responses and Logs
- Return only the fields the client needs, through a response schema. Never return password hashes, secrets, or internal-only fields.
- Send clients a generic error, such as RFC 9457 Problem Details, and log the detail on the server. Never expose stack traces or database errors.
- Log time, endpoint, status, and user ID. Keep tokens, passwords, and request bodies out of logs, and mask personal data.
- Alert on spikes in `401`, `403`, and `429`.

## 7. Versions
- Version a public API (`/v1/`, `/v2/`) so insecure endpoints can be retired. Remove old versions on a stated date instead of leaving them running.

## 8. Verify
Test the refusals as well as the success: no token, expired token, wrong issuer, another user's record, an extra field, and too many requests.

## Example

Bad:
`/signup` trusts `payload.get("captcha_passed")` from the browser, and `/orders/<order_id>` loads any order with an unverified JWT.

Good:
`/signup` validates the schema and verifies the CAPTCHA token with `requests.post(..., timeout=5)`. `/orders/<order_id>` verifies the JWT as above, queries by both order ID and user ID, returns `404` if nothing matches, and has a test in which user B requests user A's order.
