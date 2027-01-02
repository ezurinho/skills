---
name: smoke-plan
description: >
  Author an AGENT-EXECUTABLE, multi-layer E2E smoke spec (a staging runbook) for a
  feature or set of PRs — scenarios with preconditions, [RO]/[EXEC] steps, and
  per-layer checkpoints (DB SELECT / bff+internal API / UI via CDP / RabbitMQ events
  / logs) and PASS-FAIL verdicts, in the exact shape the `staging-e2e-smoke` skill
  executes. Use when asked to create a staging smoke plan/runbook for a feature or
  PRs, or to turn ACs/PRs into an executable E2E smoke spec. Self-contained: does its
  own PR/ticket analysis. Distinct from `qa-plan` (which authors a frontend-only human
  QA checklist) — this authors a multi-layer agent smoke spec. Does NOT execute the
  plan (that's `staging-e2e-smoke`), write automated tests, generate ACs (`ac`), or
  review code.
---

# smoke-plan — author an executable multi-layer smoke spec

Produces the spec that `staging-e2e-smoke` runs: a staging runbook of scenarios, each
proving a behavior across the layer(s) that actually demonstrate it (DB / API / UI /
events / logs), with `[RO]`/`[EXEC]` step tags and a PASS/FAIL verdict.

**This is a scaffolder, not a finished runbook.** It nails structure and the obvious
checkpoints derivable from ACs/code. The judgment-heavy parts — exactly which SQL proves
a scenario, crafting a webhook/event payload, knowing a domain's cohort/state model, which
steps need pod-exec — it marks with `<!-- NEEDS-AUTHOR: … -->` rather than fabricating.
Never invent a SQL query, endpoint, or payload you didn't verify.

The scaffold is a *seed*: it gets thicker each time `staging-e2e-smoke` executes it and writes
verified discoveries back (see that skill's Output). Early specs carry more `NEEDS-AUTHOR`;
mature ones carry almost none.

**Backend / data-pipeline changes are in scope — and they need a read-path scenario, not just a write-path one.** A change whose effect surfaces in the UI (a recomputed metric, a corrected counter, a state the banner reads) gets **two** scenario classes: (1) a *control-plane* scenario proving the write happened (cron/job completes, log line fires, the DB row updates), and (2) a *read-path* scenario asserting the **rendered/served** value equals the corrected source-of-truth value — read it at the layer the user actually experiences (bff/internal API response + UI via CDP), not just the DB. "Source correct" and "rendered correct" are different checkpoints: a metric can be right in `precalculated_data` and still render stale or wrong on the banner. A spec that stops at the DB write under-verifies a user-visible fix.

**For recompute-materialized / derived metrics, add a third class: a *computation-correctness* scenario that invokes the producing code DIRECTLY, not via the recompute.** Reading a stored row conflates "is the logic correct" with "was it recently recomputed," and re-deriving with a fresh `now() - interval 'N'` drifts the window vs the recompute's frozen anchor (false mismatch). Author the computation scenario as an in-process call to the producer (tinker: resolve the service/use-case from the container, pass an explicit shared window + constructed input variants, read the returned value) — `[EXEC]`, no recompute, no anchor drift, exercises the real gate/validation/SQL, and reaches config-gated variants (enabled/disabled/invalid/edge) by **constructing** the input rather than waiting for a workspace to be configured. Keep the control-plane (write) + read-path (served) classes for the **wiring** (config → stored → served); the direct call is for the **logic**. This un-blocks scenarios that would otherwise be "BLOCKED-ON-CONFIG."

## Relationship to other skills (read first)
- **Self-contained.** Does its own PR/ticket analysis (Phase 1); depends on no other skill to run first.
- **Upstream is `implement`.** `implement`'s Phase 3.5 AC-coverage matrix marks which ACs unit tests can't cover ("manual verification" / ❌ gaps) — those are this skill's **primary seed**. Ingest the matrix when the PR has one (Phase 1, step 6) instead of re-deriving coverage.
- **Composes with `ac`** for layered GIVEN-WHEN-THEN; `ac`'s 9-layer taxonomy *is* the "which layer to checkpoint" mapping (Phase 2).
- **Hands off to `staging-e2e-smoke`** for execution; that skill posts run results as comments on the tracking issue this skill creates.
- **Not `qa-plan`.** `qa-plan` authors a frontend-only human QA checklist; this authors a multi-layer agent smoke spec. Pick by audience/scope — neither depends on the other.

## Arguments
Parse from `{{args}}`: PR URLs and/or Linear ticket IDs and/or a feature description.
If nothing usable is provided, ask.

## Phase 1 — Ingest & analyze (self-contained)
1. Fetch PRs in parallel: `gh pr view <n> --repo <owner>/<repo> --json title,body,files,commits,labels,headRefName,baseRefName`.
2. Fetch related Linear tickets in parallel (`get_issue`, `includeRelations: true`): parent/epic, team, project, **milestone (phase)**, blocking/blocked-by chains. Source ACs from the **ticket body**, not the project body (project bodies describe future phases).
3. Classify changes by **layer and service** (frontend / bff / service / DB / events / config) — this drives which checkpoint layer each assertion lands in.
4. **Mine code & schema for concrete checkpoints — don't placeholder what's derivable.** Before stamping `NEEDS-AUTHOR`, read the source to ground each checkpoint:
   - **DB** → read the migration / model / domain entity for real table + column names, enum/flag values (e.g. a `feature_id`), **column types** (a UUID column needs UUID fixtures, not labels), and JSON shapes; read the use-case for the invariants the data must satisfy.
   - **Thresholds & gating** → pin exact numeric thresholds and eligibility gates from the code (e.g. a banner's `nearLimit` cutoff, plan-tier eligibility) and define seed values *relative to them* (seed 85% to cross an 80% threshold, not 75%). A precondition that misjudges a threshold or plan gate yields a false PASS/FAIL — e.g. an ineligible plan correctly hiding a banner reads as a bug if the precondition didn't encode the gate.
   - **API** → find the endpoint in the FE service file (the exact path the FE calls) and the controller for response shape + status mapping.
   - **Known landmines** → search Linear (related/blocking tickets, the epic) for pre-existing bugs on the touched paths; cite them as `⚠️` callouts in the scenario.
   Reserve `NEEDS-AUTHOR` for what code *can't* tell you: third-party runtime behavior (e.g. Stripe quirks), which staging fixtures exist, and anything only learned by running.
5. **Feasibility:** for each candidate scenario's precondition, walk the local repo source and confirm it's reachable under current code. Unreachable → move to an Out-of-scope list with the deferring ticket. Reachable-only-via-edge-case → document the trigger.
6. **Coverage — prefer the upstream matrix.** If the PR carries an `implement` AC-coverage matrix (its Phase 3.5: ✅ Full / ⚠️ Partial / ❌ Gap per AC), **ingest it**: the ❌ ("manual verification") and ⚠️ rows are your scenario seed — don't re-derive coverage `implement` already computed. Only when no matrix exists, fall back to grepping the touched repos' tests yourself. Either way: skip what CI fully proves (or include as a light "double-check" citing the test); smoke's value is the **cross-layer** behavior unit tests can't reach.

## Phase 2 — Map each assertion to its proving layer(s)
This is smoke-plan's unique job: turn behaviors/ACs into **layered checkpoints**. Use the
`ac` layer taxonomy → checkpoint mechanism:

| AC layer (from `ac` / CLAUDE.md) | Smoke checkpoint |
|---|---|
| Repository / persistence, business state | **DB SELECT** (read-only) against the service DB |
| Request validation, business logic, response shape, error mapping | **bff / internal HTTP** with the logged-in token — assert status + body |
| Authentication / authorization | HTTP with/without the right principal — assert 401/403/200 |
| User-facing behavior, visibility/affordance | **UI via CDP** — assert rendered DOM |
| Event publishing (backend) | **RabbitMQ / consumer effect** — assert downstream state or log |
| Client analytics emission (FE, e.g. PostHog) | **network capture of the ingest POST + backend ingestion query** — NOT console/`window.posthog.debug()` (apps commonly wrap the SDK in a private adapter, so no global exists, and often set `capture_pageview:false`). Capture the wire event (`postDataBuffer()` + gunzip) and cross-check in the analytics project scoped to the fixture (`workspace_id` post-workspace, `distinct_id` pre-workspace). |
| Cross-service flow, timing | **log trace by correlation id** across services |

Pick the **minimal set of layers that actually proves** the behavior; prefer the lowest layer
that's authoritative, add UI only when the behavior *is* the UI. Tag each step `[RO]`
(SELECT, signed HTTP, CDP read) or `[EXEC]` (artisan/tinker/pod-exec, webhook POST, seeding).

## Phase 3 — Emit the smoke spec (in `staging-e2e-smoke`'s shape)
Write a runbook doc **in English**, in the structure below (mirrors the existing
`docs/plans/*-e2e-smoke.md` runbooks):

- **Frontmatter:** title, date, owner, related epic + tickets + PRs, status `draft — pending execution`.
- **Conventions:** PASS/FAIL/PARTIAL/N-A verdict legend; the staging-only + SELECT-only hard rule.
- **Setup:** reference `staging-e2e-smoke`'s coordinates (don't restate prod topology); per-service DBs; required fixtures (and how to create them via the app, never `psql` DML).
- **One block per scenario:**
  ```markdown
  ### <ID> · <title> (<ticket>)
  **Validates:** <behavior proven>
  - **Precondition:** <state; note reachability if edge-case>
  - **Selectors / reach:** <leave a slot — the executor fills verified UI selectors and the state-reach recipe here on first run (write-back), so later runs don't re-scan. Record per scenario/phase, NOT per URL: a stateful SPA renders different DOM at the same route. Empty until run once.>
  - **Steps:**
    1. **[RO|EXEC]** <action>
  - **Checkpoint:**
    ```sql        # or HTTP / DOM-selector / LogQL — whatever the layer is
    <query/assertion, or `<!-- NEEDS-AUTHOR: exact query for X -->`>
    ```
    Expected: <expected result>
  - **Verdict:** PASS if <…>; FAIL if <…>.
  ```
- **Results table** (snapshot, one row per scenario, all ⬜) — with a line: *durable per-run record = comments on the tracking issue.*
- **Out-of-scope:** scenarios excluded by feasibility, with the deferring ticket.
- **Teardown:** every fixture-creating spec ships a teardown that **records original values and restores them exactly**; state explicitly whether the scenario touches **Stripe / real money** and assert the fixture workspace is **staging-only + test-mode** (a real charge, even if refunded, is not acceptable on a non-test ws).

**`[EXEC]` tinker/pod-exec blocks must be executor-ready** (the executor runs each block in a *separate* pod session): fully-qualified class names (**no `use` imports** — they break tinker over stdin), **self-contained** (re-declare every var in each block; rebuild closures), each with its **expected stdout** (`Expected: …`) and a **self-checkpoint** the runner verifies itself (the SELECT/DOM/log that proves it) — *not* an external sign-off. Mark a step **`[APPROVAL]`** only when it's irreversible / charge-triggering / cross-service, so the executor pauses for a human OK there; reversible and idempotent steps run straight through.

## Phase 4 — Present & refine
Show the draft (summary: N scenarios by layer, M out-of-scope w/ reasons, K `NEEDS-AUTHOR`
gaps). `AskUserQuestion`: **Approve** / **Modify** / **Cancel**. Do not write files or create
tickets until approved.

## Phase 5 — Emit & persist (after approval)
The spec lives in the **repo as a versioned file** — its source of truth. Linear holds a
**tracking issue that links to it**, plus run results and bugs. Do **not** copy the spec into
the Linear description: it's versioned and PR-reviewed in the repo, evolves with the code it
tests, and Linear descriptions mangle SQL/code-heavy content (per `qa-plan` Phase 6.5).
1. **Write the runbook file** to `docs/runbooks/<YYYY-MM-DD>-<ticket-or-feature>-smoke.md` — the established convention (see `leadbilling/docs/runbooks/`, `websocket/docs/runbooks/`). Monorepo-root `docs/runbooks/` for cross-service specs; `<service>/docs/runbooks/` for single-service ones (ask if unclear). This file is the spec SSOT. **Not** `docs/plans/` (that's implementation plans) and **not** an `e2e/` folder (`e2e` already denotes automated test code: `front-leadsales/e2e`, `backend-for-frontend-service/src/e2e`).
2. **Create the tracking Linear issue** (`save_issue`): mirror team/project/parent from Phase 1; title `[Smoke] E2E staging smoke: <feature>`; `blockedBy` + `relatedTo` the impl tickets; description **links** the runbook file + impl tickets (does not duplicate them). This issue is where `staging-e2e-smoke` posts per-run result comments and where bugs are linked.
3. **Hand off:** execute with `staging-e2e-smoke`; run results persist as comments on this issue.

## Key constraints
- **Scaffolder honesty:** never fabricate a checkpoint. Unknown exact query/payload → `<!-- NEEDS-AUTHOR -->`. (`detect, don't assume`.)
- **Minimal proving layers** per scenario; lowest authoritative layer first.
- **`[RO]`/`[EXEC]` on every step**, so the executor and access constraints are explicit.
- **Executor-ready `[EXEC]` blocks:** FQN (no `use`), self-contained (re-declare vars per block); pin thresholds/eligibility and column types from source.
- **Teardown restores originals + declares blast radius:** does it touch Stripe/real money? is the fixture ws test-mode?
- **Staging-only, SELECT-only** discipline carried into the spec; fixtures via the app, never `psql` DML.
- **Phase-aware ACs:** never assert a future-milestone invariant against current PRs.
- **Spec is in English**; Linear, not Jira.
- **Spec → repo file (SSOT); Linear → tracking issue that links to it.** Never duplicate the spec into Linear.

## What this skill does NOT do
- Execute the spec → `staging-e2e-smoke`.
- Author a frontend-only human QA checklist → `qa-plan`.
- Generate acceptance criteria → `ac`.
- Write automated tests, deploy PRs, or review code.
