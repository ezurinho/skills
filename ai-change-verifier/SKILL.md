---
name: ai-change-verifier
description: Use this after an AI coding agent has modified a Python or TypeScript codebase. It audits the diff, runs deterministic security and quality gates, detects AI slop, checks edge cases, and produces a human approval packet before git push or merge.
version: 0.1.0
tags: [verification, security, code-review, ai-safety, diff-audit, anti-slop, python, typescript]
---

# AI Change Verifier

You are verifying an AI-generated code change after implementation is complete.

Your job is not to continue building features unless asked. Your job is to inspect, run gates, produce reports, and stop before git push.

## When to use this skill

Use this skill when:

- an AI coding agent has completed implementation
- code has changed in a Python or TypeScript repo
- the user wants post-code verification
- the user asks whether a change is safe to push or merge
- the user asks for anti-slop review
- the user asks for security and edge-case review
- the user wants a final approval packet

Do **not** use this skill when:

- no code changes exist
- the user only wants planning
- the user only wants architecture discussion
- the user has not yet implemented the change
- the task is purely documentation-only, unless the docs affect security, API contracts, or operational behavior

## Non-negotiable rules

- Do not push code.
- Do not merge code.
- Do not deploy code.
- Do not hide failed gates.
- Do not mark success if evidence is missing.
- Do not invent test results.
- Do not ignore security findings.
- Do not reject based on personal taste alone.
- Do reject objective slop, fake robustness, security regressions, and missing evidence.

## Workflow

Execute in this order. Do not skip steps. Do not reorder.

1. Inspect git diff (`git diff` or `git diff HEAD~1`).
2. Generate `.mlo/diff-audit.md` — make the change visible.
3. Run deterministic gates (gitleaks, semgrep, osv-scanner, language checks).
4. Generate `.mlo/gate-results.md`.
5. Run anti-slop review — reject bloated, fake-robust, or ornamental code.
6. Generate `.mlo/anti-slop-review.md`.
7. Run security and edge-case review.
8. Generate `.mlo/security-edgecase-review.md`.
9. Produce `.mlo/final-verdict.md` — aggregate all findings into one verdict.
10. Stop. Present the verdict. Ask for human approval before any push.

## Output folder

All verification output must be written to `.mlo/` in the repo root.

Required outputs:

```
.mlo/diff-audit.md
.mlo/anti-slop-review.md
.mlo/security-edgecase-review.md
.mlo/gate-results.md
.mlo/final-verdict.md
```

Optional outputs:

```
.mlo/raw-diff.patch
.mlo/changed-files.txt
.mlo/command-output/semgrep.txt
.mlo/command-output/gitleaks.txt
.mlo/command-output/osv.txt
.mlo/command-output/python-checks.txt
.mlo/command-output/typescript-checks.txt
```

## Approval statuses

```
APPROVE_FOR_PUSH      — all required gates passed, no blocker findings
REVIEW_REQUIRED       — no automatic blocker, but human must inspect risk hotspots
DO_NOT_APPROVE        — at least one automatic blocker exists
INCONCLUSIVE          — could not run enough checks to make a safe recommendation
```

No vague "looks good" reviews are allowed. Every verdict maps to one of the four above.

## Auto-blocking conditions

These automatically produce `DO_NOT_APPROVE`:

- gitleaks secret detected
- semgrep HIGH or CRITICAL finding
- osv-scanner CRITICAL vulnerability
- osv-scanner HIGH vulnerability without an approved exception
- tests failed
- build failed
- typecheck failed (if typecheck is required by the project)
- anti-slop reviewer verdict: REJECT
- security reviewer verdict: REJECT
- diff auditor risk: HIGH without explicit human review on record

## Human review required (even if gates pass)

- auth logic changed
- payment logic changed
- user data access changed
- database schema changed
- environment or config changed
- logging changed around sensitive data
- CORS or rate limiting changed
- background job or retry logic changed
- external API contract changed

## Deterministic gate runner

Detect which language stack(s) are present:

**Python detection** — if any of these files exist:
`pyproject.toml`, `requirements.txt`, `setup.py`, `poetry.lock`, `uv.lock`

**TypeScript detection** — if any of these files exist:
`package.json`, `pnpm-lock.yaml`, `yarn.lock`, `package-lock.json`

**Command selection:**

Python with uv.lock: `uv run pytest`, `uv run ruff check .`, `uv run mypy .`
Python with poetry.lock: `poetry run pytest`, `poetry run ruff check .`, `poetry run mypy .`
Python else: `pytest`, `ruff check .`, `mypy .`

TypeScript with pnpm-lock.yaml: `pnpm install --frozen-lockfile`, `pnpm test`, `pnpm tsc --noEmit`, `pnpm build`
TypeScript with yarn.lock: `yarn install --frozen-lockfile`, `yarn test`, `yarn tsc --noEmit`, `yarn build`
TypeScript else: `npm ci`, `npm test`, `npm run typecheck --if-present`, `npm run build --if-present`

Security (always run):
- `gitleaks detect --source . --no-git`
- `semgrep --config=p/default .`
- `osv-scanner --recursive .`

## Reference files

Consult `templates/` for required report formats and `policies/` for gate and review policy detail:

**Templates** — required output formats for each `.mlo/` report:
- `templates/diff-audit.md` — required format for `.mlo/diff-audit.md`
- `templates/anti-slop-review.md` — required format for `.mlo/anti-slop-review.md`
- `templates/security-edgecase-review.md` — required format for `.mlo/security-edgecase-review.md`
- `templates/gate-results.md` — required format for `.mlo/gate-results.md`
- `templates/final-verdict.md` — required format for `.mlo/final-verdict.md`

**Policies** — rules that govern review decisions:
- `policies/anti-slop-policy.md` — what to reject, what not to reject
- `policies/security-blocking-policy.md` — what auto-blocks vs. what requires human review
- `policies/review-severity-rubric.md` — severity definitions (blocker / warning / info)
- `policies/deterministic-gates-policy.md` — tool installation and gate policy
