---
name: git-history-surgery
description: Enforces plan-verify-execute discipline for complex git history operations. Use this skill whenever the user asks to rebase, squash, fixup, reorder, reword, split, or drop commits — any operation that rewrites history across 2+ commits. Also triggers for cherry-pick sequences, "clean up the history", "tidy up commits", or reorganizing commits before a PR. Do NOT use for simple commits, amend, single cherry-pick, revert, merge conflict resolution, or branch operations. This skill prevents the common failure mode of jumping into git commands without planning, which causes unintended side effects like resetting too far back or mixing files across commits.
---

# Git History Surgery

This is a rigid process skill. Follow every phase in order. Do not skip steps.

The problem this solves: when rewriting git history, jumping into commands without a full plan leads to unintended side effects — resetting too far, mixing file changes across commits, losing track of which changes belong where. The fix is simple: plan the whole transformation first, get approval, then execute one step at a time with verification.

## Phase 1: Pre-Flight

Before running ANY git command:

**1. Snapshot current state**
- Run `git log --oneline --graph` for the commit range in scope
- For each commit, run `git show --stat <hash>` to list files touched
- Present this to the user as "Current State"

**2. Describe the desired end state**
- Infer from the user's request what the history should look like after
- Be explicit: "N commits, in this order, with these messages, containing these files"
- Not "clean up the history" — but "3 commits: X (files a,b), Y (files c,d), Z (file e)"
- Present to the user for confirmation before proceeding

**3. Flag overlapping files**
- Identify files that appear in multiple commits within the range
- These are danger zones — note which changes belong to which end-state commit
- If a file has changes destined for different commits, call this out explicitly

**4. Create a backup branch**
- `git branch backup-surgery-$(date +%Y%m%d-%H%M%S)`
- Capture the exact branch name — you'll need it for verification and rollback
- This must happen before any destructive command

## Phase 2: Plan

**5. Write the step-by-step command plan**
- Each step: the exact git command, then what the state should look like after (commit count, HEAD position, staging area, working tree)
- Steps are numbered and sequential

**6. Replace interactive commands with non-interactive equivalents**
- You cannot run `git rebase -i`, `git add -i`, or other interactive commands
- Common substitutions:
  - Squash: `git reset --soft <target>` then `git commit`
  - Reorder: `git reset --hard <base>` then `git cherry-pick` in desired order
  - Split: `git reset HEAD^` then stage/commit subsets of files
  - Drop: `git rebase --onto <parent-of-drop> <drop-commit> <branch>`
- If you cannot find a non-interactive equivalent for a step, STOP and tell the user: "I need an interactive git command for step N which I can't execute. I'd need a non-interactive alternative to proceed."

**7. Present plan to user for approval**
- Show: Current State -> Plan Steps -> Expected End State
- Do NOT execute until the user confirms

**Compound requests** (e.g., "squash A+B and also reorder X+Y"): treat as sequential independent operations, each with its own backup and plan.

## Phase 3: Execute

**8. One command at a time**
- Run exactly one command from the plan
- After each: `git log --oneline` and `git status`
- Verify the state matches the plan's prediction for that step
- Only then proceed to the next step

**9. If state diverges from plan — STOP immediately**
- Do not try to "fix it" with extra commands
- Report: "Expected [X] after step N, but got [Y]"
- If a cherry-pick or rebase hits a conflict: present the conflicting files to the user. Do not resolve automatically — the user decides.
- Options: (a) abort and reset to backup, (b) resolve with user guidance, (c) revise the plan
- Never proceed past a divergence without explicit user approval

## Phase 4: Verify

**10. Compare final state to desired end state**
- `git log --oneline --graph` — does the structure match?
- `git diff <backup-branch>..HEAD` — cumulative changes should be identical to the original (unless commits were intentionally dropped)

**11. Report and clean up**
- Show final commit log
- Note any differences from backup
- Ask user if satisfied; if yes, delete the backup branch
