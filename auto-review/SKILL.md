---
name: auto-review
description: Run a multi-agent code review on a set of changes, triage findings against real source code, spawn a dev agent to auto-fix clear issues, and prompt the user only for decisions that need human judgment. Use when the user asks to auto-review changes, run a multi-agent review, or review and fix a diff, branch, commit range, or PR.
---

# Auto Review

Orchestrate parallel specialist review subagents on a code change, verify and triage their findings against the real codebase, delegate clear-cut fixes to a dev subagent, and surface only genuine decisions to the user.

## Architecture

1. **Scope & Diff Gathering** (auto-detect, zero upfront friction)
2. **Parallel Blind Review** (read-only subagents with orthogonal lenses)
3. **Orchestrator Verification & Triage** (deduplicate, read real code, filter false positives, bucket findings)
4. **Dev Agent Auto-Fix & Verify** (write-enabled subagent fixes unambiguous `patch` items and runs checks)
5. **Report & Prompt User** (summarize fixes + checks, prompt only for `decision_needed` items)

---

## Step 1: Gather Diff & Context

Determine the review target automatically using this cascade (stop at the first match):

1. **Explicit target in prompt:** PR number/URL (via `gh pr diff`), commit SHA/range (`git diff <from>..<to>`), branch (`git diff <base>...HEAD`), file list, or pasted diff. Respect explicit mode keywords (`staged`, `uncommitted`, `branch diff`, `vs <branch>`).
2. **Recent conversation:** A branch, commit range, PR, or set of files just discussed or modified.
3. **Uncommitted changes:** Check `git status --porcelain`. If there are staged, unstaged, or untracked changes, build the diff using `git diff HEAD` plus `git diff --no-index /dev/null <file>` for untracked text files.
4. **Current branch vs default branch:** If the working tree is clean and HEAD is not on `main`/`master`, diff against the default branch (`git diff main...HEAD` or `master...HEAD`).
5. **Ask only if empty or ambiguous:** If none of the above yields a non-empty diff, ask the user what to review.

Also gather lightweight context (do not halt to ask for these):
- **Spec / intent:** If a spec, story file, issue, or PR description was provided or is already in the conversation, note its path or summary.
- **Project rules:** Check for repo instruction files (`AGENTS.md`, `GEMINI.md`, `CLAUDE.md`, `.cursorrules`) so the Conventions lens knows what exists.
- **Large diff check:** If the diff exceeds ~3,000 lines, warn the user and offer to chunk by directory/feature group before launching reviewers.

Do not halt for confirmation when the diff target is clear. Proceed straight to Step 2.

---

## Step 2: Launch Parallel Review Agents

Spawn review subagents **in parallel in a single turn** using your environment's subagent tool:
- Use a read-only / research subagent mode so reviewers can inspect files but cannot edit code.
- Inherit the current session's model capability so every reviewer runs at full strength.
- **Information asymmetry:** Do NOT pass your own hypotheses, prior conversation rationale, or severity hints to the reviewers. Give each reviewer only its lens instructions, the diff, and any lens-specific input (such as the spec path for the Spec Auditor).

### Always-on lenses (3)

Read the corresponding prompt template from `references/` and include its instructions in each subagent's `Prompt`:

1. **Edge Case & Deletion Hunter** (`Role: "Edge Case Reviewer"`): follow [lens-edge-cases.md](./references/lens-edge-cases.md).
2. **Adversarial & Design Reviewer** (`Role: "Adversarial Reviewer"`): follow [lens-adversarial.md](./references/lens-adversarial.md).
3. **Project Rules & Conventions Reviewer** (`Role: "Conventions Reviewer"`): follow [lens-conventions.md](./references/lens-conventions.md). Pass the list of discovered repo instruction files (if any).

### Conditional lenses (spawn only when triggered)

4. **Spec / Acceptance Auditor** (`Role: "Spec Auditor"`): spawn ONLY if a spec, story, issue, or PR description is available. Follow [lens-spec-auditor.md](./references/lens-spec-auditor.md) and pass the spec path/text.
5. **Security & Performance Reviewer** (`Role: "Security & Perf Reviewer"`): spawn ONLY if the diff touches auth/permissions/crypto, database queries, API/network boundaries, untrusted input parsing, shell execution, or hot loops/large data pipelines. Follow [lens-security-perf.md](./references/lens-security-perf.md).

Stop calling tools after launching the subagents and wait for all of them to report back.

**Failure handling:** If a subagent fails, times out, or returns unparseable output, record it in `failed_lenses` and continue with the completed lenses. Never declare a "clean review" if any lens failed without noting the gap.

---

## Step 3: Orchestrator Verification & Triage

Once all review agents have returned, act as a **skeptical judge** before deciding anything:

1. **Normalize & Deduplicate:**
   - Combine all findings into a single list with: `id`, `sources` (e.g., `edge`, `adversarial`, `edge+conventions`), `location` (`file:line`), `title`, `detail`, and `suggested_fix`.
   - Merge duplicates pointing to the same root cause. Keep the most concrete `file:line` and preserve unique details from each lens. Multi-lens agreement is a strong signal.

2. **Verify against real source code (mandatory):**
   - For every surviving finding, open the actual file around `location` and inspect surrounding code, types, callers, and guards outside the diff hunk.
   - Actively try to disprove the finding: Is it already handled by a caller, framework invariant, or strict type? Is it unreachable dead code? Is it an intentional project behavior?
   - Disregard any severity labels a reviewer may have invented; judge impact strictly from real reachability and user/system consequence.

3. **Route each finding into exactly one bucket:**
   - **`patch`** (auto-fix): High-confidence, in-scope issue with a single unambiguous, low-risk fix. Examples: real logic bug, missing null/bounds guard, broken contract from a deletion, clear violation of an explicit `AGENTS.md`/`GEMINI.md` rule, leftover debug/dead code introduced by the diff.
   - **`decision_needed`** (prompt user): Genuine issue or trade-off where the right fix depends on user intent. Examples: product/UX behavior choice, architectural direction, breaking public API change, risky multi-file refactor, ambiguous spec requirement, or a finding where two valid approaches exist.
   - **`defer`** (note, do not touch): Real pre-existing issue in untouched code that was not caused by this diff.
   - **`dismiss`** (drop): False positive, already guarded elsewhere, speculative "what if", or generic style nitpick not backed by a project rule. Track the dismissed count for the summary.

**Guardrail:** When in doubt between `patch` and `decision_needed`, choose `decision_needed`. Never silently make product, UX, or breaking-API decisions.

---

## Step 4: Spawn Dev Agent for `patch` Findings

- If there are **zero** `patch` findings, skip this step and go to Step 5.
- If there are one or more `patch` findings, spawn a single write-enabled dev subagent (Role: `Review Fixer`, inheriting the current model) with:
  - The instructions in [dev-fixer.md](./references/dev-fixer.md).
  - The exact verified list of `patch` findings (`location`, `title`, `detail`, and expected fix).
  - Any relevant project rules (`AGENTS.md`, `GEMINI.md`, `CLAUDE.md`, etc.) the fixer must obey.
  - Explicit instruction to run the repo's relevant verification checks (typecheck, lint, build, or targeted tests) after applying fixes.

Wait for the dev agent to finish and inspect its report. If a fix failed verification or turned out to be riskier than expected, move that item to `decision_needed` and explain what happened.

---

## Step 5: Report & Prompt User

Present a concise, scannable summary:

1. **Review Summary:** Target reviewed, diff stats, lenses run (plus any failed lenses), and counts (`fixed`, `decision_needed`, `deferred`, `dismissed`).
2. **Auto-Fixed by Dev Agent** (if any): Bullet list of each fix with file/line references, plus the exact verification commands run and their results.
3. **Needs Your Attention** (if any `decision_needed` items exist):
   - For each item: concise title, file/line reference, why it matters, concrete options, and your recommendation.
   - Ask the user how they want to resolve these items. If the user responds with decisions that require code changes, resume or spawn the `Review Fixer` subagent to apply those chosen fixes and re-verify.
4. **Deferred** (if any): Compact list of pre-existing issues noticed outside this diff's scope.
5. If everything is clean or fixed with no open decisions, state that clearly and offer to run a second review pass if the user wants one.
