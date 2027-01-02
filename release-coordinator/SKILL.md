---
name: release-coordinator
context: conversation
allowed-tools: AskUserQuestion, Bash, Read, Grep, Glob, Agent, Skill, Write, mcp__plugin_slack_slack__slack_read_channel, mcp__plugin_slack_slack__slack_read_thread, mcp__plugin_slack_slack__slack_search_channels, mcp__plugin_slack_slack__slack_send_message_draft, mcp__linear-server__save_issue, mcp__linear-server__list_teams, mcp__linear-server__list_projects, mcp__linear-server__list_issues, mcp__linear-server__get_issue
description: Coordinate a themed, cross-repo staging→main release under Release Framework v2. Use when the user asks to audit pending work by theme, bundle cross-service promotions into a coordinated rollout, produce a release plan, track a multi-service release, or draft its announcement. Triggers on "prepare the X release", "what's pending to ship for Y", "coordinate the Z rollout", "create release plan", "release tracking for". Do NOT trigger for single-repo promotion (use `deploy`), rollout watching (use `monitor`), code review (use `ask-crispr`), or hotfix cherry-picks.
---

Coordinate a themed release that spans multiple repos. This skill **plans, tracks, and announces** a cross-service release; it does **not** execute promotions, watch rollouts, or review code — those are owned by sibling skills (see "Delegation map"). Runs in phases; each produces an artifact the user reviews before the next begins.

This skill is the successor to the archived `release-train` skill. It exists because Release Framework v2 (ratified 2026-07-16) moved release *execution* into dedicated, single-responsibility skills, leaving one job unowned: the **theme-level, cross-repo coordination** that the bot's per-repo scheduled train and the ticket-scoped `deploy` skill don't cover.

## Framework grounding (do not restate the norm — reference it)

The release norm lives in the **`leadsales-engineering-playbook`** (SSOT), enforced per repo by `release-config.yaml` + the `release.md` PR template + org-level CI checks. This skill *applies* those rules; it is not their source of truth. Framework v2 explicitly disfavors encoding the norm in personal config ("not versionable/auditable") — so when a rule here drifts from the playbook, the playbook wins. Re-read it if a release decision hinges on an exact rule.

Load-bearing principles this skill assumes:
- **P-1** The human reviews the change; the machine guards the release. No release requires a meeting.
- **P-2** `main` is the production branch.
- **P-3** Missing the train never blocks the train — unconfirmed items drop to the next window, never held.
- **P-4** Everything reaching `main` exists first in `staging`. Partial releases promote already-merged commits, never original work.
- **P-5** No release without a known rollback (default = ArgoCD revert to the previous revision).

Three lanes, risk-proportional (per-repo lane rules live in `deploy`'s `references/lanes.md`):
- **Release Train** (default, ~90%): the bot opens a scheduled `staging → main` PR per tier; authors mark their item validated; the rotating **Train Conductor** merges when green (merge commit, never squash).
- **Controlled**: auto-applies to `critical` repos, DB migrations, multi-service contracts, or hard-to-revert changes. Adds a rollback block in the PR, expand→backfill→contract migrations, ≥4h advance notice (1 business day for migrations/multi-service), post-deploy smoke, and one owning-team review. Adds checks, not people.
- **Express** (partial release): `promote/<ticket>` from main + `cherry-pick -x`, validated by `/promote-check`, opened as a `Release (partial):` PR. For prod bugs, security fixes, approved business urgency, or a ready feature blocked by unrelated train work it doesn't depend on.

Tiers (cadence, from each repo's `release-config.yaml`): **T1** high-frequency (Mon/Wed/Fri 10:00 CT), **T2** weekly (Tue 10:00 CT), **T3** continuous (per-merge; skip the train). Windows (**T-2**): business hours 9:00–16:00 America/Mexico_City; nothing non-critical after 17:00 or Friday afternoon.

## Delegation map — what this skill owns vs. hands off

| Concern | Owner | This skill's job |
|---|---|---|
| Theme→repo audit, cross-service dependency graph, merge-wave plan | **this skill** | Produce it |
| Live release tracking ticket (Linear) | **this skill** | Create + keep synced |
| Cross-functional release announcement (Slack `#general-dev`) | **this skill** | Draft it (never send) |
| Promotion execution — merge, Express cherry-pick, `/promote-check`, per-repo order, gates | **`deploy`** (`leadsales-engineering-flows:deploy`) | Invoke per wave with ticket + repo list + lane; consume its result |
| Code-review gate (formal GitHub approve → 🟢/🟡) | **`ask-crispr`** (`leadsales-crispr:ask-crispr`) | Do not invoke directly — `deploy` gates on it |
| Rollout watch + certification (CI, image flip, replicas, invariant) | **`monitor`** (`leadsales-engineering-flows:monitor`) | Do not invoke directly — `deploy` chains it |
| Deploy-window / timing gate | **`validate-deployment-timing`** | Invoke in Phase 0/4 when recommending a promotion time |
| Post-deploy smoke spec (multi-layer, agent-executable) | **`smoke-plan`** / **`staging-e2e-smoke`** | Reference; author the FE golden-path plan (Phase 7) yourself |

Never inline what a sibling owns. If execution mechanics need changing, change `deploy`, not this skill.

## Inputs

Parse from `{{args}}`:
- **Theme keywords** — free-text tokens that define "relevant" (e.g., `onboarding smart-leadbot`, `billing`, `RET-794`).
- **Linear ticket IDs** — explicit `RET-123 INT-456` references scope the classifier precisely.
- **Repo set (optional)** — default is every repo in the working directory with a `staging → main` flow (excluding archived/legacy repos per project CLAUDE.md, `app-v2`, and infra-only repos per the framework's coverage list).
- **Target branches** — default `staging → main`. Allow `--head` / `--base` overrides.

If the user invokes the skill with no theme AND no tickets, ask a single clarifying question before starting work — don't scan the whole monorepo speculatively.

## Phase 0 — Lane & coordination routing

Decide, for the theme as a whole, **which lane each in-scope repo rides and whether this needs manual coordination at all.** Most themes resolve to "each repo's scheduled train carries it" — in which case this skill's job is audit + plan + ensure items are marked validated + track, with **no manual promotion**.

For each candidate repo:
1. Read its `release-config.yaml` (tier + criticality). **T3/continuous → drop from the train plan** (deploys on merge; note it in the audit).
2. Determine lane:
   - `critical` repo, DB migration (detectable via a `-migrate` image build or migration files in the diff), multi-service contract change, or hard-to-revert-without-flag → **Controlled**.
   - Time-sensitive theme that can't wait for the scheduled window, or a ready feature blocked by unrelated bundled work → **Express** (manual, via `deploy`).
   - Otherwise → **Release Train** (default; the bot's scheduled PR carries it).
3. If recommending a specific promotion time, invoke `Skill(leadsales-engineering-flows:validate-deployment-timing)` to check the window (T-2).

Output a one-line-per-repo routing table (repo · tier · criticality · lane · rides-bot-train? y/n) before auditing. This determines whether Phase 5 delegates to `deploy` (Express/Controlled) or is a no-op beyond marking items validated (Release Train).

## Phase 1 — Audit pending work

Dispatch **parallel agents** (one per repo group) via the Agent tool with `subagent_type: general-purpose` or `Explore`. Batch 2–3 repos per agent. Expect 6–10 parallel agents for a typical monorepo audit. Each agent runs in its repo and returns the structured report below.

### Pre-audit step: scan for the bot's auto-opened release PR (and any other main-targeting PR)

Under v2 the **common case is that a release PR already exists** — the Release Train cron (A-1) opens/updates a `staging → main` PR per tier. Before dispatching audit agents, scan each candidate repo:

```bash
gh pr list --repo <org>/<repo> --base main --state open --json number,title,headRefName,labels,createdAt,author
```

Interpret:
- **Bot release PR present** (label `release:*`, or title like `Release: staging → main`) → the audit's job is "verify the train's scope matches the theme + confirm which items are marked validated," not "author a new promotion." Skip Phase 5's manual-promotion path for that repo; still run Phases 6–9.
- **Theme-aligned Express/Controlled PR already authored** (`promote/<ticket>` head, `release:express`/`release:controlled` label, or any input ticket ID in the title) → verify its scope; skip re-authoring.
- **Multiple open theme-aligned PRs against `main`** → list them and ask which is the intended vehicle before continuing.
- **None** → proceed with the full audit and plan.

Skipping this scan produces full 9-phase plans for releases the bot has already 80% staged.

### Audit report shape (per repo, per agent)

Agents must return this structure verbatim — the orchestrator merges results mechanically.

```
## Repo: <name>
- tier / criticality: <T1|T2|T3> / <critical|standard|internal>   # from release-config.yaml
- lane: <train | controlled | express>
- staging→main commits: <N>
- diff scope: <files changed, insertions, deletions>
- tree-equal to main: <yes/no>   # `git diff --stat` empty? Overrides cherry-flag verdicts.
- main-ahead-of-staging: <N commits>   # back-sync flag (A-3 CI normally owns this)
- existing main-targeting PRs: <list of #N | title | labels | head→base | state, or "none">

### Relevant (<count>)
- <hash> | <author> | <subject> | PR #<NNNN> | tickets: <list> | verdict: <+ new | - via-cherry | - via-squash>

### Adjacent (<count>)
- <hash> | <author> | <subject> | PR #<NNNN> | verdict: <+ new | - via-cherry | - via-squash>

### Unrelated (<count>)
- <hash> | <author> | <subject> | PR #<NNNN> | verdict: <+ new | - via-cherry | - via-squash>

### Notes
- <anything operationally significant>
```

The `verdict` column is **required for every commit row** across all three buckets. If the agent can't run the checks (e.g., bash permission revoked mid-run), it must surface the failure as a structured error in Notes — not silently degrade — so the orchestrator can retry that repo before Phase 2.

### Patch-equivalence check (MANDATORY)

`git log origin/main..origin/staging` lists commits whose **SHAs** aren't in main. It does NOT account for commits that reached main with a different SHA (squash, rebase, cherry-pick) but identical patch content. Without this check, the skill proposes promoting work that already shipped.

> **v2 note:** promotions now use **merge commits, never squash** (E-1), and the back-sync CI check (A-3) reconciles `main` and `staging` continuously. As the merge-commit convention takes hold, `git cherry`'s squash-blindness fades — but mixed/legacy history means you must still run all three signals. Do not assume clean equivalence just because the repo is "on v2 now."

**Three signals, in increasing authority:**

1. **`git cherry -v origin/main origin/staging`** — line-level patch matching. Flags `-` for commits already in main. **Blind to squash/rebase/amend**: one squash bundling N staging commits into a new SHA marks all N as `+ new` even when their content is in main. A starting hypothesis, not a verdict.
2. **`git diff --stat origin/main..origin/staging`** — tree-level. **Empty stat = identical trees = no-op promotion** regardless of `git cherry`. Overrides #1.
3. **File-content spot-check** — when `git cherry` says `+` but trees are equal (or the tree diff is far smaller than the listed commits imply), confirm by reading the file on `origin/main`:

   ```bash
   gh pr diff <NNNN> --repo <org>/<repo> | grep '^+' | grep -v '^+++' | head -3
   git show origin/main:<file_path> | grep -F '<distinctive_string>'
   ```

   **Final authority.** If the distinctive content is on main, the commit is `- via-squash`.

Each agent runs all four:

```bash
git log --oneline origin/main..origin/staging          # 1. SHA-level delta
git cherry -v origin/main origin/staging               # 2. patch-level (squash-blind)
git diff --stat origin/main..origin/staging | tail -5  # 3. tree-level no-op (overrides #2 when empty)
# 4. when #2 says `+` but #3 is empty/near-empty: spot-check via gh pr diff + git show
```

**Verdict reconciliation** — tree-diff and file content win over `git cherry`:
- Tree diff empty → every commit's verdict is `- via-squash`/`- via-cherry`. No-op promotion.
- Tree diff non-empty but `git cherry` flags `+` for commits whose source PRs are visibly merged into main (`gh pr view <NNNN> --json mergedAt`) → spot-check file content before treating them as pending.

**Per-commit rule:** every `git log` commit gets a reconciled verdict — `+ new`, `- via-cherry`, or `- via-squash` — reflecting all three signals, not just `git cherry`.

### Skip cases

- **No `staging` branch** → skip silently with a note.
- **`staging` fully merged into `main`** (zero ahead) → skip silently.
- **Tree-equal** (commits ahead but `git diff --stat` empty) → skip with a "fast-forward staging from main" recommendation.
- **`main` ahead of `staging`** → the back-sync CI check (A-3) normally owns reconciliation and blocks the next train until resolved, so `main → staging` "resolve-conflicts" PRs should no longer exist. If you still see main ahead, run the **squash-merge artifact heuristic**: `git log --oneline origin/staging..origin/main` and check for prior promotion-PR subjects (`Staging -> Main // <date>`, `Release`, merge-commit titles). Those are artifacts, not back-merge debt. Only genuine hotfixes on main (`hotfix(...)`, `fix(...) — missed in #NNNN`) that A-3 hasn't reconciled are real; surface them, don't silently skip.

## Phase 2 — Classify commits

### Pre-step: read Linear ticket bodies, including `relatedTo` relations

Before classifying, fetch the Linear body for **every** input theme ticket AND every ticket in its `relatedTo` relations via `mcp__linear-server__get_issue` with `includeRelations: true`. Extract from "Scope"/"Phase"/"Services"/"Acceptance criteria":
- **Explicit services named** in the ticket body.
- **Cross-service implications** mentioned in sibling tickets (a ticket's FE PR may imply BFF scope named only in a sibling).
- **Hard endpoint dependencies** (e.g., "FE calls new `POST /…` endpoint").

Mandatory. Branch names and commit messages underspecify scope; release-thread coupling routinely lives in sibling tickets whose primary repo differs. Skipping this misses whole repos.

### Classification

- **relevant** — commit message contains theme keywords, any input ticket ID, or any `relatedTo` ticket ID from the pre-step.
- **adjacent** — same repo, shares a cross-service thread with relevant commits (same field/type name, same cross-linked ticket).
- **unrelated** — everything else.

Cross-reference the Phase 1 verdict map: any commit whose reconciled verdict starts with `-` is **already in main** — mark it a no-op (all three buckets; a relevant feature can be hotfixed forward too). Surface already-in-main relevant/adjacent commits in the plan's "Already-in-main" section so reviewers aren't confused when the diff shows code main already has.

> **v2 change:** author attribution no longer drives sign-off pings. Under P-3 + self-service validation, each author marks their own item and unconfirmed items simply drop to the next train. Still record authorship so the plan and the Phase 8 ticket name who owns which item — but do not build per-author approval chasing (that was the old Phase 6; see Phase 6 below).

## Phase 3 — Dependency graph

Detect cross-service threads automatically:
- Shared Linear ticket IDs across repos → one thread.
- Shared field/type names in adjacent repos (producer → consumer).
- WebSocket listeners paired with RabbitMQ producers in a different service.

Infer merge order: producers before consumers; additive fields before dependents; frontend consumers last. This order is what you hand `deploy` in Phase 5 — `deploy` re-derives it from the data-flow contract, so a mismatch is a signal to re-check both.

## Phase 4 — Draft release plan

**Short-circuit:** if Phase 1 found a bot/theme-aligned PR whose commits match the relevant staging commits, skip the full plan and produce a one-page verification note: PR URL + state, diff vs. relevant staging commits (confirm no drift), backend-dependency status, single-PR rollback path. Then run Phase 6 → Phase 7 (still required if a frontend repo is in scope) → Phase 8. Single-PR scope ≠ single-flow risk.

### Promotion strategy fork (present BOTH paths whenever bundled work exists)

When the staging→main delta contains relevant commits AND unrelated bundled work (different authors/themes), present both paths **upfront**, not after pushback:

| Path | Scope | Lane | Coordination | When |
|---|---|---|---|---|
| **A. Full scheduled train** | Everything in `staging..main` for every in-scope repo | Release Train (bot PR) | Lowest — the train carries it on schedule; unconfirmed items drop (P-3) | Bundled work is genuinely ready and rides the same window. The v2 default. |
| **B. Theme-scoped Express** | Only the relevant commits across the minimum repo set for the thread | Express (`deploy`) | Low — one theme owner | Theme is time-sensitive, or bundled work has its own timing. Delegates to `deploy`. |

Because P-3 means unconfirmed items no longer *block* the train, Path A is cheaper than it was under the old skill (no n-author sign-off latency). Recommend Path B only when the theme genuinely can't wait for the window. Present both with explicit repo lists; ask which before Phase 5.

**Standard plan sections:**

1. **Overview** — workstreams + incidental bundled work
2. **Routing table** — repo · tier · criticality · lane · rides-bot-train? (from Phase 0)
3. **Pull Requests** — table: service, PR URL (bot or existing), scope
4. **Cross-service dependency threads**
5. **Pre-release checklist** — only items **non-default and unique to this train** (Langfuse label promotion, feature-flag flips, theme-specific backfills, Controlled-lane advance notice + rollback block). Do NOT include routine hygiene the CI/bot already enforces (back-sync, tag baselines, generic monitoring). If you can't say why an item is unique to this train, omit it.
6. **Merge order** — waves with reasoning (the order handed to `deploy`)
7. **Risk areas** — table: risk, service, mitigation
8. **Already-in-main commits** — no-ops from Phase 2
9. **Rollback** — per the Rollback section below (flag off → ArgoCD revert to the previous revision); reverse of merge order; FE escape hatch called out when a frontend repo is in the set
10. **Observability** — metrics to watch (delegated to `monitor` at execution; list the invariants here)
11. **Open questions**
12. **Post-release** — observation window, ticket closure, compound-knowledge entries
13. **Phase 9 trigger** — one line: "When all PRs merge + rollout is monitor-certified, run `/release-coordinator` again for Phase 9 (announcement)." Opt-in and merge-gated, so it's forgotten without this hook.

### Scope-confirmation gate (before Phase 5)

Before any execution is delegated, present the proposed scope as a final list — repo, wave, lane, expected PR — and require explicit user approval. Earlier approval on the plan is NOT approval to execute; users frequently trim after seeing the full audit. If they trim, regenerate the affected sections (waves, risk table) first.

## Phase 5 — Execute (delegate; do not run git yourself)

**Precondition:** the scope-confirmation gate has explicit approval.

Behavior depends on the lane routing from Phase 0:

- **Release Train (default):** there is nothing to manually promote. The bot's scheduled PR carries the work; the Train Conductor merges it. This skill's execution role is only to **ensure each in-scope item is marked validated in staging** on the bot PR (ping the owner if not — the bot also auto-pings at 48h) and to record the train window. Do not open PRs or merge. Proceed to Phase 6.

- **Express / Controlled:** hand execution to the **`deploy`** skill — one invocation per wave, in dependency order:

  ```
  Skill(leadsales-engineering-flows:deploy) — args: "<primary-ticket> prod <wave-repo-list> <express|controlled>"
  ```

  `deploy` owns everything the old skill did by hand: ground-truthing what needs promoting vs. `origin/main`, the `promote/<ticket>` branch + `cherry-pick -x` + worktree mechanics, `/promote-check`, the `Release (partial):` PR format, the CRisPR gate (`ask-crispr` → formal GitHub approve), the operator's explicit go, and the per-repo merge→`monitor` sequence. **Hold each downstream wave until `deploy` reports the upstream wave merged and `monitor`-certified** — a hard endpoint dependency (FE calls a new BFF endpoint) fails if order inverts.

  For **Controlled** lanes, before invoking `deploy`, confirm the plan carries the lane's required artifacts (rollback block, expand→backfill→contract migration steps, ≥4h/1-day advance notice posted, post-deploy smoke checklist). `deploy`/`lanes.md` enforce them, but a missing rollback block should surface here (P-5) rather than bounce mid-execution.

This skill never runs `git cherry-pick`, `gh pr create`, `gh pr merge`, or `kubectl`. If `deploy` is not installed, say so and stop — do not reimplement its mechanics inline.

## Phase 6 — Validation coordination (collapsed)

v2 replaces per-author sign-off with **self-service validation** (P-3):
- Confirm each in-scope author has marked their item "validated in staging" on the release PR.
- For items not yet marked, note the owner (the bot auto-pings at 48h; you may surface the list to the user). **Unconfirmed items drop to the next train — they never hold the release.**
- Draft nothing to individual authors for approval. The old "consolidated sign-off message per unrelated author" is removed: unrelated `+ new` work either rides the same train (its author marks it, or it drops) or is deliberately left behind in a Path B Express scope.

If a `critical`/Controlled repo is in scope, confirm the single owning-team review happened (via `ask-crispr`'s formal approve, surfaced by `deploy`) — not additional sign-offs.

## Phase 7 — Frontend production test plan

**Required when any frontend repo is in the promotion set** — including the Phase 4 short-circuit path. Phase 8 embeds this in the Linear ticket; skipping it leaves the ticket without a production test plan.

Produce a plan organized by:
1. Golden paths per user-facing feature changed — one per relevant ticket, from the ticket description + PR diff.
2. Edge cases matching any Playwright specs added in the release.
3. **Automated test gaps** — read each PR body's test-results / AC-coverage matrix; surface ACs marked untested, intentionally gapped, or structurally-only verified. Prioritize these — no automated net covers them.
4. Observability targets (metrics, not click-tests) — these become `monitor`'s domain invariants at execution.
5. Test-environment prerequisites (workspace setup, feature-flag state, seed data).

For a deeper, agent-executable multi-layer smoke spec, hand off to `smoke-plan` / `staging-e2e-smoke` rather than expanding this section. If no frontend repo is in scope, skip and note "no frontend in scope" in the Phase 8 ticket.

## Phase 8 — Open Linear tracking ticket

1. Pick the team by **Linear ticket prefix frequency** across the release (12 RET-* → Retention). Resolve the team **ID** via `mcp__linear-server__list_teams`; pass the ID, not the name.
2. Search a matching project via `mcp__linear-server__list_projects` with theme keywords; resolve and pass the project **ID**.
3. Create via `mcp__linear-server__save_issue`:
   - `team`: team **ID**; `project`: project **ID** if a strong match (else omit — name resolution can match a same-named project on another team and fail with `Project not in same team as issue`).
   - Assignee = current user (`"me"` / their email) unless told otherwise.
   - Priority 2 (High) by default.
   - Description = the Phase 4 plan + Phase 7 test plan.
4. Return the ticket URL and identifier.

### Keep the ticket synced as milestones land (MANDATORY)

Ticket creation is the START of Phase 8. The tracking ticket is **live state**. After each milestone, update via `save_issue` with `id` set to the tracking ticket — do NOT batch to the end.

| Milestone | Update |
|---|---|
| Release PR identified / opened | Tick "Promotion PR" + paste URL + lane |
| Item marked validated | Note which items are validated vs. still pending |
| PR merged | Tick "merged to main" + **merge commit SHA** (v2: a real merge commit, not a squash) + timestamp + who merged (Conductor for train) |
| Rollout monitor-certified | Tick "rollout certified" + image tag + pod-ready count + the invariant `monitor` checked |
| Post-deploy verification | Add a subsection with Loki counts, distinct chat/workspace counts, error sanity check, user-visible-behavior verification |
| Slack draft saved | Add a "Release announcement" line with `draft_id` + "pending user to post" |
| Status transitions | In Progress on first action; In Review during verification; Done when announcement posted + observation window closes |

**Why mandatory:** the ticket is what a stakeholder (or future-you) reads to gauge release health. If it reflects only creation state, it's misleading. Treat each `save_issue` call like a `git commit` — small, frequent, immediately after the action. Never "I'll update it at the end."

## Phase 9 — Release announcement (post-deploy, opt-in)

Runs only after the user confirms the release actually shipped. Never speculative — a draft before merge creates "phantom release" confusion. (This is the polished, cross-functional `#general-dev` note — distinct from the bot's terse per-train Slack line.)

### Guard clause (run first)

Verify every PR in the release is `MERGED`:

```
gh pr view <number> --repo <org>/<repo> --json state,mergedAt
```

If any is OPEN, surface the list and stop: "X PRs haven't merged yet — drafting would be premature." No continue without explicit override.

Also verify out-of-band steps that gate user-visible behavior:
- Langfuse `production` label promotions (prompt-driven services).
- Feature-flag flips.
- **Rollout actually rolled.** Merge triggers CI build → gitops tag bump → ArgoCD sync → pods roll; "merged" ≠ "deployed". The `monitor` skill certifies this at execution — consume its verdict rather than re-polling. If you must confirm directly: `kubectl --context Leadsales-Prod get deploy <svc> -n prod -o jsonpath='{.spec.template.spec.containers[0].image}'` shows the merge-SHA tag and `readyReplicas == replicas`. (workspace-service builds several images; its CI can run ~15–20 min.)

Pending items go in the draft's pre-publish checks, not emitted as shipped.

### Inputs

- **Target channel** (required) — ID or URL. Default release channel: `#general-dev` (`C03NLKZJPHA`).
- **Audience type** (optional; infer from channel): `internal-dev`, `customer-beta`, `marketing`.
- **Release date** (default: today).

> Channel note: Framework v2 routes *process/framework* questions to `#tech-product-internal`. That is NOT the release-note channel — the polished release announcement still goes to `#general-dev` unless the user says otherwise.

### Known channel format — `#general-dev` (C03NLKZJPHA)

Match this unless recent messages show a different convention.

```
:rocket: Nuevo Release — <theme name> <!channel>

Hola Leadsalers :wave:, les comparto el resumen del release que liberamos hoy a producción. <one-paragraph context in user terms> :sparkles:

-------------------------
:sparkles: <N>. Feature: <user-visible benefit> (<TICKET-ID>)

Antes, <prior behavior in user terms>.

• Ahora: <new behavior in user terms>.

-------------------------
:wrench: <N>. Fix: <user-visible benefit> (<TICKET-ID>)

Antes, <prior behavior>.

• Ahora: <new behavior>.

-------------------------
:bar_chart: Impacto

:white_check_mark: <impact bullet 1>
:white_check_mark: <impact bullet 2>
:white_check_mark: <impact bullet 3>

-------------------------
:date: Fecha: <DD de Mes>
:earth_americas: Servicios: <repo-list>
:memo: PRs incluidos:
• <repo>: <#NNNN-link>
• <repo>: <#NNNN-link>

:package: Linear: <RET-XXXX|release-tracking-link> (release tracking) — <RET-YYYY>, <RET-ZZZZ>

CC. <!subteam^S03TW7FLMD0> <@U06RTJMQN2K|Sam> <@U08DP9N4U58|Fanny> <@U09BJCZ9F8F|Damián> <@U0ABPBCUDTM|Ivan> <@U090EJ4F2LB|Mikee Ramirez> <@U016BFD8DS6|Roby>
```

Rules:
- `:sparkles:` for features, `:wrench:` for fixes. Number sequentially across both.
- Every Antes/Ahora pair in **user-visible terms** — no service names, error class names, or internal jargon. "le aparecía un error de límite excedido sin que hubiera hecho nada mal" beats "429 with TriggerLimitExceededError".
- The CC block is the standard Lead Agent / Smart Leadbot cast; edit by theme ownership, but the engineering subteam handle (`S03TW7FLMD0`) is the default invariant. Verify each `<@USER_ID>` is still active (`slack_search_users` resolves drift).
- Slack mrkdwn: single `*bold*`, links `<url|display>`, mentions `<@USER_ID>` / `<!subteam^ID>`. Never `**bold**` or `[text](url)`.

### Channel name ≠ audience

Despite the name, `#general-dev` is **cross-functional** — CS, Sales, leadership read it. Use the business-friendly tone above, NOT engineering-internal tone. Do not dump `TriggerLimitExceededError`, `chatFinder`, Langfuse versions, or pod/service names.

### Steps

1. **Verify channel format unchanged** — `slack_read_channel` with `limit: 10–15`; adapt the template if the convention evolved.
2. **Invoke brand guidelines** — `Skill(leadsales-frontend-design:leadsales-brand-guidelines)`: "tú"/"usuarias", benefit-first, concrete examples, no "IA mágica", no "chatbot" for Leadbot/Lead Agent. For mrkdwn specifics, `Skill(slack:slack-messaging)`.
3. **Classify by user-visibility:** customer-visible → lead with benefit; internal reliability fix → describe the user-perceived behavior, not implementation; out-of-scope for the audience → omit.
4. **Compose the draft** matching the format. Group related tickets under one numbered item when they share user-visible behavior.

   **Designed primary behavior, NOT observed-in-sample behavior:** derive the *Ahora* copy from the PR body's "what changed" + AC matrix, NOT from whichever branch dominates current prod traffic in the verification window. If a Loki query shows 95/95 recent events hit a fallback branch, that's a sampling artifact, not the headline. Describe what the user sees when the PR's primary path fires; demote fallback to a tail clause. (RET-1081, 2026-05-20: a draft was wrongly framed around the no-session fallback because 95/95 traffic hit it; the real headline was the contextual-greeting reply.)
5. **Save as draft** via `slack_send_message_draft` — **never send directly.** On `draft_already_exists`, inform the user and stop.
6. **Surface pre-publish checks:** PRs merged ✅; Langfuse labels promoted/pending; any unresolved CC user IDs; date used.

### Audience tone variants

- **developers-to-rest-of-company** (`#general-dev`): may reference ticket IDs, service names, metrics; match the team template. ("developers" is the SENDER, not the audience.)
- **customer-beta** (`#lead-agent-feedback`, email): benefit-first, no ticket IDs/service names/metrics; "qué puedes hacer ahora."
- **marketing**: omit bug fixes; new capabilities as customer value; brand guidelines strict.

### Draft editing — there is no update tool

`slack_send_message_draft` only creates. There is no update/edit; a second call for the same channel returns `draft_already_exists`. So:
1. Present the full draft text for approval **before** the first `slack_send_message_draft` call — one chat approval is cheaper than two draft-clear round-trips.
2. For a correction after creation, present only the changed lines, then ask the user to clear the draft in Slack before recreating.
3. On "draft cleared"/"recreate," create in a single call — don't re-prompt if the corrected text was already approved.

(RET-1142, 2026-05-20: the draft was recreated 3× — each requiring a manual clear. Present text first.)

## Rollback

Follow the method the `deploy` skill defines — the installed plugin skills are the ground truth for execution. Document the plan's rollback in Phase 4 and the Phase 8 ticket; execution is `deploy`/ops's job, not this skill's.

1. **Flag off** if the change is behind a feature flag — the fastest rollback is deploying nothing.
2. **ArgoCD → roll the service back to the previous revision** (its prior deployed image tag). This is the rollback of record. Do **not** `git revert` the gitops bump, and do **not** manually back-merge `main → staging` — a CI check reconciles the two branches automatically.
3. **Migrations** following expand→backfill→contract are reversible at the app layer anytime; the destructive `contract` runs only when no deployed version depends on the removed state.

Always document rollback in the plan as the **reverse of merge order**, with the frontend-revert escape hatch called out when a frontend repo is in the set.

## Key constraints

- **Linear, not Jira** — links point to `linear.app/leadsales/issue/<ID>`. Never `leadsales.atlassian.net`.
- **Parallel whenever possible** — repo audits, PR scans, template reads parallelize cleanly.
- **Confirm destructive or visible actions** — delegating execution to `deploy`, Linear ticket creation, and drafting messages all affect shared state. Present the plan first; act after approval.
- **The playbook is the SSOT** — when this skill and the `leadsales-engineering-playbook` disagree on a rule, the playbook wins. This skill orchestrates; it does not define the norm.
- **MCP server name dependency** — assumes the Linear MCP is registered as `linear-server`. If registered otherwise (e.g., `linear`), every Phase 8 call fails; verify the registration or update `allowed-tools`.
- **Plugin dependency** — Phase 5 requires `leadsales-engineering-flows:deploy` (and transitively `monitor`, `leadsales-crispr:ask-crispr`). If absent, plan-only; do not reimplement execution.

## What this skill does NOT do

- Execute promotions — merge, Express cherry-pick, `/promote-check`, per-repo order (that's **`deploy`**).
- Watch or certify rollouts (that's **`monitor`**).
- Review code / gate on approval (that's **`ask-crispr`**).
- Enforce deploy windows (that's **`validate-deployment-timing`**).
- Define per-repo lane rules (those live in `deploy/references/lanes.md` and the playbook).
- Merge PRs, deploy to production, or modify Langfuse labels / feature flags / external config (surface as checklist items).
- Send Slack messages directly (drafts only; user posts).
- Author automated tests or changelog entries.

## Worked example

Reference run: Leadsales onboarding + Smart Leadbot release (2026-04-16), re-cast for v2.

- Theme: `onboarding smart-leadbot`
- Phase 0 routing: 7 relevant repos; 6 on Release Train (standard), whatsapp-business-service Controlled (critical). No T3 in scope.
- Audit scanned 18 repos → 7 relevant (front-leadsales, chatbot-service, leads-ai-service, bff-web, workspace-service, whatsapp-business-service, websocket)
- Cross-service threads: RET-794 (agentName, 4 services), RET-796/858 (onboarding completion, 3 services), RET-844 (business URLs, 2 services)
- 4 waves: foundations → core agent → API surface → frontend
- Execution: Path A (scheduled train) for the 6 standard repos — items marked validated, Conductor merges; `deploy` invoked only for the whatsapp-business-service Controlled promotion, which chained `ask-crispr` + `monitor`.
- 4 unrelated front-leadsales commits detected as already-in-main via the verdict map — no sign-off chasing (v2).
- Linear tracking ticket: RET-859, Retention team, Smart Leadbot project, kept synced across merge/rollout/verification.
- Phase 9: `#general-dev` draft, Lead Agent beta scope, reliability fixes phrased as user-visible behavior ("no depende de esa llamada externa"), not implementation.

## Error handling

- `git fetch` fails for a repo → proceed with local refs, note "stale local state" in the plan.
- No `staging` branch → skip, note in the audit summary.
- Linear creation fails with `Project not in same team as issue` → you passed a name, not an ID; retry with the explicit project ID, then with team-only if it persists.
- An audit agent loses bash permission mid-run → it surfaces a structured error in Notes (no silent degrade); orchestrator retries that repo before Phase 2.
- `deploy` reports a blocked repo (cherry-pick conflict, `/promote-check` fail) → hold that wave, surface to the user, do not work around it here — it's `deploy`'s domain.
- No theme AND no tickets → ask one clarifying question before dispatching agents.
