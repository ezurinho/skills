---
name: implement-v2
description: End-to-end feature implementation from source (Linear ticket / Slack / incident) to merged PR across one or more repos
disable-model-invocation: true
allowed-tools: Bash, Read, Edit, Write, Grep, Glob, Agent, Skill, AskUserQuestion, TaskCreate, TaskUpdate, TaskList
---

Implement a feature or fix end-to-end. Handles single-repo and multi-repo work, supports non-Linear sources (Slack threads, incident links, Sentry), and continues through PR review iteration when invoked with optional Phase 6.

Detailed procedures live in `references/` and load at phase entry. `references/lessons.md` is this skill's memory: read it when a rule pointed there is doubted; append to it when a new incident teaches one.

## Binding rules (always in force)

**Tag semantics** — defined once, here:
- `[GATE]` is a literal checklist item, non-negotiable when its phase fires. Skipping one requires a quoted, written reason at the time of the skip — never after the fact. "I already produced something similar" is not a basis to skip; when an artifact name collides with an earlier phase's, they are **different artifacts** by default.
- `[CONDITIONAL]` runs only when its named trigger holds; when skipped, quote the trigger's absence.
- `[ADVISORY]` is guidance.
- When a step prescribes "use X, or Y as fallback," X is the default; Y runs only when X is demonstrably unavailable — not when X is harder.

**Why the tags exist**: the dominant orchestrator failure mode is momentum bias — marking a gate as satisfied because something similar was already produced, then framing the skip as "redundant" afterwards. The tags convert silent skips into conscious, recoverable ones.

**Author ≠ verifier**: when a step's output is a verdict on this run's own work (coverage matrices, audits, smoke interpretation), the author and the verifier must not share context. Spawn a fresh-context subagent per the verifier spawn contract in `references/reviewer-calibration.md`: curated raw inputs (diff, AC list, test files, binding-doc paths), never the orchestrator's conclusions; steer toward refutation; run code-gradable checks as scripts first. Actions and mechanical checks (branch name, staged files, commit landed) stay in the main context — isolate judgments, not actions.

**Evidence before verdict**: in every matrix, audit, or finding, emit the evidence (test name, file, command output) before the classification (✅/⚠️/❌, blocker/nit). A verdict emitted first is fabricated and then rationalized.

**LLM-readable artifacts**: Linear status comments and Decisions Log entries are written for LLM readers, not for live human review. Follow the LLM-readable artifact rules in `references/linear-comment-template.md`, self-verify every claim against its source, then post without a content-approval round. User approval of comment content is not a gate anywhere in this skill; confirmation steps inside an invoked skill (e.g. `cycle-context`) still apply.

**Safe defaults**: don't open PRs, don't force-push, don't merge without explicit user request. The orchestrator does all git commit/push — subagents never commit.

**Per-repo CLAUDE.md is authoritative**: when this skill conflicts with a repo's CLAUDE.md, the repo wins.

**Paths**: `${MONOREPO_ROOT}` is the Leadsales monorepo root — default `/Users/rguzg/Projects` unless the session's working directory says otherwise.

## Chat output contract

Chat is a status channel, not a record. Content whose reader is future-you or a reviewer goes to its durable home (Linear comment, PR body, committed file) with a one-line rollup in chat; content whose reader is present-you — approval input or the final hand-off pointer — stays in chat, one row per item.

- **Render in chat**: Phase 1's outline (approval input), AskUserQuestion decision content, Phase 5's hand-off table, and the per-phase status block below.
- **Durable home only, one-line rollup in chat**: the Phase 3.5 AC matrix ("ACs: 10 ✅ / 1 ⚠️ / 1 manual — matrix in Linear"), every table in the Phase 5 Linear comment, the Phase 6 per-PR coverage audit ("audit posted on PR #N, 2 gaps filled").
- **End-of-phase checklists verify silently.** Work through every box; report only skipped boxes, each with its quoted reason.
- **[GATE] Close every phase with this fixed status block** — a phase that ends in free prose is a skipped gate:

  ```
  Phase N ✅ — <one-line outcome> (gates: all passed | skipped: <box> — "<reason>")
  Next: <phase, or "stopped — Phase 6 awaits explicit request">
  Need from you: <question, or "nothing">
  Details: <Linear comment / PR / file link>
  ```

- **No narration between tool calls** beyond a one-line note when direction changes or something load-bearing surfaces.
- **Maintain a task list mirroring the phases** via TaskCreate/TaskUpdate — one task per phase in scope, the current phase `in_progress` with its active step in `activeForm`.

This contract governs *rendering*, not *production*: every gate still runs, every artifact is still produced in full at its durable home.

## Arguments

A source for the work. Any of:
- A Linear ticket ID (`RET-780`, `PLAT-1023`) — proceed directly to Phase 1
- A Slack message link, Sentry issue, or natural-language description of an incident — go through Phase 0 first

## Workflow

### Phase 0: Source identification (skip if a Linear ticket ID was provided)

1. Read-only investigation only. Read the Slack thread / Sentry issue / linked logs. Do NOT touch code. If the source is a screen recording, ask up-front for the HAR + console JSON export (`references/lessons.md#screen-recording-har-ask`).
2. Identify the affected workspace / user / system, the failure mode, and root cause. **Before proposing a new ticket, search Linear for tickets from the last 14 days touching the same symptom or code path** — duplicates fragment the conversation.
3. Propose a Linear ticket draft (team, title, description, AC matrix). Use `AskUserQuestion` to confirm scope before creating.
4. Create the ticket via Linear MCP, then continue to Phase 1 with the new ticket ID.

### Phase 1: Understand

**[GATE] Read `references/phase-1-research.md` in full and execute it.** It covers: ticket fetch + duplicate search + statusline recording, cycle-context load (briefing rules, Decisions Log, ARC docs by state), repo-scope declaration, local-state refresh, the parallel prior-art batch (architecture docs, `docs/solutions/`, `docs/plans/`, recent commits, cross-service ground-truth), the outline with quoted sources, the ARC threshold check, and the AskUserQuestion approval gate (repo scope always first).

**Do not write any code until the approach is approved.**

**[GATE] Render the Phase 1 status block** before starting Phase 2.

### Phase 2: Setup

For each in-scope repo:

1. `git branch --show-current` to check current branch.
2. If not on the project's base branch (`staging` or per the repo's CLAUDE.md), checkout the base and pull.
3. Create a matching branch in every in-scope repo, named identically: `(feature|bugfix|hotfix|task)/{{TICKET_ID}}/<short-description>`. Matching names make multi-repo PRs trivially correlatable.
4. If already on a feature branch, ask whether to continue on it or create a new one.
5. **[GATE] Render the Phase 2 status block** before starting Phase 3.

### Phase 3: Implement

1. **Read each in-scope repo's CLAUDE.md** before editing. Extract verbatim: conventions, test command, lint command, test pre-flight (required env vars, install steps, `MANDATORY` markers — `references/lessons.md#bff-web-test-env-panic`).
2. **Re-open the prior art surfaced in Phase 1** — `docs/solutions/` docs (each `## Prevention` Rule is binding) and cycle context (briefing §3 rules, active Decisions Log entries, sub-issue ADRs). If the approved approach conflicts with any of these, STOP and raise it via `AskUserQuestion` — the user may have approved an outline without seeing the divergence.
3. **Implement the changes** following the approved approach. Re-read files before editing — staging may have moved since Phase 1.
4. **Write tests for new functionality.** Each AC from the ticket should map to a test (added or existing).
5. **Run the project's test suite** using the command extracted in step 1. Quote the exact command so the user can re-run it.
6. **Fix and re-run until green.** Distinguish pre-existing failures (confirmed on the base branch) from regressions caused by this work.
7. **Capture deferred work explicitly.** Anything considered but consciously deferred MUST be recorded durably — one of: a Linear ticket linked from the PR description, an inline `// TODO({{FOLLOW_UP_TICKET_ID}}): <description>` at the call site (the ID of the tracking ticket filed for the deferred work, not the current ticket), or an existing `docs/plans/` debt-tracking doc. Deferred work living only in a PR description is invisible after merge. The Phase 5 "Deferred follow-ups" section is the report of these captures, not the capture itself.
8. **[GATE] Render the Phase 3 status block** before starting Phase 3.5.

### Phase 3.5: Ticket-AC coverage matrix

> **Artifact collision warning.** This matrix tracks **ticket-level ACs** from the Linear ticket. Phase 6 step 3 produces a separate audit using **per-PR ACs** generated by `/ac`, which are typically more granular. They are different artifacts; producing one never satisfies the other.

1. **[GATE] Produce the matrix with a fresh-context verifier subagent** (per the author ≠ verifier rule). Inputs: the diff, the ticket's AC list, the test files, binding-doc paths. Prompt for refutation: "find ACs with no test that directly exercises them; default to gap when uncertain." Run code-gradable checks (test exists, test passes, coverage on changed lines) as scripts first. The orchestrator reconciles the result; it does not grade its own coverage. Per repo:

   | AC | Description | Test reference | Coverage |
   |----|-------------|----------------|----------|

   - **✅ Full**: a specific test exercises it — the evidence column names it.
   - **⚠️ Partial**: an existing test covers part of it. Note what's missing and decide: add now, or document as a gap.
   - **❌ Gap**: no test. Add one now, or explicitly downgrade to "manual verification" with the steps required.

2. **[GATE] Fill all ❌ gaps before Phase 4** unless explicitly marked manual-verification (timeout behavior, deploy-gated, real LLM call, etc.). Manual-verification ACs that are **staging-reachable** are the seed for `smoke-plan` → `staging-e2e-smoke` — flag them as such; truly human-only checks (visual UX, real-money flows) stay manual.

3. **[GATE] Contract surface check.** If the change reads or writes a field on any cross-service payload (RabbitMQ event, HTTP request/response, shared schema, gRPC message, websocket frame), verify the canonical contract doc (named in the repo's CLAUDE.md "Architecture Docs" section) lists the field:
   - Doc lists it and matches your usage — no action.
   - Doc exists but the field is missing or stale — update the doc in the same PR; docs that lag the wire contract erode the cross-PR consistency they exist to enforce.
   - No canonical doc exists — create one at `docs/architecture/<surface>.md`, follow sibling-doc format, link it from the repo's CLAUDE.md. A contract change landing without its doc update is a regression even when tests pass.

4. Save the matrix — its durable homes are the Phase 5 Linear comment and the PR body; chat gets the rollup counts only. It seeds Phase 6's PR body and is a *different artifact* from Phase 6 step 3's audit.

**End of Phase 3.5 — verify silently:** every AC has a row; every ❌ has a new test or documented manual steps; contract check done; matrix saved.

**[GATE] Render the Phase 3.5 status block** before starting Phase 3.6.

### Phase 3.6: Architectural-compliance self-review

For each in-scope repo:

1. **Re-read the repo's CLAUDE.md sections covering**: file-naming conventions, package / vertical-slice structure, architecture rules (layer dependency direction, "MUST not" rules), provider hierarchy / package ownership / port-vs-adapter placement, and comment discipline (density does not exceed the surrounding file's norm — matching a verbose neighbor file is not a license to exceed the repo's stated comment rules; no code comment references the ticket / incident / PR / dataset — those belong in the commit, PR, or solution doc; the single exception is Phase 3 step 7's `// TODO({{FOLLOW_UP_TICKET_ID}})` deferred-work marker).
2. **Cross-check against `${MONOREPO_ROOT}/docs/architecture.md`**: the stack's canonical pattern, cross-stack invariants (RabbitMQ routing-key shape, workspace_id scoping, structured-log fields), and the service's conformance-registry status (Canonical/Conforming going divergent is a regression; Status-pending gets its entry updated in this PR; Legacy/Exempt may diverge). Flag any divergence in the PR description with a one-line justification.
3. **Re-check the `docs/solutions/` Rules, cycle-context entries, and approved ARC SADs/ADRs** whose surface the diff touches. If the diff implements an approved SAD/ADR, the repo's architecture docs must reflect the implemented design in the same PR — ARC is the pre-build forum; repo docs are the post-build canon.
4. **Compare the diff line-by-line against 1–3.** Flag violations as blocking unless the user explicitly waives (record the waiver in the PR description).
5. **[ADVISORY] External reviewers**: choose per `references/reviewer-calibration.md` — the leadsales-* agents are skipped for backend Go / Laravel; the compound-engineering reviewers earn their keep in Phase 5's pass, so running them here too is usually redundant.
6. **[GATE] Render the Phase 3.6 status block** before starting Phase 4.

### Phase 4: Commit

For each in-scope repo (commit per repo, not in one batch — each has its own diff context and pre-commit hooks):

1. **Log any new decisions via `cycle-context` post.** Self-classify this run's work against the decision triggers: schema, contract, convention, fallback, scope cut, or an ADR-worthy tradeoff. When a trigger fires, quote it and invoke `Skill(skill: "cycle-context", args: "post {{TICKET_ID}}")` before staging — do not ask the user whether to post first; `cycle-context`'s own draft confirmation still applies. When no trigger fires, skip silently, and likewise when the ticket has no cycle context.
2. **[GATE] Stage only files related to this change.** Exclude pre-existing untracked files. Be specific with `git add` paths — never `git add -A`.
3. **[GATE] Invoke `/commit`** via `Skill(skill: "commit")`. Commit messages follow conventional-commit format with the ticket as scope and a bullet-list body: `type({{TICKET_ID}}): description` — this format binds on every commit. Its `/compound` step is gated on artifact change — the gate lives in the `/commit` skill: it fires only when the commit would create or substantively update a `docs/solutions/` doc or a CLAUDE.md Rule (no covering source can be quoted), and is skipped with a quoted reason naming the covering source otherwise. The same heuristic governs Phase 6 step 5's PR-level pass.
4. **[GATE] Honor `MANDATORY` directives in the repo's CLAUDE.md** before the commit lands (most common: extract a solution doc's Prevention Rule into CLAUDE.md).
5. **[GATE] Verify the commit actually landed**: `git log -1 --oneline` shows the new commit at HEAD. If a pre-commit hook blocked it, report and stop.

**[GATE] Render the Phase 4 status block** (commit SHAs in line 1 or Details) before starting Phase 5.

### Phase 5: Hand off

1. **[GATE] Do NOT invoke `/pr-create` by default.** Opening a PR pulls reviewers, fires CI, and creates externally-visible state. Phase 6 requires explicit user request.
2. **[CONDITIONAL] Independent review pass** for changes touching cross-service contracts, defensive branches, mirrored patterns, or anything where a hidden asymmetry could ship undetected: spawn `compound-engineering:review:architecture-strategist` and/or `compound-engineering:review:code-simplicity-reviewer` in parallel, per the verifier spawn contract and severity calibration in `references/reviewer-calibration.md`. Findings either become caveats in the hand-off comment or a small follow-up commit *before* it's posted. Skip only when the change is doc-only or a <20-line diff in a highly familiar path — never when defensive branches or pattern-mirroring are present.
3. **[GATE] Post the Implementation Status comment to the Linear ticket** via `mcp__linear-server__save_comment`. **Read `references/linear-comment-template.md` and fill it literally** — it carries the section structure, the one-canonical-comment edit-in-place rule, and the LLM-readable artifact rules. Monitoring queries follow `references/monitoring-queries.md` (category tag + trace validation, both mandatory). **[GATE] Self-verify before posting**: check every claim in the comment against its source — SHAs against `git log`, test results against the actual command output, coverage rows against the test files. LLM readers take the comment at face value and propagate it; wrong-but-confident text is the worst artifact to publish. **Do not ask the user to approve the comment text**: these comments are written for LLM readers, and the template plus this self-verification replaces human review — post directly and report the link in the status block. Ask only when self-verification finds a claim you cannot source. Skip the comment only if the work has no Linear ticket — then the chat hand-off is the sole record; flag this as a documentation gap.
4. **[GATE] Report the hand-off table in chat** (one row per repo: repo / branch / commit), plus a link to the Linear comment.
5. **[GATE] State the manual-verification rollup in chat**: one line — count of manual/staging-gated items + the Linear comment link. Do not re-render the steps.
6. **[CONDITIONAL on QA verification recording]** When a QA verification recording arrives (here or during Phase 6) and the test exercises network behavior, ask for the HAR + console JSON export — never infer network state from screen content (`references/lessons.md#screen-recording-har-ask`).

**End of Phase 5 — verify silently:** Linear comment posted with every template section (or skip documented); hand-off table covers every repo; rollup stated; no `/pr-create` invoked without request; HAR + console JSON requested for any network-exercising QA recording.

**[GATE] Render the Phase 5 status block.** Its `Next:` line states "stopped — Phase 6 awaits explicit request" unless the user already asked for PRs. **If the user has not asked for PR creation, stop here.**

### Phase 5.5: Iteration (feedback arrives post-handoff, pre-merge)

Re-enter without restarting:

1. **[CONDITIONAL on new code paths] Re-run Phase 1's prior-art batch** only when the feedback opens a code path the original search didn't cover; otherwise quote the prior search by reference.
2. **[GATE] Update the existing AC matrix in place** (new rows for iteration-introduced ACs) inside the same Linear comment. No parallel matrix.
3. **[GATE] Re-run Phase 3.6 against the modified diff** — the original review's conclusions do not transfer to changed code.
4. **[GATE] Phase 4 commit**, `/compound` gated on artifact change as always.
5. **[CONDITIONAL on user request] Loop forward through Phase 5 / 6.** The Linear comment gains an "Iteration log" bullet (intent, SHA, AC sub-rows addressed) — not a separate comment unless the iteration warrants a fresh top-level summary.

**Anti-pattern**: treating iteration as starting over. The plan, matrix, and Linear comment persist and extend; parallel artifacts diverge silently.

**[GATE] Render a Phase 5.5 status block** per iteration.

### Phase 6: Review & validate (only on explicit user request)

Trigger: the user asks to "create the PRs", "open PRs", "address comments", or "run the bench".

**[GATE] Read `references/phase-6-pr.md` in full and execute it.** It covers: PR creation per repo via the `pr-create` skill (plus the appended Phase-6 body sections), reuse of its `/ac` output, the per-PR test coverage audit (fresh-context verifier; delta over the Phase 3.5 matrix), the CRisPR review request per PR, the conditional PR-level `/compound`, the conditional benchmark run, the comment-resolution loop, and the final hand-off.

**[GATE] Render the Phase 6 status block** (PR URLs in Details) before stopping.

### Phase 7: Post-merge validation (only on explicit request, or for LLM-touching / production-traffic-touching changes)

Trigger: "validate in production", "smoke test", "run the dataset", "did it actually work", or the change altered LLM behavior, cross-service contracts, or production-traffic-bearing paths.

**[GATE] Read `references/phase-7-validation.md` in full and execute it.** It covers: the deployed-image precondition check, the mandatory `smoke-plan` → `staging-e2e-smoke` path (runbook authored here, executed by a fresh-context subagent), the conditional regression-dataset run, the conditional production-trace cross-check, the Linear update, and issue routing by scope.

**[GATE] Render the Phase 7 status block** before stopping.

The skill ends here. The work has been: implemented, reviewed pre-merge, merged, and validated against real traffic.
