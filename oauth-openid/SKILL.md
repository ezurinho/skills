---
name: oauth-openid
description: Implement OAuth 2.0 and OpenID Connect flows correctly — auth code + PKCE, client credentials, scopes, tokens
---

# OAuth 2.0 and OpenID Connect

## When to Use
- Adding "Sign in with Google/GitHub/Microsoft" or an enterprise SSO (Okta, Entra ID, Auth0)
- Exposing an API that third-party apps must call on a user's behalf
- Machine-to-machine access between internal services (client credentials)
- Replacing long-lived API keys with short-lived tokens
- Implementing delegated access for a mobile or single-page app
- Integrating with an identity provider that speaks OIDC

## When NOT to Use
- For first-party password login where an opaque session cookie is simpler and safer
- For service-to-service inside a trust boundary where mTLS or signed workload identity (SPIFFE) is sufficient
- As a substitute for authorisation — OAuth grants access; your app still enforces what the token can do
- Rolling your own OAuth server when a hosted IdP or off-the-shelf (Keycloak, Ory Hydra) will do

## Core Principles
1. **Always use Authorization Code + PKCE for user-facing clients.** Implicit and Resource Owner Password flows are deprecated by OAuth 2.1 and RFC 9700.
2. **PKCE is mandatory for public clients** (SPA, mobile) and strongly recommended for confidential clients too.
3. **Tokens are bearer credentials:** treat an access token like a password. Short TTLs, HTTPS only, never in URLs, never logged.
4. **Validate every token on every request:** signature, issuer, audience, expiry, and scope. A cached "it was valid earlier" is not validation.
5. **Separate identity from authorisation:** ID tokens prove *who*; access tokens grant *what*. Don't use ID tokens as API credentials.
6. **Refresh token rotation with reuse detection:** one-time-use refresh tokens, and if one is replayed, revoke the entire family.
7. **Scope down, scope narrow:** request the minimum scopes; define your own API scopes granularly, not one super-scope.

## Step-by-Step Execution
1. **Pick the right flow.** User-facing web/mobile/SPA = Authorization Code + PKCE. Service-to-service = Client Credentials. Device with no browser = Device Authorization Grant.
2. **Register the client.** Redirect URIs must be exact; wildcards invite open-redirect attacks. For public clients, mark as such and enforce PKCE.
3. **Generate PKCE verifier and challenge** (`S256`, 43-128 chars). Store the verifier in secure session state; send only the challenge on `/authorize`.
4. **Redirect to `/authorize`** with `response_type=code`, `state` (CSRF token), `nonce` (OIDC), `scope`, `client_id`, `code_challenge`, `code_challenge_method=S256`.
5. **Handle the callback.** Verify `state` matches session, then POST to `/token` with the code and the stored verifier.
6. **Validate tokens.** JWT: verify signature against JWKS, check `iss`, `aud`, `exp`, `nbf`, `nonce`. Opaque: call introspection endpoint (RFC 7662).
7. **Store tokens securely.** Web: HttpOnly + Secure + SameSite=Lax cookies, never localStorage for refresh tokens. Native: OS keychain / Keystore.
8. **Refresh tokens rotate.** On each refresh, issue a new refresh token and invalidate the old one. Detect reuse and revoke the family.
9. **Logout.** Clear session, call RP-Initiated Logout (OIDC), revoke refresh token via RFC 7009.
10. **Monitor.** Log grants, consents, token issuance, and revocations. Alert on high rates of failed validations or reuse-detection triggers.

## Key Patterns / Examples

### Authorization Code + PKCE (server-side)
```typescript
// /login — start the flow
app.get("/login", (req, res) => {
  const verifier = base64url(crypto.randomBytes(32));
  const challenge = base64url(crypto.createHash("sha256").update(verifier).digest());
  const state = base64url(crypto.randomBytes(16));
  const nonce = base64url(crypto.randomBytes(16));

  req.session.pkce = { verifier, state, nonce };

  const url = new URL(`${ISSUER}/authorize`);
  url.searchParams.set("response_type", "code");
  url.searchParams.set("client_id", CLIENT_ID);
  url.searchParams.set("redirect_uri", REDIRECT_URI);
  url.searchParams.set("scope", "openid email profile api:read");
  url.searchParams.set("state", state);
  url.searchParams.set("nonce", nonce);
  url.searchParams.set("code_challenge", challenge);
  url.searchParams.set("code_challenge_method", "S256");
  res.redirect(url.toString());
});

// /callback — exchange code for tokens
app.get("/callback", async (req, res, next) => {
  try {
    const { code, state } = req.query;
    const pkce = req.session.pkce;
    if (!pkce || state !== pkce.state) throw new Error("state mismatch");

    const body = new URLSearchParams({
      grant_type: "authorization_code",
      code: String(code),
      redirect_uri: REDIRECT_URI,
      client_id: CLIENT_ID,
      code_verifier: pkce.verifier,
    });
    const tokenResp = await fetch(`${ISSUER}/token`, {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body,
    });
    if (!tokenResp.ok) throw new Error(`token exchange failed: ${tokenResp.status}`);
    const tokens = await tokenResp.json();
    // validate id_token, persist session, drop PKCE state
    await verifyIdToken(tokens.id_token, { nonce: pkce.nonce });
    req.session.user = await persistSession(tokens);
    delete req.session.pkce;
    res.redirect("/");
  } catch (err) { next(err); }
});
```

### Client credentials (service to service)
```bash
curl -s -X POST https://issuer.example.com/token \
  -d grant_type=client_credentials \
  -d client_id=$CLIENT_ID -d client_secret=$CLIENT_SECRET \
  -d scope="reports:read"
```

### Token lifetime defaults
| Token | Typical TTL | Notes |
|---|---|---|
| Access token (user) | 5-15 min | Short, no refresh needed most pages |
| Access token (m2m) | 15-60 min | Match workload latency |
| Refresh token | 7-90 days sliding | Rotate on every use |
| ID token | Minutes | Only for authentication moment |
| Authorization code | < 60 seconds | Single use |

## Anti-Patterns

**Bad:** storing access tokens in `localStorage` for a SPA.
```javascript
localStorage.setItem("access_token", token);  // XSS-exfiltrable
```
**Good:** backend-for-frontend pattern — tokens live in HttpOnly cookies on the server, browser only sees session cookie.

**Bad:** accepting an ID token as an API credential.

**Good:** use the access token for APIs; use the ID token only to establish who logged in at session start.

**Bad:** using the Resource Owner Password Credentials grant to log users in through your app.

**Good:** Authorization Code + PKCE — the user authenticates at the IdP, your app never sees the password.

## Checklist
- [ ] Authorization Code + PKCE used for all user-facing clients
- [ ] Redirect URIs are exact matches, no wildcards
- [ ] `state` and `nonce` validated on callback
- [ ] JWT signature, `iss`, `aud`, `exp`, `nbf` verified on every request
- [ ] Access tokens short-lived (<= 15 min for users)
- [ ] Refresh tokens rotate on use, reuse detection in place
- [ ] Scopes defined granularly; least-privilege requested
- [ ] Tokens never logged, never in URLs
- [ ] Web clients use HttpOnly/Secure/SameSite cookies, not localStorage
- [ ] Logout revokes refresh token and ends IdP session (RP-initiated logout)
- [ ] Rate limiting and anomaly detection on `/token`
- [ ] Consent screens show accurate scope descriptions

## Common Pitfalls
- **JWT `alg:none`:** libraries that accept unsigned tokens. Mitigation: use a library with `alg` allow-list, reject `none` and HMAC confusion.
- **JWKS caching without rotation:** stale keys after IdP rotates. Mitigation: cache with short TTL, refresh on unknown `kid`.
- **Open redirector on callback:** accepting arbitrary `redirect_uri` values. Mitigation: strict allow-list at the IdP and the app.
- **Overbroad scopes:** requesting `user:*` when you need `email`. Mitigation: start narrow; only add scopes when a feature needs them.
- **Token in query string:** shows up in logs, referrers, history. Mitigation: Authorization header only.
- **Missing `aud` check:** accepting a token minted for another service. Mitigation: verify audience matches this API.

## Further Reading
- RFC 6749 (OAuth 2.0) and RFC 6819 (Threat Model)
- OAuth 2.1 draft (consolidates best practices, deprecates implicit flow)
- RFC 7636 (PKCE), RFC 8252 (OAuth for Native Apps), RFC 9700 (Best Current Practice for OAuth 2.0 Security)
- OpenID Connect Core 1.0 specification
- OAuth 2.0 Security Best Current Practice — current IETF guidance; treat as authoritative
