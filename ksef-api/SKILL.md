---
name: ksef-api
description: "KSeF API 2.0 — e-faktury ustrukturyzowane: auth challenge i tokeny, XAdES, sesje online/wsadowe, wysyłka i pobieranie faktur, UPO, numer KSeF, kody QR, tryb offline24, limity, Problem Details. Triggery: KSeF, e-faktura, FA(3), UPO, awaria KSeF, Peppol."
allowed-tools: Bash(curl *), Bash(jq *), Bash(source *), Bash(python3 *), Bash(openssl *), Read, Write
---

# KSeF API

KSeF is a legal/financial system. Default to safe, inspectable work: read docs, build payloads, validate assumptions, and require explicit confirmation before production writes or any action that sends, closes, revokes, grants, or changes real data.

## Official Sources

KSeF v2 is currently API `2.6.1` in TEST, DEMO, and PRD, checked 2026-07-04; builds are `2.6.1-te/tr/pr-20260630.2`. The OpenAPI `info.version` reports only `v2`; read the first line of `info.description` for the real build, e.g. `**Wersja API:** 2.6.1 (build ...)`.

- Production docs: `https://api.ksef.mf.gov.pl/docs/v2/index.html`
- Test docs/OpenAPI: `https://api-test.ksef.mf.gov.pl/docs/v2/index.html`
- GitHub guide/spec repo: `https://github.com/CIRFMF/ksef-api` (latest release `v2.6.1`, 2026-06-10)
- Changelog: `https://github.com/CIRFMF/ksef-api/blob/main/api-changelog.md`
- Official MF clients with full API 2.0 support: `https://github.com/CIRFMF/ksef-client-csharp`, `https://github.com/CIRFMF/ksef-client-java`
- Integrator hub: `https://ksef.podatki.gov.pl/ksef-na-okres-obligatoryjny/wsparcie-dla-integratorow/` (docs, limit-increase form, KSeFan chatbot, contact form)
- Status: `https://api-latarnia.ksef.mf.gov.pl/status`, messages: `https://api-latarnia.ksef.mf.gov.pl/messages`
- Technical announcements: `https://ksef.podatki.gov.pl/komunikaty-techniczne/`
- Topic pages: FA(3), FA_RR, certyfikaty KSeF, offline24, QR/kody weryfikujące, awaria całkowita, MCU, and rollout stages under `https://ksef.podatki.gov.pl/`.
- Local notes (env URLs, auth endpoints, endpoint groups, errors, publicKeyId rotation): [references/api-v2-notes.md](references/api-v2-notes.md)

Obligatory-period context, not legal advice:

- 2026-02-01: KSeF 2.0 mandatory for large enterprises; KSeF 1.0 permanently disabled.
- 2026-04-01: mandatory for all issuers except the smallest, with invoiced sales up to 10 000 PLN/month.
- 2027-01-01: mandatory for everyone. Today PRD KSeF is live and legally binding.

Outage/offline rule: check latarnia `status` and `messages` first. Then use the official `tryb offline24` and `awaria całkowita` pages for procedure, QR/kod weryfikujący handling, and user-facing guidance.

## Environment And Secrets

`source ~/.secrets/env` before real calls. Variables:

| Variable | Purpose |
|---|---|
| `KSEF_ENV` | `test`, `demo`, or `prod`; default `test` unless the user says otherwise. |
| `KSEF_BASE_URL` | Optional explicit override, e.g. `https://api-test.ksef.mf.gov.pl/v2`. |
| `KSEF_CONTEXT_TYPE` | Usually `Nip`; can be `InternalId` or `NipVatUe` where supported. |
| `KSEF_CONTEXT_VALUE` | Context value, e.g. NIP. |
| `KSEF_TOKEN` | Secret Token KSeF for token-based auth. Never print it. |
| `KSEF_AUTHENTICATION_TOKEN` | Temporary operation token from `/auth/ksef-token` or `/auth/xades-signature`. |
| `KSEF_ACCESS_TOKEN` | JWT access token for protected calls. |
| `KSEF_REFRESH_TOKEN` | Refresh token for `/auth/token/refresh`. |

Multi-business profiles (keep company details out of the global skill):

```bash
export KSEF_DEFAULT_PROFILE="COMPANY_A"
export KSEF_COMPANY_A_ENV="prod"
export KSEF_COMPANY_A_CONTEXT_TYPE="Nip"
export KSEF_COMPANY_A_CONTEXT_VALUE="1234567890"
export KSEF_COMPANY_A_TOKEN="..."
```

Never paste raw JWTs, Token KSeF values, private keys, or certificate private material into conversation, commits, or output files; redact to short prefixes.

## Helper CLI

Python stdlib + local `openssl` for RSA-OAEP token encryption.

```bash
KSEF=~/.agents/skills/ksef-api/scripts/ksef_api.py
"$KSEF" --help

"$KSEF" status                                                 # latarnia status + messages
"$KSEF" --env test openapi                                     # build line + sorted paths
"$KSEF" --env test challenge                                    # or --profile COMPANY_A
"$KSEF" --env test public-keys --usage KsefTokenEncryption
"$KSEF" --profile COMPANY_A init-ksef-token --out auth-init.json
KSEF_AUTHENTICATION_TOKEN="$(jq -c '.authenticationToken' auth-init.json)" \
  "$KSEF" --env test auth-status \
  --reference-number "$(jq -r '.referenceNumber' auth-init.json)" \
  --auth-token-env KSEF_AUTHENTICATION_TOKEN
KSEF_AUTHENTICATION_TOKEN="$(jq -c '.authenticationToken' auth-init.json)" \
  "$KSEF" --env test redeem \
  --auth-token-env KSEF_AUTHENTICATION_TOKEN \
  --out tokens.json
"$KSEF" --env test auth-status --reference-number "..." --auth-token-env KSEF_AUTHENTICATION_TOKEN
"$KSEF" --env test redeem --auth-token-env KSEF_AUTHENTICATION_TOKEN --out tokens.json
"$KSEF" --env test refresh --refresh-token-env KSEF_REFRESH_TOKEN

# The known read-only metadata query is allowlisted despite using POST.
KSEF_ACCESS_TOKEN="$(jq -c '.accessToken' tokens.json)" \
  "$KSEF" --env test request POST "/invoices/query/metadata?pageSize=250" \
  --body '{"subjectType":"Subject2","dateRange":{"dateType":"Issue","from":"2026-04-01T00:00:00Z"}}' \
  --access-token-env KSEF_ACCESS_TOKEN

# Download invoice XML without the helper's JSON response envelope.
KSEF_ACCESS_TOKEN="$(jq -c '.accessToken' tokens.json)" \
  "$KSEF" --env test request GET "/invoices/ksef/..." \
  --access-token-env KSEF_ACCESS_TOKEN \
  --raw-out invoice.xml

# Other non-GET generic calls require --confirm-write (still ask before prod writes).
"$KSEF" --env test request GET /limits/context --access-token-env KSEF_ACCESS_TOKEN
```

Token arguments and token environment variables accept either the raw token string or the
KSeF object `{"token":"...","validUntil":"..."}`. Prefer compact `jq -c` extraction when
passing the object through the shell; never print it.

## Authentication Flow

Same mental model for Token KSeF and XAdES:

1. `POST /auth/challenge` → `challenge`, `timestamp`, `timestampMs`, `clientIp`. Challenge lives 10 minutes.
2. Pick method:
   - Token KSeF: encrypt `{tokenKSeF}|{timestampMs}` with the KSeF public key for `KsefTokenEncryption` (RSA-OAEP SHA-256, Base64); fetch current keys and include the matching `publicKeyId`.
   - XAdES: prepare `AuthTokenRequest` XML and sign it externally with the relevant certificate/profile. Do not fake XAdES signing in ad hoc code.
3. Start auth: `POST /auth/ksef-token` or `POST /auth/xades-signature` → `referenceNumber` + temporary `authenticationToken`.
4. Poll `GET /auth/{referenceNumber}` with `Authorization: Bearer {authenticationToken}` until `200` or terminal failure (`100` = in progress).
5. `POST /auth/token/redeem` **once** with the same temporary token → `accessToken` + `refreshToken`; repeat calls fail.
6. Use `accessToken` for protected endpoints; `POST /auth/token/refresh` when needed.

## Safety Rules

- Default to TEST. For DEMO/PRD, state the environment and base URL before calls.
- Before production writes, show endpoint, method, payload summary, context identifier, and expected legal/operational effect; wait for explicit confirmation such as `TAK, produkcja`.
- Writes include: sending invoices, opening/closing sessions, batch sessions, granting/revoking permissions, token generation/revocation, certificate enrollment/revocation, testdata mutations.
- Prefer `X-Error-Format: problem-details`; on `429` respect `Retry-After`; `410 Gone` on auth status = retention (7 days) expired. Details in references.
- For large implementation work, prefer the official C# or Java clients from MF over hand-rolling XAdES, encryption, XML signing, or invoice packaging.
