---
name: staging-e2e-smoke
description: >
  Drive end-to-end smoke verification of a feature against the LIVE Leadsales
  staging environment, and root-cause discrepancies by cross-referencing every
  layer: staging Postgres (read-only SELECT), kubectl exec (artisan/commands),
  the staging frontend via Chrome DevTools Protocol (Playwright) — either the
  DEPLOYED build or, for an unmerged branch, a LOCAL `npm run dev` build proxying to
  staging backends — bff / internal endpoints with a logged-in Firebase token,
  client-emitted analytics (PostHog) captured on the wire, and pod logs (trace by
  correlation id). Use when asked to smoke-test or verify a feature end-to-end on
  staging, verify an unmerged frontend branch's behavior/instrumentation locally,
  reproduce a UI+API+DB issue on staging, execute a staging runbook, or
  confirm "does X actually work in staging". Domain-agnostic: the feature/scenario
  is supplied per run (e.g. by a runbook); this skill is the executor + method.
---

# Staging E2E smoke harness

A repeatable harness for verifying a feature **on live staging** across all layers, and
for root-causing where a behavior breaks. The scenarios come from a spec — a runbook
authored by `smoke-plan` (or hand-written), a ticket, or a "does this work?" ask;
**this skill is how you execute and cross-check them.**

> **Not frontend-only — use it for backend/data fixes with user-visible effects too.** When a backend or data-pipeline change alters a value the user sees (a recomputed banner metric, a corrected counter, a state chip), the verification is not done at the DB. Include a checkpoint that reads the value at the layer the user experiences — the deployed UI via CDP, or the bff/internal response the client consumes — and asserts it matches the DB source of truth. Verifying only the DB row proves the write is correct, not that the user sees the corrected result; those are different layers and the read path can lag, cache, or transform.

> **Target the coordinates below — nothing else.** This machine's *defaults* point at prod
> (kubectl `current-context`, a possibly-coexisting prod DB tunnel), so don't rely on
> defaults: pass the staging coordinate **explicitly** on every call and **identity-check**
> the connection before trusting a result. Postgres access is **SELECT-only** — data writes
> go through the app (artisan/API/UI), never `psql` DML.

## Staging coordinates (single source of truth)

| Layer | Coordinate |
|---|---|
| Frontend (deployed) | `https://staging.leadsales.services` |
| Frontend (local, unmerged branch) | `https://localhost:<vite-port>` — detect the real port from the dev-server banner (front-leadsales pins **3000**, not vite's 5173 default) |
| bff web base | `https://api-stg.leadsales.services/v2/web` |
| Firebase project | `leadsales-staging-9cf5f` |
| kubectl context | `Leadsales-Staging` |
| App namespace | `staging` (most workloads) |
| Postgres | `127.0.0.1:5431` via `~/.claude/.env.aurora-staging` (SELECT-only) |
| CDP debug Chrome | `http://127.0.0.1:9222` |
| PostHog (analytics) | staging project **401607** ("Staging LS") — via the `posthog` MCP `switch-project`; prod is 150188 |

Always supply these explicitly (`--context=Leadsales-Staging`, `PGPORT=5431`, the `api-stg`
base) and verify the connection actually lands on staging — never inherit ambient defaults.

### Local-FE mode (verifying an unmerged / undeployed frontend branch)

The deployed staging FE only has what's merged. To smoke a frontend change that is **still on a feature branch** (the common Phase-7 case in `/implement` — a config repo may say "deployed" while the code isn't), run the branch **locally against the staging backends**: `npm run dev` serves the branch at `https://localhost:<port>`; `vite.config.ts` proxies auth/API to the real staging Firebase + `api-stg`, so DB / kubectl / bff / PostHog stay the exact coordinates above. Only the FE bundle is local. Rules:
- **Confirm the checkout is on the target branch + HEAD before launching** (`git -C <repo> branch --show-current` / `git log -1`); you are validating *that* branch, so a stale checkout silently smokes the wrong code.
- **Inject runtime keys inline at launch, never into `.env`** (e.g. `VITE_POSTHOG_KEY=<401607 token> npx vite --host`). Omit vite's `--open` so only the CDP Chrome touches the app.
- **Detect the served URL from the dev-server banner** (port varies per repo); point CDP Chrome at it.
- Everything else in this skill (DB/kubectl/HTTP/logs/analytics layers, SELECT-only, teardown) is unchanged — the backend is still staging.

## The six access layers

A staging feature touches FE → bff → service(s) → DB, emits logs, and (for FE work) fires
client analytics. Verify/triangulate across the relevant layers; never conclude from one.

1. **Postgres (read-only)** — current row state, before/after snapshots, invariants.
2. **kubectl exec** — run app commands (artisan, cron commands) in a pod; read pod logs.
3. **Frontend (CDP)** — drive the staging UI (deployed *or* local-branch build), inspect rendered DOM.
4. **bff / internal HTTP** — call the exact endpoints the FE calls, with the logged-in token.
5. **Logs** — trace a single request across services by correlation id.
6. **Client analytics (on the wire + ingestion)** — for FE instrumentation smokes: capture the events the browser actually POSTs, and confirm them in the analytics backend. See "Client analytics capture" below. This is the authoritative layer for "did event X emit with property Y / did removed event Z stop emitting" — the DOM shows *state*, not *what was captured*.

## Setup (once per session)

### Postgres — staging, SELECT only
```bash
source ~/.claude/.env.aurora-staging     # raises the SSH tunnel; exports PGHOST/PGPORT/PGUSER/PGSSLMODE
export PGDATABASE='<service-db>'          # e.g. workspace-service, billing-service. NOT set by the env file.
psql -A -t -c "SELECT current_database(), inet_server_addr(), inet_server_port();"  # identity check
```
- Staging Postgres is the `127.0.0.1:5431` coordinate above. The identity check is mandatory because a different tunnel may be bound (defaults aren't yours): confirm `inet_server_*` and that `ps aux | grep 'ssh.*-L'` shows the forward targeting `database.stg.…` before trusting any query.
- Mongo-backed services (e.g. chatbot-service) are **not** in Aurora — reach them via their service endpoint, not psql.
- `~/.env.aurora-staging` is a sourceable tunnel+libpq-env file. If missing/broken, see `reference/env-aurora-staging.md`.

### kubectl — staging context
```bash
CTX=Leadsales-Staging                     # the coordinate; pass it on EVERY call (the ambient default is not it)
kubectl --context=$CTX get pods -A | grep <service>
POD=$(kubectl --context=$CTX get pods -n staging | grep -E '<service>-[0-9a-f]+-' | grep -vE 'worker|consumer' | awk '{print $1}' | head -1)
kubectl --context=$CTX exec "$POD" -n staging -- php artisan <command>   # app-level writes are OK; this is the legit path
```
- Most app workloads live in the **`staging`** namespace. Verify the pod/ns exists before querying (per kubectl debugging prefs).
- Always pass `--context=$CTX` explicitly — never rely on `current-context`.
- **Pods rotate mid-run** — re-resolve `$POD` on *every* exec (a name cached from an earlier step 404s after a rollout). Pick the main service pod, **not** `*-queue-worker` / `*-rabbitmq-consumer`.

### tinker over stdin (running app code non-interactively)
```bash
kubectl --context=$CTX exec -i "$POD" -n staging -- env HOME=/tmp php artisan tinker <<'PHP'
$x = app(\Fully\Qualified\Contract::class)->method();   # FQN inline — NOT `use` imports
echo "result={$x}\n";
PHP
```
- **FQN inline; never stacked `use` statements** — over stdin PsySH throws a duplicate-alias compile error and the *whole buffer* fails to compile (so nothing runs — a clean abort, not a partial write).
- **Vars don't persist across separate `exec` calls.** Re-declare `$ws`/`$featureId`/etc. in each block, or run dependent steps in **one** invocation; closures (e.g. an `$anchor`) must be rebuilt in the session that calls them.
- Some pods reject the PsySH config dir (`Writing to /nonexistent/.config/psysh is not allowed`) → prepend `env HOME=/tmp`.
- **Capture affected-row counts** (`$n = Model::where(...)->update/delete(...); echo $n;`) as evidence, and **echo before/after values** so teardown can restore the original exactly.

### Frontend via CDP (deployed or local)
```bash
# For a LOCAL-branch smoke, first start the dev server (keys inline, not in .env; no --open):
#   cd <repo> && VITE_POSTHOG_KEY=<401607 token> nohup npx vite --host >/tmp/vite.log 2>&1 &
#   grep -m1 -E 'Local:|ready in' /tmp/vite.log   # read the served https://localhost:<port>
# Then launch a dedicated debug Chrome (binary directly — `open -na` is unreliable when Chrome is already running):
nohup "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-debug-9222 \
  --no-first-run --no-default-browser-check "<FE-url>" >/tmp/chrome-debug.log 2>&1 &   # FE-url = deployed or https://localhost:<port>
curl -s --max-time 3 http://127.0.0.1:9222/json/version   # verify CDP (use 127.0.0.1, NOT localhost — CDP binds IPv4)
```
- **Auth is a manual user handoff** — you cannot authenticate. Enumerate *all* human-handoff points up front and batch them: **login** (land on `/auth/sign-in`, ask the user, confirm `localStorage.idToken`), **OTP / SMS** on a fresh sign-up, **third-party OAuth popups** (e.g. Meta Embedded Signup opens `facebook.com/login.php` in a new tab — the user closes it to produce the failure path). Drive everything you can via CDP; pause only at these external-dependency steps.
- **Look for dev/test affordances before driving the long way.** A `import.meta.env.DEV` toolbar / step-nav / "simulate" buttons / env overrides can reach most target states without the real external dependency (in front-leadsales: "reset onboarding", direct step-nav, "Simular Exitosa/Error/Popup", business-hours override) — reaching 9/11 connect-flow states without a real WhatsApp connection. Grep the repo for the button text to learn what each does before clicking.
- Drive with the bundled `scripts/cdp.mjs` (connects over CDP with Playwright). It needs a local Playwright install — it auto-locates one (e.g. `front-leadsales/node_modules/playwright`).

### Client analytics capture (PostHog — for FE instrumentation smokes)
When the smoke asserts "event X emits with property Y" or "removed event Z no longer emits", the DOM can't prove it — capture the events two ways:
```bash
# Real-time wire capture: a persistent Playwright listener over CDP that decodes the ingest POSTs.
# KEY: read request.postDataBuffer() (raw bytes) and gunzip it — request.postData() returns a
# lossy string that fails to decompress, so you silently capture nothing.
```
```js
// inside a connectOverCDP listener:
ctx.on('request', req => {
  if (!/us\.i\.posthog\.com\/(e\/|i\/v0\/e|batch)/.test(req.url())) return;
  const buf = req.postDataBuffer(); if (!buf) return;
  let txt; try { txt = zlib.gunzipSync(buf).toString(); } catch { txt = buf.toString('utf8'); }
  // JSON.parse(txt) → {event, properties}; append to an NDJSON log for the whole session
});
```
- **`window.posthog` is often NOT a global** (the app may wrap posthog-js in a private adapter), so `posthog.debug()` console capture won't work — the network layer above is the reliable one. Provider-is-live sanity = the init-time `POST /flags/` + `window._POSTHOG_REMOTE_CONFIG`, since apps commonly set `capture_pageview: false` (no `$pageview` to look for).
- **Ingestion cross-check** via the `posthog` MCP against **project 401607** (`switch-project` first). Scope every query to your fixture — the project also receives deployed-FE traffic from other testers, so an unscoped absence query false-FAILs and an unscoped presence false-PASSes. Scope onboarding/post-workspace events by `properties.workspace_id`; scope pre-workspace events (sign-up/register) by `distinct_id`. Boolean props: compare with `toString(properties.<bool>)` — a bare `!= ''` errors on a bool column.
- **Evidence link for the run record:** `generate-app-url` has **no filtered-events URL**; the practical per-event evidence anchor is the **person timeline** `/persons/{uuid}` (resolve `SELECT DISTINCT person_id …` — register/anon and onboarding/identified events may split across two persons), plus a HogQL `countIf(event IN <removed names>)=0` result for absence.

### Token for bff/internal HTTP
```bash
TOK=$(node scripts/cdp.mjs token)         # extracts JSON.parse(localStorage.idToken) from the live session
curl -s -w "\nHTTP %{http_code}\n" "https://api-stg.leadsales.services/v2/web/<path>" -H "Authorization: $TOK"
```
- bff web base: `https://api-stg.leadsales.services/v2/web`. Token expires ~1h — re-extract.
- Call the **exact** endpoint the FE calls (find it in the FE service file) so FE and curl see the same response.

## Driving the UI (scripts/cdp.mjs)
```bash
# read / navigate
node scripts/cdp.mjs state                              # current url / title / logged-in?
node scripts/cdp.mjs switch-ws <workspaceId> <url>      # switch workspace via localStorage, reload, report
node scripts/cdp.mjs inspect <url> '<cssSelectorPrefix>'# report presence/text of matching nodes
node scripts/cdp.mjs eval <url> '<js returning JSON>'   # arbitrary read of DOM/localStorage
# drive (multi-step flows) — return the resulting DOM state after each action
node scripts/cdp.mjs read                               # dump headings + inputs + enabled buttons of the current page
node scripts/cdp.mjs fill '<cssSelector>' '<value>'     # type into an input (targets by selector; use [placeholder=..] / [name=..])
node scripts/cdp.mjs clicktext '<button text regex>'    # Playwright actionable click of a button by text
node scripts/cdp.mjs jsclick '<text regex>'             # in-page native .click() over button,a,[role=button] — use this to bypass overlays
```
- **`jsclick` is the reliable driver past fixed overlays.** A `fixed … z-[9999]` element (e.g. a DevToolbar) intercepts Playwright's actionable `click()`/even `{force:true}` — the click lands on the overlay. `jsclick` finds the element by text and calls its native `.click()` in-page, which fires React's handler regardless of what's painted on top. It also searches `a` anchors (many CTAs are `<a>` links, not `<button>`s), which a button-only selector misses.
- **Async transitions:** after an action that triggers an API call (verify, generate, connect), wait several seconds and re-`read` before asserting — the next screen/emit lands after the round-trip, not synchronously.
- **Workspace switch without UI:** set `localStorage.currentWorkspaceId` (JSON), `removeItem('currentWorkspace')` + `removeItem('workspaceInfo')`, reload. The wid must be in `localStorage.currentUser.workspaces`. The front re-fetches role/workspaceInfo on reload.
- Mutate state through the **UI**, not raw `fetch()` — the UI exercises the real path (interceptors, providers, error handling). But raw in-page `fetch()` to api-stg **does work** for reads: it is blocked only when it carries a header outside bff-web's allow-list, which is ONE global list in `src/config/config.init.go` (`Content-Type, Origin, Accept, Authorization, x-api-key, X-Correlation-ID, X-Request-ID, sentry-trace, baggage`). axios works because its interceptor set sits entirely inside that list. When a raw fetch IS blocked, Chrome names the culprit: `Request header field <name> is not allowed by Access-Control-Allow-Headers in preflight response` — so a header-bisect is never needed. Note Chrome does not expose the preflight `OPTIONS` to Playwright, and `curl -X OPTIONS` shows the server's response but does not enforce CORS, so only an in-page fetch proves blocked-vs-allowed. (Verified GRO-908, 2026-08-11.) To reset a feature's local state between scenarios, `localStorage.removeItem('<feature_state_key>')` (grep the hook for the key) + re-navigate.

## Method — how to actually verify / root-cause

- **Detect, don't assume.** Confirm each fact against the live system before concluding. Code-reading alone is the #1 source of wrong root-cause hypotheses in a multi-service app. When app behavior contradicts your code reading, trust the app and dig.
- **Layer isolation.** When a UI behavior is wrong, walk the chain: FE renders? → bff endpoint returns what? → downstream service returns what? → DB row says what? → logs say what? Find the first layer that diverges. (Example that found a real bug: FE banner missing → bff `/acceptance` 424 → workspace-service returned 200 → therefore the fault is bff enrichment, not the service or the empty data the FE handles fine.)
- **Controlled before/after.** To prove causation, change one thing on one workspace and re-measure the *same* endpoint/DOM. Snapshot before; compare after.
- **Trace logs by correlation id.** Reproduce the request, grab the `correlationId` / `X-Request-Id` from the bff request log, then grep that id across the relevant pods to follow the call across services. bff-web is high-volume — never wide-grep; always trace by id.
- **Map the recurring path once.** When a value is computed by a cron/command, find and read it (e.g. `kubectl get cronjob ... -o yaml` for the exact command), then reproduce that command manually with `--dry-run` first.
- **Pin provenance.** State whether a number is pre- or post-change, and which code path / query produced it, before drawing conclusions.
- **Recompute-materialized metrics: invoke the producing code directly — don't read a stored row.** A value written by a cron/backfill (e.g. `lead_agent_pending_acceptances.precalculated_data`) is only as fresh as the last recompute, so a stored row tells you "when it last ran," not "is the logic correct now." Two failure modes follow: (1) you assert on stale data, and (2) if you "verify" by re-running a hand-copied SQL with `now() - interval 'N days'`, your window is offset by minutes from the recompute's frozen anchor, so stored-vs-recomputed can differ even when the code is correct (sliding-window **anchor drift**). Instead, **call the deployed producer in-process via tinker with an explicit, shared window and constructed inputs** — it runs the real code path (gates, validation, the exact SQL emitted), reads live data on demand, needs **no recompute**, and has no anchor drift:
  ```php
  $svc = app(\Fully\Qualified\Contract::class);
  $s = new \DateTimeImmutable('-30 days', new \DateTimeZone('UTC'));
  $e = new \DateTimeImmutable('now', new \DateTimeZone('UTC'));   // ONE window for every comparison call
  echo $svc->computeForWorkspace($ws, $s, $e, /* constructed config variant */)->someMetric;
  ```
  This also lets you exercise config-gated variants (enabled/disabled/invalid/edge) by **constructing** the input object — no need to wait for a workspace to be configured or for the cron to run. Reserve the recompute → stored-row → served-value path for proving the **wiring** (does the configured value flow end-to-end), which the direct call deliberately bypasses. The two answer different questions: direct call = "is the computation correct right now"; wiring = "does the stored/served value match what the computation produces."

## Running `[EXEC]` steps safely
- **Gate destructive / money-moving steps.** Before any delete, billing mutation, or step that can trigger a charge, **read-only verify the target is genuinely a test fixture** — staging-only and Stripe **test-mode**. A "test" workspace *name* can hide a real customer (check subscription history / livemode first; a year of real renewal cycles ≠ a fixture). Prefer a **non-mutating probe** when one proves the same thing, and never use a real writer as a connectivity check. If reality contradicts the spec's assumption, **stop and surface it** — don't proceed on the author's framing.
- **Guard before you destroy.** Null-check fetched entities, and place the guard *before* any cleanup delete so a failed precondition can't leave half-torn-down state (e.g. verify the new target's sub exists before deleting the old fixture's rows).
- **On failure, check for partial writes** before retrying — re-SELECT the counter/ledger and report whether the failed step left side effects (a tinker compile error aborts atomically; a mid-sequence runtime error may not).
- **You are the verifier — self-check each block across layers; don't hand off.** After an `[EXEC]` block, confirm the result *yourself* via the authoritative layer (Aurora SELECT, rendered DOM, log) — that's what the five-layer design is for; never post a result and wait for someone else to SELECT. The only step that warrants a **human pause is authorization**, not verification: stop and get explicit confirmation before an *irreversible*, *charge-triggering*, or *cross-service* mutation (a real charge, an acceptance writer hitting another service). Everything reversible/idempotent runs straight through. Always self-verify teardown lands at baseline (e.g. 0/0/0).
- **Spec test-data can be wrong.** When a fixture value mismatches DB reality (wrong type — e.g. a UUID column fed a plain label; wrong threshold — seeding 75% under an 80% cutoff), report it and propose the fix, then write the correction back to the runbook (per Output) — don't silently improvise around it.

## Gotchas (env-specific, learned the hard way)
- Defaults are not yours: the ambient kubectl context and any already-bound DB tunnel may belong to another environment. Pin the staging coordinate explicitly and identity-check the connection — don't assume a port/context is free or correct.
- CDP: connect to `http://127.0.0.1:9222`, not `localhost` (IPv6 resolution fails).
- `open -na "Google Chrome"` is unreliable if Chrome is already running → launch the binary directly with a dedicated `--user-data-dir`.
- Minimal pod images often lack `curl`/`head` → use `wget -qO-`, and never pipe pod output through `head` inside the exec.
- Page never reaches `networkidle` (Intercom/PostHog keep sockets open) → navigate with `domcontentloaded` + a fixed `waitForTimeout`; screenshots time out → read `document.body.innerText` instead.
- `shell` state doesn't persist between Bash calls → `source ~/.claude/.env.aurora-staging` in every command that needs psql, and don't pipe `source` (subshell drops the exports).
- Aurora staging tunnel: even after `source ~/.claude/.env.aurora-staging`, pass **`-h 127.0.0.1 -p 5431` explicitly** to `psql` — the exported `PGHOST/PGPORT` aren't always honored and it falls back to the local socket (`/tmp/.s.PGSQL.5432`). The tunnel reaches **both `workspace-service` and `chats-service`** (and other Aurora DBs) via `-d <db>` — you don't need a pod to query the messaging Postgres. The tunnel can drop between calls; re-`source` (it re-raises) and identity-check before trusting results.
- tinker over stdin: **arrow functions (`fn(...) => ...`) are flaky** and can abort the whole buffer (exit 1) — use explicit statements / a `foreach` with full lines instead. (Plus the known `HOME=/tmp` for the PsySH config dir, FQN-not-`use`, and re-declare vars per block.)
- The Lead Agent acceptance/banner endpoint (`GET /v2/web/workspace/{wid}/lead-agent/acceptance`) **404s for ACCEPTED workspaces** — it serves the *pending*-acceptance banner only. For a read-path check, pick a banner-eligible (e.g. NONE-state) workspace the logged-in user is a **member** of (non-member wid → 404 too).
- PostHog event capture: read `request.postDataBuffer()` + `zlib.gunzip`, NOT `request.postData()` (lossy string → decompress fails → silent zero captures). Events POST to `…/i/v0/e/`. `window.posthog` may be absent (private adapter) and `capture_pageview:false` is common, so don't wait for a `$pageview` or use `posthog.debug()`; the wire capture + ingestion query are the layers. HogQL on a boolean prop needs `toString(properties.<bool>)`.
- Fixed-overlay dev toolbars intercept Playwright clicks → drive with `jsclick` (in-page native `.click()`), and include `a` anchors in the selector (CTAs are often links).
- Local-FE mode: the dev-server port is per-repo (front-leadsales = 3000, not vite's 5173) — read it from the banner; start `vite` without `--open`; inject `VITE_*` keys inline, never write `.env`. `browser.close()` on a `connectOverCDP` connection detaches only your client (does NOT close the user's Chrome) — a transient "target closed" from a racing second connection is harmless; re-check `…/json/version` and retry.

## Composes with
`psql` (prod read-only — different target), `leadsales-observability:kubectl-logs` / `prod-incident-tracing` (log access + incident method), `compound-engineering:agent-browser` (alt browser driver), `verify`. This skill is the staging-specific **executor** that ties them together.

**Handoff with `qa-plan`:** `qa-plan` *authors* a frontend-first manual QA plan from PRs and files it as a Linear ticket. This skill *executes* a spec across all layers. If the spec you're running is a `qa-plan` Linear ticket, treat that ticket as the run's tracking issue: execute its TCs (extending them with the DB/API/log checks `qa-plan` intentionally omits) and post the run results as a comment on it.

## Output & persistence
- Report PASS / FAIL / BLOCKED / NOT-TESTED per scenario, each with concrete evidence (SQL result, HTTP code, DOM state, log line).
- **Persist the run as a comment on its tracking issue in Linear** — the spec's related epic/issue (a runbook names it in frontmatter; otherwise ask which issue). One comment **per run**: dated, the scenario verdict table, the evidence, and any data you mutated. Comments are append-only, so each run keeps its own history — never overwrite a prior run's record. (This is the team convention: runbook teardown sinks evidence to "el ticket correspondiente," and Linear is the tracking SSOT.)
- **Bugs** → their own Linear issues, linked from the run comment; mirror the related issue's team/project/parent and label `Bug` + the service.
- **Enrich the spec (write-back).** When a run turns a `NEEDS-AUTHOR` placeholder into a verified checkpoint, hits a reusable gotcha/landmine, or surfaces a new scenario, write that back into the **runbook file** (the spec SSOT) — the *procedure*, never the per-run results (those are the Linear comment). Rules: only what you **verified this run** (no fabrication); fixtures/IDs recorded as *examples to verify*, not load-bearing constants; targeted edits that respect existing manual content; **edit the file, don't commit** — leave the diff for human review. This is what ratchets a thin scaffold toward a deep runbook over runs. (Spec = how to test; Linear = what happened — never conflate them.)
- **Bank UI selectors + reach-recipes so you stop re-scanning.** The runbook IS the executor's memory — use it. As you discover a **stable** selector (a `data-testid`, a `[name=]`/`[placeholder=]`, an exact button/anchor text) or a **state-reach recipe** (the click sequence to get to a screen — e.g. "Simular Error API ×2 with Regresar between → escalated"; "stage editor: +Agregar etapa → fill empty labels → Confirmar embudo"), record it into that scenario's `Selectors / reach:` slot (or its Steps) via write-back. On a *known* scenario, read the recorded selectors and **use them before re-scanning** the DOM. Two hard rules: (1) **record per scenario/phase, NEVER cache DOM by URL** — a stateful SPA renders wildly different DOM at the same route (e.g. `/onboarding` is connect / failed / escalated / skipped / success), so a URL-keyed DOM cache hands back confidently-wrong selectors; (2) prefer `data-testid` when it exists and **flag its absence** as the highest-leverage fix (scanning by placeholder/text is the reason re-scans are needed at all). Do NOT put feature selectors in cross-session auto-memory (`/memory/`) — they're feature-specific and the runbook already records them.
- If the spec carries a "latest results" table (e.g. a runbook §results section), update it as a **snapshot** and point it at the Linear run comment for the durable log — the in-place table is not the system of record (it overwrites; Linear comments don't).
- **Solved-problem knowledge** (confirmed root cause + fix) goes in the repo's `docs/solutions/`, separate from per-run QA results.
- Always note staging data you mutated so it can be restored.
