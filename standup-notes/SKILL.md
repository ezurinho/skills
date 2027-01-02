---
name: standup-notes
description: Draft today's standup update from my recent commits, open pull requests and current branch. Use when the user asks for a standup, daily update or "what did I do yesterday".
allowed-tools: Bash(git *) Bash(gh *)
---

# Standup notes

## Data (collected before you read this)
- Current branch: !`git branch --show-current`
- My commits in the last 24 hours: !`git log --since="24 hours ago" --author="$(git config user.email)" --oneline --no-merges`
- Uncommitted changes: !`git status --short`
- My open pull requests: !`gh pr list --author "@me" --state open --json number,title,reviewDecision --jq '.[] | "#\(.number) \(.title) [\(.reviewDecision)]"'`

## Write

```
Yesterday: <outcomes from the commits, grouped>
Today: <next steps implied by the current branch, uncommitted work and open PRs>
Blockers: <PRs waiting on review for more than a day, or "none">
```

Outcomes, not activities ("fixed refund rounding", not "worked on refunds"). If a data line above is empty, do not invent content for it.
