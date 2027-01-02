---
name: git-rescue
description: Diagnoses and safely recovers from git mistakes such as a bad commit, wrong branch, lost commits, botched rebase or merge, detached HEAD, or a leaked secret. Use when the user says git is broken, they "messed up", need to undo something, or lost work.
---

# Git Rescue

Recover without making things worse. Almost nothing in git is truly lost for ~90 days: `git reflog` remembers where every branch pointed.

## First, do no harm

1. Diagnose before acting:
   ```bash
   git status
   git log --oneline --graph --decorate -20 --all
   git reflog -20
   git stash list
   ```
2. Before any destructive command (`reset --hard`, `rebase`, `push --force`, `branch -D`, `clean -fd`, `checkout -- .`), create a safety net and tell the user how to return to it:
   ```bash
   git branch rescue/backup-$(date +%Y%m%d-%H%M%S)
   ```
   Uncommitted work is **not** protected by that branch; stash or commit it first (`git stash push -u -m rescue`).
3. Explain what you're about to run and why, then run it. Ask first if it rewrites history that has already been pushed to a shared branch.

## Recipes

| Situation | Fix |
|-----------|-----|
| Fix the last commit's message or add a forgotten file (not pushed) | `git add <file>` then `git commit --amend` |
| Undo last commit, keep the changes | `git reset --soft HEAD~1` |
| Undo a commit that is already pushed | `git revert <sha>` (never rewrite shared history) |
| Committed on the wrong branch | `git branch <right-branch>` then `git reset --hard HEAD~N` on the wrong one (after the backup branch), then `git switch <right-branch>` |
| Lost commits after reset/rebase | find the sha in `git reflog`, then `git branch recovered <sha>` |
| Deleted a branch | `git reflog` or `git fsck --lost-found` for the tip sha, then `git branch <name> <sha>` |
| Rebase/merge going badly | `git rebase --abort` / `git merge --abort` |
| Finished a rebase and regret it | `git reset --hard ORIG_HEAD` (or the pre-rebase entry in `git reflog`) |
| Detached HEAD with new commits | `git switch -c <new-branch>` |
| Dropped a stash | `git fsck --no-reflogs \| grep commit` then `git show <sha>` to find it, `git stash apply <sha>` |
| Pulled and got an unwanted merge commit | `git reset --hard ORIG_HEAD`, then `git pull --rebase` |
| Remove a file from git but keep it on disk | `git rm --cached <file>` and add it to `.gitignore` |

## Leaked secret

1. **Rotate the credential first.** Once pushed, assume it is compromised; rewriting history does not un-leak it.
2. Then remove it from history with `git filter-repo --invert-paths --path <file>` (or `--replace-text`), which rewrites every commit. This requires a force push and every collaborator must re-clone; confirm with the user before doing it.
3. Add the file pattern to `.gitignore` and suggest a pre-commit secret scanner.

## Force pushing

Only when the user agrees, and only with a lease so you never overwrite someone else's work:

```bash
git push --force-with-lease origin <branch>
```

Never force push `main`/`master` or other protected branches without an explicit request.

## Finish

Show `git log --oneline --graph -10` and `git status` so the user can see the repository is in the expected state, and mention the backup branch name so they can delete it once satisfied.
