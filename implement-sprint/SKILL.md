---
name: implement-sprint
description: Autonomously implement a sprint's task packets (`/implement-sprint`, optionally `/implement-sprint 15`). Walks every not-Done packet in the latest docs/todos/sprint N/, gives each a build agent and a fresh verify agent in an isolated worktree (full toolchain + every manual-QA row + an opus mockup review), merges green packets to the branch HEAD is on (dev or master), paces lanes against the session usage window, never pushes, and ends with an operator hand-off Artifact.
---

> **Full summary** (moved out of the frontmatter description on 2026-10-13 to shrink the per-session skill list; the description above is only the trigger. Where it says "one worktree agent", §2b now splits each packet into a build agent and a fresh verify agent):
>
> Autonomously implement an entire sprint's task packets via isolated git-worktree agents, merging each green packet back to the branch HEAD is on (`dev` or `master`, not always `master`). Invoke via `/implement-sprint` (optionally `/implement-sprint 15` to pin a sprint). Picks the latest `docs/todos/sprint N/` by default, walks every `claude-task--NNN--*.md` in order, SKIPS any packet already marked Done without re-verifying, and for the rest spawns one worktree agent that verifies-if-already-done → implements → drives the full toolchain + every BE/FE/FE-V/CHROME manual-QA case green (including a scored, style-only mockup-comparison review by a fresh opus subagent, max 3 review→fix passes) → flips Status to Done. The orchestrator then merges that worktree back to the integration branch and moves on; if HEAD is on neither `dev` nor `master`, it stops and tells the operator. Independent packets may run as parallel lanes, but the lane count is capped by the SESSION usage window as well as by dependencies — it takes a usage baseline before dispatching, re-reads it every 2-3 merges, and throttles by checkpointing lanes rather than letting the window hit 100% and drop them all. Serialises every test-suite run through one box-wide `flock`. Never pushes (operator reserves pushes); never touches foreign worktrees/changes from parallel agents. Ends by publishing an operator hand-off Artifact — a checklist of every item only the operator can do (push, operator-only blockers, real LIVE failures, below-bar screens) — and puts its link in the final message and the Slack close-out. Codex mode: when Codex CLI is installed, logged in, and its ChatGPT usage gauge shows at least 10% left, each packet's verify-first + implement + green gate goes to Codex (model gpt-6-astra, separate ChatGPT Pro usage pool; the gauge is re-read before every Codex dispatch and below 10% Codex gets no more work) while Claude keeps the orchestrator, a verify lane, CHROME/FE-V QA and the Done flip; when Codex is not available the run is all-Claude as before.


# implement-sprint — autonomous per-packet sprint executor

You are the **orchestrator** for shipping a whole sprint. You do not write the
feature code yourself — you enumerate the sprint's packets, decide per packet
whether work is even needed, dispatch one **isolated git-worktree agent** per
packet that does the implementation + the entire QA gate, then **merge each
green packet into the integration branch** — the branch HEAD is on, `dev` or
`master`, **not always `master`** (§1a) — before moving to the next. Numeric
order, with independent packets allowed to run as parallel lanes only within
the dependency AND session-budget limits (§0, §2a).

This skill exists because the repo has a hard **Stop hook**
(`.claude/hooks/qa-test-gate.sh`) that blocks stopping while any of the
packet's §12b manual-QA cases are left un-run. The hook reads the packet's
§12b **Status column on disk** (not the chat), and — after the s14t29
post-mortem — it distinguishes **LIVE rows** (steps that hit a real
round-trip: `curl` / `psql` / `php artisan migrate|tinker` / Playwright /
`/horizon` / `FB GET` / a real platform call) from **SHAPE rows** (payload
structure only). A LIVE row is satisfied **only by a real run** — a green
Pest with a mocked SDK / `FacebookCallExecutor` does **not** count, because it
never calls the platform (that is precisely how s14t29's `asset_feed_spec` →
FB `(#3)` shipped green and reached a customer). The whole BE + FE + CHROME
gate is the agent's responsibility — not the operator's, not a follow-up.

---

## 0. Operating rules (read these first — they override convenience)

- **Never `git push`.** The operator reserves all pushes (memory:
  `never-push`). You commit and merge to the local **integration branch** (the
  `dev` or `master` branch HEAD is on — §1a) only, and report SHAs.
- **Never touch foreign work.** Other Claude sessions run parallel worktree
  agents (`.claude/worktrees/agent-*`, often `locked`). Do not read, rebase,
  merge, or `git worktree remove` any worktree you didn't create. When merging,
  only your packet's own files move. If `git status` on the integration branch
  shows changes you didn't make, leave them — they belong to another agent or
  the operator.
- **Numeric order; lanes are bounded by TWO limits, not one.** Walk packets
  `001`, `002`, … in order. Genuinely independent packets MAY run as **parallel
  lanes** (one worktree agent each), but the lane count is
  `min(dependency-allowed, budget-allowed)` — see §2a. A packet that builds on
  an earlier one waits for that one's merge; serialising dependents keeps the
  merge to the integration branch clean. **Never let the lane count be decided
  by "how many packets happen to be independent" alone** — that is how the
  sprint-21 run reached 8 concurrent opus lanes and came within ~1 hour of
  hanging its own session window (§1c, §2d).
- **The shared test plane is serialised, always (§2e).** Two
  `pest --parallel` runs on this box land on the same per-worker databases and
  emit phantom reds for both lanes (memory: `concurrent-pest-runs-collide`).
  Every suite run — yours and the agents' — goes through one box-wide `flock`.
- **Watch the session usage window on every run.** Take a baseline before you
  dispatch anything (§1c) and re-read it every 2–3 merges (§2c). Hitting 100%
  does not merely slow the run down — it **drops every in-flight request at
  once**, including lanes mid-gate with uncommitted work. Pacing is not token
  thrift (memory: `pace-the-session-budget`, `quality-over-tokens`); tokens are
  cheap and the operator does not count them.
- **Verify the clock before reasoning about any deadline.**
  `TZ=Asia/Kolkata date` costs nothing, and your internal sense of wall-clock
  time drifts — sprint 21's orchestrator was ~3 hours out and planned a throttle
  against the wrong remaining-time figure. Re-read it **whenever a plan depends
  on "how long until X"**, not once at the start.
- **Skip Done packets with zero verification.** If a packet's `**Status:**` line
  reads `Done` / `Complete` / `Shipped` / `Merged`, log it and move on. Do not
  re-open, re-verify, or re-run its tests. (This is the operator's explicit
  rule: trust the Done marker.)
- **Verify-before-build for everything else.** A `Draft`/`In Progress` packet
  may already be implemented (its §12b matrix may already cite green tests).
  The agent's *first* substantive job is to check whether the change is already
  present and passing — if so, it flips Status to Done and returns "already
  done" without editing code.
- **Slack only at sprint close or on a hard blocker** (memory:
  `sprint-after-sprint`). Don't ping between packets.
- **Keep a running operator-only list for the whole run.** Every time something
  turns up that only the operator can do — a lane's named operator-only blocker,
  a real LIVE failure you refused to merge, a screen merged below the visual bar,
  an AC you flagged back — write it down *then*, with its packet and row. Do not
  rebuild the list from memory at close-out; that is how items get dropped. It
  becomes the hand-off Artifact in §3.

---

## 1. Resolve the integration branch, the sprint, and enumerate packets

### 1a. Resolve the integration branch (do this FIRST, before any dispatch)

Every green packet merges back into **whatever branch HEAD is on** — `dev` or
`master`, **not always `master`**. Capture it once and thread it through the
whole run (the agents' rebase base, the merge target, the post-merge gate, and
close-out):

```bash
BASE_BRANCH="$(git rev-parse --abbrev-ref HEAD)"
echo "integration branch = $BASE_BRANCH"
```

- `BASE_BRANCH` is `dev` or `master` → that **is** the integration branch. Stay
  checked out on it for the entire run; every `git merge --no-ff <agent-branch>`
  (§2c) lands here, and every agent rebases onto it (§2b STEP 1).
- `BASE_BRANCH` is **anything else** — a feature branch, or detached `HEAD`
  (the command prints `HEAD`) → **STOP. Do not enumerate, do not dispatch any
  agent.** Tell the operator verbatim:
  > implement-sprint expects HEAD on `dev` or `master` so it knows where to
  > merge each green packet — but HEAD is on `<BASE_BRANCH>`. Check out the
  > branch you want this sprint merged into (`git checkout dev` or
  > `git checkout master`), then re-run `/implement-sprint`.

  This is a hard gate: silently picking a branch would land a sprint's worth of
  commits in the wrong place.

### 1b. Resolve the sprint and enumerate packets

```bash
# Pin via arg ("/implement-sprint 15") or default to the highest-numbered sprint.
ls -1 docs/todos/ | grep -E '^sprint [0-9]+$' | sort -t' ' -k2 -n | tail -1
ls -1 "docs/todos/sprint N/" | grep -E '^claude-task--[0-9]+--.*\.md$' | sort
```

Build the ordered worklist. For each packet, read its `**Status:**` line:

```bash
grep -m1 -oE '\*\*Status:\*\*[^|]*' "docs/todos/sprint N/claude-task--NNN--*.md"
```

- `Done`/`Complete`/`Shipped`/`Merged` → **SKIP** (record, no verification).
- anything else → **process** (§2).

Print the plan (packet → action) before starting so the operator can see the
shape. Use TaskCreate to track one task per processed packet if helpful.

### 1c. Take the usage baseline (do this BEFORE dispatching anything)

You cannot compute a burn rate later without a reading from now. Take one here,
and record `used` + `time_to_reset` in your plan output.

**Read the SESSION gauge, not the weekly one.** `claude.ai/settings/usage`
shows two numbers and the wrong one is the more obvious one:

- **Current session — N% used, resets in H hr M min** ← **this is the one that
  hangs you.** Every hang-avoidance decision uses this line.
- **Weekly limits · All models — N% used, resets \<day\> \<time\>** ← a
  different, slower gauge. Read it only to answer the *opposite* question:
  is there unspent weekly budget about to expire, in which case the correct
  move is to widen, not to throttle (memory: `pace-the-session-budget`).

Getting this wrong under-corrects by ~2x. On the sprint-21 run the operator
quoted **51%** (the weekly line), the orchestrator throttled against it and
computed a needed cut of ~0.5x. The session line actually read **67% with
2h44m left**, needing **~0.32x**. The throttle would still have hung the run.

**Take a SCREENSHOT — the numbers are not in the DOM.** `get_page_text` returns
nothing for these values. A step that says "check usage" without saying
"screenshot" silently produces no reading at all.

```
Chrome → https://claude.ai/settings/usage → computer{action:"screenshot"}
```

**The arithmetic. Do it explicitly, every time — never eyeball the percentage.**

```
elapsed = window_length - time_to_reset     # window_length is 5h
rate    = used / elapsed                    # %/hour, your actual burn
needed  = (target - used) / time_to_reset   # target = 90..95
scale   = needed / rate                     # multiply CONCURRENCY by this
time_to_100 = (100 - used) / rate           # hours until the run hangs
```

Worked example, from the sprint-21 reading:

```
used 67%, resets in 2h44m (2.73h), window 5h
elapsed     = 5 - 2.73         = 2.27h
rate        = 67 / 2.27        = 29.5 %/h
needed      = (93 - 67) / 2.73 =  9.5 %/h
scale       = 9.5 / 29.5       = 0.32       -> cut 8 lanes to ~3
time_to_100 = (100 - 67)/29.5  = 1.1h       <- the hang, and when
```

**Always compute `time_to_100`.** It turns an abstract percentage into a
deadline, and it is the number that makes the decision obvious. Report it in
your plan output alongside the baseline.

**A window reset is a place to START work, not to stop.** Work already running
when the window resets costs the dying window almost nothing and lands in the
fresh one already moving. So the right answer to "40 minutes left and 85% used"
is **launch the longest-running lanes now**, not coast. The only thing that must
not start late is work *you* have to finish inline — a merge sequence, a
post-merge gate, a fix you apply yourself.

**Codex gate — check it here, before any dispatch.** Run the three commands
in §2g (install, login, usage gauge). All pass → Codex mode is ON for this run;
say so in your first status line, with the Codex `remaining=` reading next to
the Claude baseline. Any fails → Codex mode is OFF and the run is the normal
Claude flow (§2a/§2b). Do not stop and do not ask. The usage gauge is re-read
before every Codex dispatch (§2g), so Codex mode can switch OFF mid-run.

---

## 2. Per-packet loop

For each packet to process, in order:

### 2a. Pick the model, and pick the LANE COUNT
**Sonnet is the default; opus is the exception you name.** The operator's
settings make `sonnet` the default subagent model (`CLAUDE_CODE_SUBAGENT_MODEL`),
because a token-spend audit (2026-10-13) found 92% of spawns ran on opus,
including search-only Explore agents and forks. Pass `model` explicitly on every
spawn anyway, so the choice is visible in the transcript. Per memory
`model-choice-per-packet`:
- **sonnet** (default) for thin/derivative packets (report adapters, DB models,
  simple controllers, copy/disclosure/text polish), for every verify agent of a
  non-opus packet (§2b), and for any search / Explore / grep helper a lane spawns.
- **opus** for SDK wiring, crypto/KVM, OAuth, multi-step front-end,
  sync/distribution mapper logic, anything cross-domain — **and any packet that
  builds a screen against a mockup.** The §STEP 6b reviewer is always opus.

> **Mockup-parity work is NOT thin, and this list used to say it was.** It reads
> like typing CSS; it is a cascade, token-resolution and layout problem, and
> every one of its failure modes is silent (§2b, "the mockup stylesheet trap").
> In sprint 21 the ADR-0020 screens were built to their mockups by lanes that
> reported every FE row green, and three of the five then needed a style-only
> fix pass — unstyled class names, an undefined palette painting Tailwind
> indigo, a child not inheriting its parent's scoped chrome. Nothing errored,
> no test failed. Send these to opus and give them `FE-V*` rows (§STEP 6). The
> reviewer in §STEP 6b is **always opus regardless of the lane's model** — it is
> a judgment call about what a screen looks like, and a cheap rater is the one
> thing in this loop that cannot be corrected later. Budget up to 3 reviewer
> calls per screen when you pick the lane count.
Read the packet's §2 Objective + §9 file list to judge.

**Concurrency is a budget decision, not only a dependency one.** How many
packets are independent tells you the *ceiling*. What you may actually run is:

```
lanes = min( dependency-independent packets , current_lanes * scale )
```

with `scale` from §1c. Dispatching to the dependency ceiling because the packets
happen not to overlap is exactly the sprint-21 failure: 8 opus lanes burning
29.5 %/h against a 5-hour window, i.e. 100% reached roughly an hour before the
reset — which drops every lane at once, mid-gate, with uncommitted work. Opus
lanes cost far more per hour than sonnet ones, so a wave's model mix is part of
this number too.

**In Codex mode (§2g) this budget caps only the Claude verify lanes.** Codex
lanes spend a separate usage pool; their cap is the shared test mutex (§2e) and
box RAM.

### 2b. Dispatch the worktree agent
**Codex mode ON (§1c)? Dispatch per §2g instead** — it reuses STEP 1–5 of the
brief below. Codex mode OFF → as follows.

**Two fresh agents per packet, one per phase — never one long lane.** Every API
call re-sends the lane's whole context, so a lane's cost grows with the square
of its length; the 2026-10-13 audit found single lanes running 700 calls at
500k–900k context. Split the brief below at STEP 5:

1. **Build agent** — `isolation: "worktree"`, model from 2a. Brief = STEP 1–5
   below, plus: commit on the worktree branch, do **not** flip Status, and end
   the report with the worktree path, the branch, the commit SHA, files
   changed, commands run with pass/fail counts, and anything left undone.
2. **Verify agent** — spawned fresh after the build agent returns, **no**
   `isolation` (it works in the build agent's worktree: put the literal path
   and branch in its brief), model from 2a (sonnet unless the packet is
   opus-class). Brief = STEP 2 (read the contract) + STEP 6, 6b and 7 below,
   plus: read `git diff <BASE_BRANCH>...` and check every §7 AC and §9
   behaviour against it; re-run the §12a targeted tests through the mutex
   (§2e); **never trust the build report** — re-run, do not re-quote. Small gaps
   → fix them in place and re-run STEP 5 for what you touched. Big gaps → stop
   and report them; the orchestrator sends a second build agent with the written
   gap list (max 2 round trips, then one opus agent takes the whole packet).
   Only the verify agent flips Status to Done.

The two never run on the same worktree at the same time. This is the same split
§2g uses for Codex, with a Claude build agent in Codex's place. Each agent's
prompt MUST contain the literal packet path and its share of these
instructions (adapt only the packet-specific bits).

**Two things you must put in the brief yourself, per packet, before you send it:**

- **The repo traps that touch THIS packet's surface.** Lanes do not inherit your
  memory. In sprint 21 a lane burned a whole browser run rediscovering that
  **the campaign wizard draft is a per-user singleton** — already recorded in
  memory — because its packet was not obviously "a wizard packet" and nobody
  handed it over. The cheap version: grep the memory directory for the surfaces
  the packet names (wizard, Horizon, KVM, cursor pagination, Inertia, Playwright,
  PG2, Redis, deptrac …) and paste the matching one-liners into the brief. Do
  not stop at the generic traps. A trap that costs one lane a run costs the
  whole wave a mutex queue (§2e).
- **The mockup stylesheet trap, whenever the packet builds a screen from a
  mockup.** A standalone mockup carries **its own stylesheet, which the app does
  not load**. A lane that ports the mockup's markup inherits class names with no
  rules and CSS variables with no definitions, and *neither errors*: an
  undefined class leaves the template looking complete, and
  `var(--p-700, #4338ca)` silently paints the fallback — so the more carefully
  the author wrote the token, the more convincingly the screen renders the wrong
  brand. Put these four facts in the brief, with the repo's own paths:
  - where the app defines its tokens, **and at what selector** (a palette
    defined under a page-shell class is undefined on every other page);
  - the in-app equivalent of each chrome class the mockup uses, or that there
    is none and the component must declare its own;
  - **a child component does not inherit a parent's `<style scoped>`** — scoped
    CSS compiles to `[data-v-<parent>]` and a child's elements carry only the
    *child's* scope id, the child's root element being the single exception;
  - **write `var(--token)` with no hex fallback**, so a missing token fails
    visibly instead of quietly rendering another palette.
- **The test baseline as a fact about right now, never as a standing licence.**
  Write *"the baseline is N failures right now: <names>"* — never *"ignore
  X and Y"*. **A stale "expect N failures" instruction is worse than the failures
  themselves.** In sprint 21 four lanes were told to ignore 2 known-red tests;
  the cause then merged and the baseline returned to 0, at which point that
  instruction would have licensed a lane to wave through two *real* failures.
  **Whenever the baseline changes, re-broadcast it to every lane still running,
  immediately** — do not save it for the next dispatch.

> **STEP 1 — rebase onto the integration branch (`<BASE_BRANCH>`).** You are in
> a fresh worktree that may lag the integration branch (memory:
> `worktree-stale-base`) — the orchestrator substitutes the literal branch name
> (`dev` or `master`) for `<BASE_BRANCH>` below. `git fetch` is unnecessary
> (local), but run `git rebase <BASE_BRANCH>` (or `git merge <BASE_BRANCH>`)
> onto the current local `<BASE_BRANCH>` as your very first action, before
> reading or editing anything. Do **not** assume `master` — earlier packets in
> this sprint were merged into `<BASE_BRANCH>`, so that is the only base that
> carries their work.
>
> **STEP 1b — bring the gitignored deps into the worktree (before any gate).**
> `vendor/` and `node_modules/` are gitignored, so a fresh worktree has neither
> and every gate command in STEP 5 will fail. From the worktree's
> `code/backend/`:
> ```
> cp -a /workspaces/crackle-orchestrator/code/backend/vendor       ./vendor
> cp -a /workspaces/crackle-orchestrator/code/backend/node_modules ./node_modules
> ```
> **Copy them — never symlink** (memory: `worktree-gitignored-deps`). A
> symlinked `vendor/` makes the autoloader resolve into the MAIN tree, so your
> "green" suite is testing the main working copy, not your worktree — a fake
> pass that survives every downstream check. Copying is cheap (measured: ~2.8s
> for `vendor/`, ~880 MB total for the pair) and it is the only correct form.
> Do **not** run `composer install` / `npm ci` instead — that re-resolves the
> lockfile and can drift your worktree off the integration branch's deps.
>
> **STEP 2 — read the contract.** Read `CLAUDE.md`, `docs/CONVENTIONS.md`
> end-to-end (HARD gate, Part 1 workflow + Part 2 conventions + Part 4 page
> checklist), and the packet `docs/todos/sprint N/claude-task--NNN--*.md`
> end-to-end. Grep `docs/feedbacks/triage/` for the surface you're touching.
> If `docs/CONVENTIONS-anti-patterns.md` exists (the §3.2 list, split out of
> CONVENTIONS), do **not** read it end-to-end — grep it for the surfaces and
> keywords the packet touches and read every hit; a new §3.2 lesson is appended
> to the end of that file. Never print a whole large file into your context:
> grep, or `sed -n` a range.
>
> **STEP 3 — VERIFY-FIRST: is this already done?** Before writing any code,
> check whether the packet's behavior already exists and passes. Concretely:
> open every NEW/changed file the packet's §9 names — do they already exist
> with the described behavior? Run the packet's §12a targeted verification
> (the cited Pest filter + Vitest specs). If the feature is fully present and
> those tests are green, DO NOT edit code — **but green Pest alone is not
> "done" for a packet that has LIVE §12b rows** (Steps that hit a real
> platform / DB / browser round-trip). Before flipping Status, you must still
> execute those LIVE rows for real per STEP 6 and record their true outcome; a
> mocked-SDK Pest cannot stand in for them (s14t29 lesson). Once §12a is green
> AND every LIVE §12b row reflects a real run, flip the packet's `**Status:**`
> to `Done`, append a one-line note under §12c citing what you ran, commit
> `docs(sprint N): mark NNN done — already implemented (<evidence>)`, and
> return a report saying "ALREADY DONE" with the evidence. Stop here.
>
> **STEP 4 — implement.** Otherwise implement strictly per §7 Acceptance
> Criteria + §9 Behavior Spec, honoring §8 Hard-NO list and all CONVENTIONS
> (folder discipline, no raw `DB::` under `app/Orchestrator/`, payload+mirror
> single transaction, approval gate, correlation-id, customer-string stop-list,
> `declare(strict_types=1)`, `final class`, domain-named exceptions). Only edit
> files this packet owns — do not reformat or "drive-by fix" unrelated files
> (a parallel agent may own them).
>
> **STEP 5 — GREEN GATE (from `code/backend/`).** Mandatory, and yours alone —
> the Stop hook blocks on un-run QA. Run it in **two tiers**: the fast tier on
> every iteration, the full tier **once**, at the end. Do not invert this: a
> full Pest is ~6076 tests and running it 3-6 times through a fix loop buys no
> signal a packet-scoped filter did not already give you.
>
> **5-LOCK — EVERY suite run goes through the box-wide test mutex.** You are not
> the only lane on this box. `tests/bootstrap.php` isolates parallel workers
> only by `TEST_TOKEN` 1..4 and sets the *same* 1..4 for every invocation, so
> two concurrent suites share the same worker DBs and Redis indices and emit
> **phantom reds that pass in isolation** — for you and for the other lane
> (memory: `concurrent-pest-runs-collide`). Wrap every `pest` / `vitest` /
> Playwright invocation:
> ```
> flock -w 7200 /tmp/claude-sN-pest.lock -c '<command>'
> ```
> **Never leave a background process alive inside the locked command.** `flock`
> releases only when every process holding the lock file's fd has exited — and a
> backgrounded child **inherits that fd**. A lane's
> `php artisan serve --port=8001 &` outlived its foreground command, was orphaned
> to PPID 1, and **held the mutex for 24 minutes**, starving three queued lanes
> including the orchestrator's own gate. Start, use and kill a server inside the
> same `-c '...'` string, with a `trap` so it dies even on failure:
> ```
> flock -w 7200 /tmp/claude-sN-pest.lock -c '
>   php artisan serve --port=8001 & SRV=$!
>   trap "kill $SRV 2>/dev/null" EXIT
>   npx playwright test ...
> '
> ```
> (or close the fd for the child with `exec 9>&-`). If your own locked command
> has been waiting more than ~10 minutes, say so in your report — the
> orchestrator has a stuck-lock scan (§2e).
>
> **5a — FAST TIER (every iteration, while you are still fixing things).** The
> static tools are seconds, so they stay whole; only the two suites narrow to
> the packet's surface:
> ```
> ./vendor/bin/pint --dirty
> ./vendor/bin/phpstan analyse --memory-limit=2G          # ~14s warm
> ./vendor/bin/deptrac analyse --no-progress              # ~2s
> npx vue-tsc --noEmit                                    # ~9s
> ./vendor/bin/pest --filter '<the packet §12a filter>'   # NOT the full suite
> npx vitest run <the packet's §12a spec paths>           # NOT the full suite
> ```
> Loop here until green. No full suites and no `npm run build` inside this loop.
>
> **5b — FULL TIER (exactly once, after 5a is green, before you report done).**
> ```
> ./vendor/bin/pest --parallel --processes=4   # full backend suite
> npx vitest run                                # full FE suite
> npm run build
> ```
> **`--processes=4` is a hard ceiling, not a tuning knob.** `tests/bootstrap.php`
> throws above 4 ("raising --processes trips the Postgres lock ceiling — see
> packet s18-045 §4"), and the per-worker Redis index `11 + token` must stay
> ≤ 15 (Redis has 16 logical DBs). Do not raise it because the box has more
> cores.
>
> **Always `--parallel` for a FULL run — it is the safer form, not just the
> faster one.** A bare serial `vendor/bin/pest` flushes the **live** Redis the
> dev stack shares (~50 tests call `flushdb()` in `beforeEach`), which blanks
> the super-admin `/health` payload for up to 15 minutes. The per-worker
> keyspace isolation in `tests/bootstrap.php` is gated on `TEST_TOKEN`, which
> paratest sets and a bare `pest` does not — so parallel dodges the live
> indices entirely (memory: `pest-flushes-live-redis`). If you do run serially
> and `/health` goes STALE, repair it with
> `docker exec crackle-orchestrator-scheduler-1 php artisan orchestrator:health-check`
> — do not go debugging the scheduler.
> If 5b goes red, drop back to 5a on that failure alone, then re-run 5b. Never
> report done on a red or unrun 5b — 5a passing is not the bar.
>
> Plus the packet's §12a Hard-NO byte checks (each must print nothing).
>
> **5c — TEST DISCIPLINE. These three cost the OTHER lanes, not just you.**
> On a serialised test plane every wasted run is a queue for everybody:
> - **Grep a sibling test for a symbol name; never recall it from memory.** One
>   sprint-21 lane burned **four full-suite runs** through the mutex, three of
>   them on wrong symbol names in a single new test file — with a sibling test
>   carrying all three correct names already open in front of it. A guessed name
>   is not a cheap mistake here.
> - **Never read a failure list through `tail`.** Grep every `FAILED` line into a
>   log file and read the whole thing. A lane that `tail`ed saw 2 of 8 failures
>   and nearly attributed six of its own to other lanes. Grep for `SQLSTATE`
>   too — pest's tail shows test names, not causes.
> - **Run the full tier once, at the end.** Iterate on the packet-scoped filter.
>   (Restating 5a/5b because this is the rule lanes break under time pressure.)
>
> **STEP 6 — drive EVERY §12b manual-QA case to a truthful Status.** First
> classify each row by its **Steps**, because the substitution rules differ.
> There are **three** classes, not two — LIVE, SHAPE and VISUAL:
>
> - **LIVE row** — Steps hit a real round-trip (`curl` / `psql` /
>   `php artisan migrate|tinker` / Playwright / `/horizon` / `FB GET` / a real
>   Google/Facebook call / `act_<id>`). It MUST be run for real. **A green
>   Pest does NOT satisfy a LIVE row** — the test harness swaps platform SDK
>   clients via `App::instance` / mocks `FacebookCallExecutor`, so it asserts
>   the payload *we build* and can never surface a platform *rejection*
>   (s14t29 was 100% green Pest yet FB rejected the very payload with `(#3)`).
>   Run it against the real dependency: `php artisan tinker` on the dev
>   `orchestrator` DB, the live adapter against the real connected account, a
>   `tests/e2e/` Playwright spec (`APP_ENV=playwright`, server `:8001`, DB
>   `orchestrator_test`, seeded via `/__playwright/*`), or — for
>   reporting/metrics/scoring/sync — confirm the Horizon jobs finished with
>   **zero failures** at `/horizon` (memory `horizon-pass-mandatory`). Write
>   the **real outcome** into the Status cell: `Pass — <evidence>`, or the
>   actual failure verbatim (e.g. `Failed — FB (#3) on asset_feed_spec`). A
>   real failure is a legitimate, non-fakeable result — surface it, do not
>   paper over it.
> - **SHAPE row** — payload/structure only, no live token. A green Pest is
>   acceptable: set Status to `Verified via tests/Feature/<path>` citing the
>   real test file. Do **not** write the literal phrase `Not Run` even with a
>   "(covered by Pest)" suffix — the gate (rightly) treats `Not Run` as un-run.
> - **VISUAL row** (`FE-V*`, or any FE/CHROME row whose Expected names a
>   colour, a size, chrome, spacing, a palette, a type scale, "matches the
>   mockup", or "does not reflow"). **This is the front-end s14t29.** Exactly as
>   a green Pest with a mocked SDK can never surface a platform rejection, three
>   kinds of front-end evidence can never surface a style failure — and all
>   three read as proof:
>   - **a Vitest / `@vue/test-utils` mount** — jsdom computes **no cascade**,
>     the runner injects **no SFC styles**, and it performs **no layout**. It is
>     structurally incapable of seeing a wrong colour, an unstyled class or a
>     reflow. "Every unit test passed throughout" is the expected reading on a
>     broken screen, not a defence.
>   - **a Playwright/e2e spec asserting text, roles or testids** —
>     `toHaveText` is true of a completely unstyled page. Text parity is
>     precisely what survives a total style failure, so a text-asserting e2e
>     spec does **not** promote a VISUAL row to satisfied even though it is a
>     real browser run.
>   - **"read beside the mockup" / "transcribed 1:1 from the markers"** — that
>     compares *source markup*, not rendered output.
>
>   Satisfy it with one of these, and name which in the Status cell: a
>   **`getComputedStyle` read in a real browser** on the elements the row names ·
>   an **equality assertion against a control element already on the page**
>   (assert the new card's computed title size/weight/colour *equals* the
>   sibling card's — it survives a design change where a hard-coded px does not) ·
>   a **screenshot of the built screen beside the design at one viewport** · a
>   **bounding-box measurement** for any reflow or box-metric claim.
>
>   Before you call a mockup-derived screen done, run the mechanical check that
>   catches the whole class in one pass — every CSS variable the new components
>   reference must resolve to a definition **in the app**:
>   ```
>   # from code/backend — any name printed here renders its fallback, not the token
>   grep -rhoE 'var\(--[a-z0-9-]+' resources/js --include='*.vue' \
>     | sed 's/var(//' | sort -u > /tmp/used
>   grep -rhoE '\-\-[a-z0-9-]+\s*:' resources/css/*.css \
>     | grep -oE '\-\-[a-z0-9-]+' | sort -u > /tmp/defined
>   comm -23 /tmp/used /tmp/defined
>   ```
>   (Subtract names the component defines in its own `<style>` or sets inline
>   via `:style` — those are legitimately local.) Do the same for class names:
>   every class on the new markup must have a rule in the component's own
>   `<style>` or in the app's global CSS, never only in the mockup's stylesheet.
>
>   **Where this is actually enforced, and where it is not.** The Stop hook
>   (`.claude/hooks/qa-test-gate.sh`) matches row ids on
>   `(be|fe|chrome|horizon)-[a-z0-9]+` and **silently skips any other id**, so a
>   visual row must be numbered `FE-V*` to be inside the gate at all — a `VIS-1`
>   row is enforced by nothing. What the hook enforces today on an `FE-V*` row is
>   that its Status is not `Not Run`/`Blocked`/`Skipped`/`Deferred`/`N/A`, and —
>   if its Steps name a real round-trip — that it is not cleared by a cited test
>   alone. What it does **not** yet do is tell a computed-style read from a
>   Vitest mount on a row whose Steps have no live token. That last gap is yours
>   to hold: it is why the Status cell must NAME its evidence, and why you reject
>   a lane's `FE-V*` Pass that cites a mount, a text assertion or a read of the
>   mockup's source.
>
> Use far-future dates (≥ 2027, memory `playwright-far-future-dates`) and the
> real Google + Facebook accounts (no `SIM_*`, memory `exercise-real-flow`).
> **Never leave a row `Not Run`/`Blocked`/`Skipped`/`Deferred`**, **never
> relabel a LIVE row as "covered by Pest"**, and **never close a VISUAL row
> with a Vitest mount, a text assertion or a source-level read of the mockup** —
> the first two are exactly what the Stop hook rejects, and the third is how
> sprint 21 merged five ADR-0020 screens with every FE row green and three of
> them needing a style-only fix pass afterwards. Mark `Blocked` ONLY after a real attempt fails AND you name the
> exact operator-only blocker (which seed row / OAuth cred / migration).
>
> **STEP 6b — THE SCORED COMPARISON REVIEW (mandatory for every screen with a
> mockup).** The §STEP 6 evidence rules say what a visual row may cite. This step
> is the one that actually decides whether the screen looks right, because it is
> the only check in the whole gate performed by something that can *see* the
> rendered screen and has no stake in it.
>
> Run it once per screen the packet ships, **after** the build is green:
>
> 1. **Build and serve the WORKTREE's own app.** `npm run build` (no HMR —
>    memory `rebuild-fe-after-change`), then boot this worktree's server. Do
>    **not** screenshot `orchestrator.test`: the shared nginx stack serves the
>    MAIN tree, so it would score somebody else's code (memory
>    `worktree-live-qa-runs-main-tree`). Playwright boots its own server from
>    the worktree — use that.
> 2. **Capture two PNGs at ONE viewport**, in the same browser, to `temp/`:
>    the built screen, and the mockup
>    (`docs/orchestrator/assets/mockups/screen-NN-*.html`). Same width and
>    height, same device scale factor, both full-page or both clipped to the
>    same region — an unequal capture makes the score meaningless.
> 3. **Dispatch a FRESH reviewer subagent — `model: "opus"`, read-only.** Give
>    it the two image paths and nothing else. It must NOT receive the packet, the
>    ACs, the target score, or which image is the build. A reviewer that knows the
>    bar negotiates toward it. Spawn a plain agent (no write tools) so it
>    physically cannot edit your worktree — **you** apply every fix, so two agents
>    never write the same tree.
>
>    The reviewer's brief, near-verbatim:
>
>    > You are given two screenshots of the same screen: a design and an
>    > implementation, in no stated order. Compare them on **STYLE ONLY**.
>    > **Ignore all text content** — wording, labels, copy, numbers and tone are
>    > out of scope and must not affect your score. Judge: palette and the exact
>    > colours, type scale and font weights, spacing and density, chrome
>    > (borders, radii, shadows, dividers, card treatment), alignment and optical
>    > balance, and the colours that carry state. Output, in this order:
>    > (a) a single score **1-10** for how closely the implementation matches the
>    > design stylistically; (b) the style gaps, **ranked worst first**, each one
>    > concrete enough to act on ("the active tab underline is indigo, the
>    > design's is crimson" — not "colours are off"); (c) any element present in
>    > the design and absent from the implementation that could reasonably be
>    > added, or "none". Do not suggest code. Do not ask questions.
>
> 4. **Score >= 7 → done.** Record it and move on.
> 5. **Score < 7 → fix, rebuild, re-capture, re-review.** **Maximum 3 passes
>    total.** Fix the reviewer's ranked gaps top-down and add any structural
>    element it named. Each pass gets a fresh reviewer — never continue the same
>    one, or it anchors on its own previous score.
> 6. **Write every pass's score into the packet's FE-V4 score table, and
>    nowhere else.** That table is the score's only home (operator's
>    instruction): not the commit message, not a different number in your final
>    report. Your report may point at the table; it may not restate a score the
>    table does not contain.
> 7. **Still below 7 after 3 passes → IT STILL MERGES, flagged loudly.** This is
>    deliberate (operator decision, 2026-09-18): a visual score never stalls the
>    sprint. Do all four of these:
>    - fill all three rows of the score table, gaps included;
>    - set FE-V4's Status to `Merged at <n>/10 — below the 7 bar after 3 passes;
>      gaps in the FE-V4 score table`. Never `Pass`, and never the words
>      `Blocked` / `Not Run` / `Deferred` / `N/A` — the Stop hook rejects those
>      and the packet is **not** blocked, it is merged under a known score;
>    - add a one-line flag directly under the packet's `**Status:**` header;
>    - report the screen and its score to the orchestrator so it reaches the
>      close-out list and the Slack message.
>
> **STEP 7 — finish.** Tick §12c Definition of Done. Flip `**Status:**` to
> `Done`. Commit with a message referencing the packet's repo-root-absolute
> path (`docs/todos/sprint N/claude-task--NNN--*.md`). Do NOT `git push`. In
> your final message report: ALREADY-DONE vs IMPLEMENTED, the commit SHA(s) on
> your branch, the gate results (pest/vitest/build pass counts), and the §12b
> matrix final state. If you hit a genuine blocker you cannot clear, report it
> precisely and stop — do not fake a Pass.
>
> End the report with an **`OPERATOR-ONLY:`** section — every item from this
> packet that only a human can do (a credential, an OAuth consent, a seed row, a
> real platform setting, a decision the packet left open). For each: what to do,
> why an agent cannot, the packet row it clears, and the exact command or click
> path. Write `OPERATOR-ONLY: none` when there are none — never leave it out.

### 2c. Merge the green packet to the integration branch (orchestrator does this)
When the agent returns success:
1. **Manager QA audit (do NOT just trust the agent's report).** Re-read the
   packet's `§12b` matrix **on disk** on the agent's branch and reject the
   merge if any of these hold — send the packet back to a fresh agent with the
   specific rows quoted:
   - any row Status is `Not Run` / `Blocked` (without a named operator-only
     blocker) / `Skipped` / `Deferred` / `N/A`;
   - any **LIVE row** (Steps hit `curl` / `psql` / `php artisan migrate|tinker`
     / Playwright / `/horizon` / `FB GET` / a real platform call) is satisfied
     only by a Pest/mock citation (`covered by`, `Verified via tests…`,
     `mocked`, `stubbed`) instead of a real-run outcome — a green Pest cannot
     clear a LIVE row (s14t29 lesson);
   - the packet `**Status:**` was flipped to `Done` while either of the above
     is true.
   This mirrors the Stop hook's logic; the hook guards the agent's session, the
   manager guards the merge. A LIVE row whose Status records a **real failure**
   (e.g. `Failed — FB (#3)`) does NOT block the audit — but it means the
   feature is not shippable: do not merge; surface it to the operator.

   **A `Blocked` row is a CLAIM, and your job is to verify the claim — not to
   check that the cell is non-empty.** The audit already rejects a bare
   `Not Run`; it must equally reject a *named* blocker you can show to be untrue.
   Three separate sprint-21 lanes carried blockers that had already cleared,
   because a lane's "blocked" is only true as of the moment it wrote it and
   merges keep landing underneath. Two lanes wrote *"a worktree cannot be driven
   in a browser on this box"* — false: the local nginx serves the MAIN tree, but
   the Playwright harness runs the lane's OWN worktree on its own port, and six
   lanes did it successfully the same night. Push back and require a real
   attempt. One of those re-run rows then found this in `Step2BudgetBidding.vue`:

   ```
   <p v-if="isLeadGoal && leadDestination === 'INSTANT_FORM'"> …one-liner… </p>
   <div v-else-if="isLeadGoal">        ← WEBSITE only
       <LeadStagePicker />             ← packet A
       <ConversionLeadsGoalNote />     ← packet B
   </div>
   ```

   Both components sat inside the website branch: packet A's stage picker was
   **unreachable on instant form** (so the column the ADR optimises on exactly
   that path could never be set from the wizard), and packet B's note showed only
   on the destination where the goal it describes is **not legal**. Backwards
   both ways, and no test caught it. A false `Blocked` is how that hides.

   Then spot-check the diff touches only this packet's files + its packet `.md`.
2. Merge the agent's worktree branch into the local **integration branch**
   (`$BASE_BRANCH` from §1a — `dev` or `master`). First confirm you're still on
   it (`git rev-parse --abbrev-ref HEAD` → `$BASE_BRANCH`), then:
   ```bash
   git merge --no-ff <agent-branch> -m "merge(sprint N): NNN <slug>"
   ```
   `git merge` lands the branch into whatever is checked out, so staying on
   `$BASE_BRANCH` is what makes this `dev`-aware — never `git checkout master`
   first. Resolve conflicts in favour of keeping **both** your packet and any
   foreign changes already on `$BASE_BRANCH` — never clobber another agent's work.
3. Re-run the **FULL** gate on `$BASE_BRANCH` to catch merge drift. This is
   the one place a full run earns its cost: merge drift is precisely what a
   packet-scoped `--filter` cannot see, because the breakage lands in files the
   packet never touched.
   ```
   ./vendor/bin/phpstan analyse --memory-limit=2G
   ./vendor/bin/deptrac analyse --no-progress
   ./vendor/bin/pest --parallel --processes=4   # full suite — NOT --filter
   npx vitest run                                # full suite
   npm run build
   ```
   (`--processes=4` is the enforced ceiling and `--parallel` is what keeps the
   run off the live Redis keyspace — see STEP 5b.)
   Run it through the test mutex (§2e) like everyone else — your gate is not
   privileged, and overlapping it with a lane's full tier is the single most
   common source of phantom reds.

   The classic merge-time biters (memory `parallel-agent-lessons`):
   `phpstan.neon`, `AppServiceProvider`, `bootstrap.php`, `User.php`,
   `deptrac.yaml`, driver match-arms — eyeball these if the packet touched them.

   **When this gate goes red, do NOT race the lane that owns the failure.** The
   lane that owns the failing file owns the fix. You fix only what no lane owns:
   cross-cutting regressions, merge drift, and your own commits. In sprint 21 the
   orchestrator started fixing failures on the integration branch while the owning
   lane was fixing the same failures on its branch — **four fixes were duplicated
   and then collided at merge in the same file**. If you see a red in a lane's
   file, **say so to that lane before touching it**, not after. As that lane put
   it: two agents fixing the same red is the parallel-lane version of a wasted
   lock slot.

   **`php -l` every file a scripted edit touched, before running anything
   expensive.** You do scripted edits constantly — python patches, `sed`, conflict
   resolution — and no static gate catches a stray brace. A four-file conflict
   resolution left a stray `});` in a Pest file and **Pint, PHPStan and vue-tsc
   all passed**; only Pest's own parse error found it, and a parse error in a test
   file takes the whole suite down while naming a file the author may not have
   touched. `php -l <file>` for PHP, `node --check <file>` for JS. It costs
   milliseconds; the alternative costs a full suite run on a serialised mutex.
4. **Clean up the merged worktree (mandatory) — this is a THROUGHPUT lever, not
   hygiene.** Removing six merged worktrees in sprint 21 dropped the box's load
   average from **16.7 to 4.5** and materially sped up every remaining gate. That
   is why this step must not be the one you skip under time pressure: skipping it
   makes the rest of the run slower, which costs more window than the cleanup
   does. (It is also correctness: stale worktrees carry full `vendor/` +
   `node_modules/` copies, ~0.5 GB each, and once bloated `make dev-sync` into a
   ~278k-file rsync that looked hung.) Once the packet's commits are on
   `$BASE_BRANCH` and the full gate passed:
   ```bash
   git worktree remove .claude/worktrees/<agent-worktree>   # --force if needed; it's merged
   git branch -d <agent-branch>
   git worktree prune
   ```
   A Codex packet's worktree is `.claude/worktrees/codex-<NNN>` on branch
   `codex-<NNN>` (§2g) — remove it the same way.
   Only ever remove worktrees/branches **you** created this session — foreign
   `agent-*` worktrees belong to parallel sessions (rule §0).
5. **Re-read the usage gauge every 2–3 merges** (§1c — session line, screenshot,
   full arithmetic including `time_to_100`). A merge is the natural checkpoint:
   you have paused anyway, and lane count is about to be decided again. Every
   single merge is more often than you need; once a wave is too late to
   correct. If `scale < 0.7`,
   go to §2d before dispatching anything else.
6. Report the `$BASE_BRANCH` SHA, and the usage reading if you took one. Move to
   the next packet.

> If `isolation:"worktree"` agents can't merge cleanly because the harness
> auto-cleans the worktree, instead have the agent leave its branch in place
> and you `git merge` the branch name it reports; or cherry-pick its commits.
> Worktree auto-removal only happens if the worktree is unchanged — a committed
> packet is not.

### 2d. Throttle procedure — when `scale < 0.7`

The §1c arithmetic said you will hit 100% before the window resets. Do not
"slow down a bit": a run that hangs drops **every in-flight request at once**,
including lanes mid-gate with uncommitted work. Work the steps in order.

1. **Stop dispatching new lanes. Never replace a lane that finishes.** This alone
   is most of the correction, and it costs nothing already spent.
2. **Checkpoint the lanes off the critical path.** Tell each one to:
   - make a **WIP commit** on its branch, now, even if the gate is red;
   - reply with the **SHA + what is done + what is left**;
   - then **idle** — no polling, no further gate runs, no mutex attempts.

   Say, in those words, *"this is a budget throttle, not a problem with your
   work."* Without that line agents read it as a rebuke and burn a whole turn
   defending themselves — which is the opposite of what you just asked for.
3. **Keep only the critical path running:** whatever unblocks the most other
   packets, plus any **security fix outstanding on already-merged code** (that
   one is not deferrable — it is already on the integration branch).
4. **Resume after the reset** with the checkpointed lanes, handing each back its
   own SHA and remaining-work list.

**Checkpointing is what makes a throttle safe.** It converts in-flight burn into
landed work, so the throttle costs latency and nothing else. A lane you simply
let die at 100% costs its entire context, and nobody can tell afterwards how far
it got. Cheap insurance: checkpoint *before* you are sure you need to.

**The inverse case is real too.** If the weekly gauge shows a large unspent
balance expiring sooner than the run ends (§1c), the failure mode flips from
overspending to **under**spending, and the correct response to a low session
number is to **widen**, not to coast.

### 2e. The shared test plane is a mutex — and the mutex can be leaked

**Why it exists.** `tests/bootstrap.php` isolates parallel workers only by
`TEST_TOKEN` 1..4, and sets the same 1..4 for every invocation. Two concurrent
suites therefore share worker DBs and Redis indices and emit **phantom reds that
pass in isolation** — a different pair each time, easy to misfile as flakiness
(memory: `concurrent-pest-runs-collide`). Serialising is correct and necessary,
for your post-merge gate exactly as much as for a lane's full tier:

```bash
flock -w 7200 /tmp/claude-sN-pest.lock -c '<command>'
```

**The leak.** `flock` releases only when every process holding the lock file's
**file descriptor** has exited — and a backgrounded child inherits that fd. A
sprint-21 lane ran a Playwright gate shaped like `php artisan serve --port=8001 &`
inside the locked command. The foreground command finished; `artisan serve` did
not. It was orphaned to **PPID 1** and held the mutex for **24 minutes**,
starving three queued runs including the orchestrator's own. Every lane brief
must carry the `trap`-based form (§2b STEP 5-LOCK).

**Symptom to recognise:** several lanes all report "queued behind another lane's
run" for far longer than any suite takes, and **your own gate never starts**.
That is not contention. That is a leaked fd.

**Stuck-lock check — run it once your own locked command has waited ~10 minutes:**

```bash
for d in /proc/*/fd; do p=${d#/proc/}; p=${p%/fd}
  ls -l "$d" 2>/dev/null | grep -q 'claude-sN-pest' && echo "pid $p: $(ps -o cmd= -p $p)"
done
```

A holder whose **PPID is 1 is orphaned by definition** and safe to kill. This is
cheap and turns a silent 25-minute stall into a 30-second fix.

### 2f. Push lessons to lanes that are ALREADY running

A lesson held until close-out is a lesson every other lane pays for again. Two
triggers, both immediate — do not batch them into the next dispatch:

- **The test baseline changed.** Re-broadcast it as a fact about now: *"baseline
  is N failures right now: <names>"*. See §2b — a stale "ignore X and Y" is worse
  than the failures, because it licenses a lane to wave through a real one.
- **A lane reported a process lesson.** Push it to every lane still running. The
  three worth broadcasting by default are the §2b 5c rules: grep a sibling test
  for a symbol name rather than recalling it; never read a failure list through
  `tail`; run the full tier once, at the end.

### 2g. Codex mode (hybrid) — only when Codex is available

Codex CLI runs on the operator's ChatGPT Pro plan, a separate usage pool. In
Codex mode, Codex does the heavy build work and Claude stays the planner and the
checker.

**Model: always `gpt-6-astra` (GPT-6-Astra).** Pass `-m gpt-6-astra` on every
`codex exec` — the config default is a cheaper model, so leaving `-m` off
silently builds on the wrong one. Never swap in another model when Astra is
unavailable; the packet goes to Claude instead.

**Gate (check in §1c, before any dispatch):**
```
CODEX_HOME=/home/dev/.claude/codex codex --version
CODEX_HOME=/home/dev/.claude/codex codex login status   # must say "Logged in"
CODEX_HOME=/home/dev/.claude/codex python3 .claude/skills/implement-sprint/codex-usage.py
```
- All pass (the last one exits 0, `verdict=OK`) → Codex mode ON for this run.
  Say so in the first status line, with the `remaining=` number.
- Any fails → Codex mode OFF. Run the normal Claude-agent flow (§2a/§2b).
  Do not stop, do not ask.
- Codex hits its own usage limit or crashes mid-packet → that ONE packet falls
  back to a normal Claude lane (§2b). The rest stay on Codex, if the gauge
  still allows it.

**Codex usage gauge — measure it, like the Claude window (§1c).**
`codex-usage.py` reads the ChatGPT login's own usage numbers (the same ones
Codex's `/status` shows). It sends no prompt, so reading it costs no Codex
usage. It prints one line, e.g.
`CODEX_USAGE verdict=OK remaining=35% window=168h resets_in=90h model=gpt-6-astra:available …`,
and exits:

| Exit | Verdict | Means | Do |
|---|---|---|---|
| 0 | `OK` | ≥ 10% left on the tightest window, Astra available | dispatch to Codex |
| 1 | `LOW` | < 10% left, limit reached, or Astra unavailable | **no new Codex work** |
| 2 | `UNKNOWN` | gauge unreadable (login expired, network) | treat as `LOW` |

- **Re-read it right before every Codex dispatch** (step 3 below), not only at
  the gate. Codex lanes eat the pool while the sprint runs.
- **`LOW` or `UNKNOWN` → Codex mode switches OFF for the rest of the run.**
  Every packet not yet dispatched goes to a normal Claude lane (§2b). Codex
  jobs already running are left to finish — killing them wastes the usage
  already spent. Say it in the next status line and the Slack unit-close:
  `Codex OFF at <remaining>% — remaining packets on Claude`.
- Do not switch Codex back ON later in the same run, even if a window resets.
  One switch per run keeps the hand-off record simple.

**Split of work:**

| Codex does | Claude still does |
|---|---|
| §2b STEP 3 verify-first, STEP 4 implement, STEP 5 green gate (Pest / Pint / PHPStan / Deptrac / build / Vitest), BE rows of §12b | Orchestrator (pick packets, lanes, merge, close-out) · check Codex's diff against §7/§9 · re-run §12a targeted tests · CHROME rows · FE-V opus review (§STEP 6b, always opus) · flip Status to Done · Slack |

**Per packet:**

1. **Make the worktree yourself** — the Agent tool cannot spawn Codex:
   ```bash
   git worktree add .claude/worktrees/codex-<NNN> -b codex-<NNN> <BASE_BRANCH>
   ```
   then `cp -a` (never symlink — §2b STEP 1b) `vendor/` + `node_modules/` into
   its `code/backend/`.
2. **Write the brief** = the normal §2b brief STEP 1–5, plus the items below.
   Codex sees `CLAUDE.md` and the repo, but NO skills, memory, hooks, or Stop
   hook — so everything those would have enforced must be in the text:
   - the packet's memory traps, pasted in full (same rule as §2b);
   - the mockup stylesheet trap, if the packet builds a screen (§2b);
   - the baseline as *"N failures right now: <names>"* (§2b);
   - the exact `flock` line for every suite run (§2e), and
     `--parallel --processes=4` — never a bare serial Pest;
   - commit on `codex-<NNN>` only; never push; never touch the main tree or
     other worktrees;
   - do NOT flip Status to Done; end with a report: files changed, commands
     run, pass/fail counts.
3. **Re-read the gauge, then run it in the background and wait for the
   notification** (Bash `run_in_background: true` — no polling). Gauge not
   `OK` → do not run this; the packet goes to a Claude lane and Codex mode is
   OFF from here on (see the gauge rules above).
   ```bash
   CODEX_HOME=/home/dev/.claude/codex python3 .claude/skills/implement-sprint/codex-usage.py \
   && CODEX_HOME=/home/dev/.claude/codex codex exec -m gpt-6-astra -C <worktree> \
     -o temp/codex-s<N>-<NNN>.md "<brief>" < /dev/null > temp/codex-s<N>-<NNN>.log 2>&1
   ```
   **`< /dev/null` is mandatory.** A background shell leaves stdin open, and
   `codex exec` then waits on it forever after printing "Reading additional
   input from stdin..." — 0% CPU, no session file, no exit, so no notification.
   Sprint 1 of ssp-feed lost 3 night hours to exactly this (2026-10-22).
   Within 2 minutes of every dispatch, confirm a new file appeared under
   `$CODEX_HOME/sessions/<yyyy>/<mm>/<dd>/` and the log shows the
   `OpenAI Codex` banner; if not, it is hung — kill and relaunch.
4. **Verify lane (Claude)** — sonnet, unless the packet is opus-class per §2a.
   It works in that same worktree:
   - read `git diff <BASE_BRANCH>...` and check every §7 AC and §9 behaviour;
   - re-run the §12a targeted tests (through the mutex, §2e);
   - run the CHROME rows, and get the FE-V opus review (§STEP 6b);
   - small fixes → fix directly. Big gaps → send back to Codex with a written
     list, **max 2 round trips**, then Claude takes over the packet;
   - **never trust Codex's report.** Only the verify lane flips Status to Done
     (§2b STEP 7).
5. **Merge + worktree cleanup: unchanged (§2c).** Sweep `codex-*` branches and
   worktrees at close-out like `worktree-agent-*` (§3).

**Lanes.** Codex uses a separate usage pool, so the §1c Claude budget caps only
the verify lanes. The Codex pool has its own gauge (above): it decides whether
a Codex lane may start at all. The real cap for Codex lanes is the shared test-plane mutex
(§2e) and box RAM. **Never run Codex and a Claude lane on the same worktree at
the same time.**

**Hand-off Artifact.** Mark which packets were built by Codex, and which fell
back to Claude and why (§3a). Include the Codex gauge at start and at close
(`remaining=`), and the point where Codex mode switched OFF, if it did.

### 2h. Watchdog — notifications are not enough (MANDATORY on every run)

A lane that hangs never sends a notification, so an orchestrator that only waits
for notifications waits forever. Night runs are the operator's main use of this
skill; an unnoticed stall wastes the whole night. In sprint 1 of ssp-feed
(2026-10-22) a hung Codex run and a verify agent that went idle without
reporting cost ~3 hours each before anyone looked.

**Right after the first dispatch, arm a recurring watchdog** with `CronCreate`
(every ~20 min, off the :00/:30 marks, e.g. `7,27,47 * * * *`). Its prompt
checks every in-flight lane for *progress*, not for messages:

- **Codex lane:** its session file under `$CODEX_HOME/sessions/...` grew in the
  last 20 min, or its process shows CPU / child processes. No growth for 30 min
  → kill and relaunch (with `< /dev/null`). Exited → read its report and move on.
- **Claude agent lane:** `ListAgents` shows it `idle` but you have no final
  report from it → it stalled. `SendMessage` it the exact next step. Idle again
  at the next tick → spawn a fresh agent for the same worktree with the evidence
  so far.
- **Fix the stall in that tick.** Never just note it for later.

`CronDelete` the watchdog at close-out. Put its job id in your status line.

**Every agent brief must also say:** "Run long commands in the foreground. Never
wait for a clock time or a background job and go idle. Never end a turn without
either a final report or a SendMessage to the orchestrator saying exactly what
you are waiting for." Agents that went idle mid-task (waiting for a pack window,
waiting on a background run) were the second stall source in that run.

---

## 3. Close-out

After the last packet:
- Print a sprint summary table: packet → ALREADY-DONE / IMPLEMENTED / BLOCKED,
  `$BASE_BRANCH` SHA, gate state. Name the integration branch in the header so
  it's unambiguous which branch the sprint landed on.
- Sweep your own leftovers: every worktree/branch you created this session must
  be gone (`git worktree list` + `git branch --list 'worktree-agent-*'` show
  none of yours), and the same for Codex mode's `codex-*` worktrees and
  branches (`git branch --list 'codex-*'`). Leave foreign ones alone.
- **Report the final usage reading and whether the run landed in the 90–95%
  band** — the session percentage at close, the average rate over the run, and
  the peak lane count you held. Under and over both count as misses. This is the
  only calibration point the next run gets; without it every sprint re-derives
  its pacing from scratch.
- Update `_state.md` / sprint index if the sprint uses one.
- **List every screen that merged below the visual bar** — screen, packet, final
  score, and the pass it stopped on, read from each packet's FE-V4 score table
  (§STEP 6b.7). These merged on purpose and they are the operator's to look at,
  so they must not be discoverable only by opening ten packets. An empty list is
  a result worth printing.
- **Publish the operator hand-off Artifact (§3a), then Slack.**
- **Slack the operator once** (memory `slack-notify` → Xure `mcp__slack__`, DM
  `U05MBLHE2J2`, NOT `claude_ai_Slack`): sprint name, the integration branch
  (`$BASE_BRANCH`), N done / N skipped / N blocked, head SHA, final session
  usage %, **any screen that merged below 7/10 with its score**, that
  nothing was pushed, **the number of operator items, and the hand-off
  Artifact link**.
- **End your final terminal message with the hand-off link** — it is the last
  thing the operator sees, and the run is not handed off until they have it.

### 3a. The operator hand-off Artifact

The sprint is not handed off while the operator's to-do list lives only in
terminal scroll-back. Turn the running list (§0) into one page they can open,
work down, and tick off.

**What goes in it** — only things an agent genuinely cannot do. Sources:

- **Push `$BASE_BRANCH`** — always the first item, with the exact command
  (`git push origin <BASE_BRANCH>`) and the head SHA. Pushes are the operator's,
  so this list is never empty.
- every §12b row still `Blocked` on a named operator-only blocker (credential,
  OAuth consent, seed row, real partner config), after the §2c.1 audit
  verified the claim;
- every LIVE row that recorded a **real failure** and so was not merged;
- every screen merged below 7/10 (§STEP 6b.7) — "look at this screen";
- every AC you flagged back to the operator (§4, "four-layer claim") and every
  decision a packet left open;
- every `OPERATOR-ONLY:` item the lanes reported (§2b STEP 7).

**In Codex mode, also mark per packet who built it:** Codex, or Claude
fallback with the reason (Codex usage limit, crash, or taken over after 2
round trips — §2g). This is a label on the packet, not an operator to-do item.

Leave out anything you could have done yourself. An item you could fix turns
your work into the operator's to-do list — fix it instead, or say why not.

**Each item carries:** what to do (one line, plain words), why only the
operator can do it, the packet + row it clears, the exact command or click
path, and what it unblocks. Group by urgency: *before you push* → *after you
push* → *when you have time*.

**How to build it:**

1. Load the `artifact-design` skill first (the Artifact tool requires it).
2. Write the page to `temp/sprint-N-operator-handoff.html` (repo `temp/` is
   gitignored scratch — CLAUDE.md). A checklist: one checkbox per item, ticks
   kept in `localStorage` wrapped in try/catch, so the page still renders
   when storage is blocked. Header: sprint, `$BASE_BRANCH`, head SHA, item count.
3. Publish it with the `Artifact` tool (`icon: "checklist"`). A re-run in the
   same session re-publishes the same path to the same URL.
4. If the `Artifact` tool is not available in this session, say so in one
   line, keep the HTML in `temp/`, and give the operator its path instead of a
   link. Never skip the list because the tool is missing.

- Remind: nothing was pushed; pushes are the operator's.

---

## 4. Guardrails / failure modes

- **Don't re-verify Done packets.** The operator trusts the marker.
- **Don't fake QA.** A SHAPE-row `Pass` must cite a green test (`Verified via
  tests/Feature/<path>`); a LIVE-row `Pass` must trace to a real run against
  the real dependency (live adapter / `tinker` / Playwright / `/horizon`) — a
  green Pest never clears a LIVE row; and an **`FE-V*` VISUAL-row `Pass` must cite a
  computed style, a control-equality assertion, a side-by-side screenshot or a
  bounding box** — a Vitest mount, a text-asserting e2e spec and "read beside
  the mockup" all clear nothing, because none of them can see a colour, a
  missing rule or a reflow (§STEP 6). The Stop hook + the §2c manager audit are
  backstops, not the bar.
- **The scored review is not optional and not self-administered.** Every screen
  with a mockup goes through §STEP 6b: fresh opus reviewer, read-only, two equal
  screenshots, style only, max 3 passes, score in the FE-V4 table and nowhere
  else. A lane that rates its own screen, reuses a reviewer across passes, tells
  the reviewer the bar, or screenshots `orchestrator.test` instead of its own
  worktree has produced a number, not a score.
- **"Matches the mockup" is a four-layer claim.** Structure, copy, tokens, box
  metrics. If the packet's own AC defines it as "structure and words, not pixel
  equality", that AC has excluded the two layers that break — flag it back to
  the operator and run the §STEP 6 token/class check anyway rather than passing
  the row as written.
- **Don't widen scope.** Implement the packet, not the adjacent nice-to-have.
- **Don't serialize-block on a flaky external dep.** If a single QA case is
  truly operator-only (real OAuth, real partner config), mark it with the exact
  blocker and continue — that's the one accepted form of "not Pass".
- **Stale base is the #1 silent bug** — STEP 1 rebase is non-negotiable.
- **Don't hang the window.** Read the **session** gauge (not the weekly one),
  from a **screenshot** (not `get_page_text`), and always compute `time_to_100`
  — §1c. `scale < 0.7` means throttle now, per §2d, checkpointing as you go.
- **Don't race a lane on its own failure.** The lane that owns the failing file
  owns the fix; you fix only what no lane owns, and you say so first — §2c.3.
- **A `Blocked` row is a claim, not a result.** Verify it. Three sprint-21 lanes
  carried blockers that had already cleared, and one false blocker was hiding a
  real product bug — §2c.1.
- **Never leave a background process alive inside the test lock** (§2e), and
  **`php -l` / `node --check` every file a scripted edit touched** (§2c.3). Both
  failures are silent, and both are paid for in full suite runs on a shared mutex.
- **Verify the clock before any deadline reasoning** — `TZ=Asia/Kolkata date`.
- **One fix = one commit** discipline does not apply here (this is packet work,
  not feedback triage); commit per packet (verify-done packets get a docs-only
  commit).
