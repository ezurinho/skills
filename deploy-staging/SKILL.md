---
name: deploy-staging
description: Deploy the current branch to the staging environment and run smoke tests.
disable-model-invocation: true
argument-hint: "[branch]"
---

# Deploy to staging

Branch: `$ARGUMENTS` (default: current branch from `git branch --show-current`).

1. Confirm the working tree is clean and the branch is pushed (`git status`, `git log origin/<branch>..<branch>`). Stop if not.
2. Confirm CI passed for the branch head: `gh run list --branch <branch> --limit 1`. Stop if it failed or is running.
3. Trigger the deploy workflow: `gh workflow run deploy-staging.yml -f ref=<branch>`.
4. Watch it: `gh run watch` on the new run. Report failures with the failing step's log (`gh run view <id> --log-failed`).
5. Run smoke tests: `npm run smoke -- --base-url https://staging.internal.example`.
6. Report: commit deployed, workflow run URL, smoke test result.

Never deploy to production from this skill.
