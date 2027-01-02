---
name: ci-fix
description: Diagnose a failed CI run and propose a fix
disable-model-invocation: true
allowed-tools: Bash, Read, Grep, Glob, Agent, AskUserQuestion
---

Diagnose a failed CI run and propose a fix for approval.

## Arguments

- A GitHub Actions run URL (e.g., `https://github.com/Leadsales/leads-service/actions/runs/123456789`)
- Or no argument — uses the latest failed run on the current branch

## Phase 1: Pull failure logs

1. If a URL was provided, extract the run ID from it
2. If no URL was provided, find the latest failed run on the current branch:
   ```bash
   gh run list --branch $(git branch --show-current) --status failure --limit 1
   ```
3. Pull the failed job logs:
   ```bash
   gh run view <run-id> --log-failed
   ```
4. Get the run summary to identify which jobs/steps failed:
   ```bash
   gh run view <run-id>
   ```

## Phase 2: Diagnose

1. Identify the specific error from the logs (test failure, lint error, build error, type error, etc.)
2. Get the recent commits on the branch to understand what changed:
   ```bash
   gh run view <run-id> --json headSha,headBranch
   git log --oneline <base-branch>..HEAD
   ```
3. Read the failing code referenced in the error logs
4. Cross-reference the error with the recent changes to identify the root cause
5. Check the project's CLAUDE.md for known testing gotchas or CI-specific notes

## Phase 3: Propose fix

Present the diagnosis to the user:

```
## CI Failure Diagnosis

**Failed job:** <job name>
**Failed step:** <step name>
**Error:** <error message>

### Root cause
<explanation of why it failed, referencing specific code>

### Proposed fix
<description of the fix in 3-5 bullet points>
```

Use AskUserQuestion to ask:
- **Implement the fix** — proceed to write the code changes
- **More context** — investigate further before fixing
- **Cancel** — stop here

## Phase 4: Implement (only if approved)

1. Implement the fix following the project's CLAUDE.md conventions
2. Run the project's test suite locally to verify the fix
3. If tests pass, stage the changes and inform the user the fix is ready to commit
4. Do not commit — let the user invoke `/commit` when ready
