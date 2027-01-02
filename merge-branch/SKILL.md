---
name: merge-branch
description: Merges one git branch into another after simulating conflicts and consulting on business-logic clashes. User-invoked via /merge-branch. Opens a PR when the destination cannot be pushed.
disable-model-invocation: true
---

# merge-branch

Bring `source` into `destination` without dropping destination product behaviour. Consult before resolving business-logic conflicts. If `destination` cannot be pushed, deliver through a new branch and a PR.

## Branches

- **source:** the branch the user named. Default `origin/master`.
- **destination:** the branch the user named. Default the current branch.
- **protected:** a branch the user cannot push, including `ci/staging` and `master` when that is the case. Delivery is a new branch plus PR into `destination`.

Fetch first:

```bash
git fetch origin <source> <destination>
```

Compare `origin/<destination>` with `origin/<source>` (or the local refs if the user named local branches). Report how many commits each side has that the other lacks.

## Inspect before merging

Do not start `git merge` yet.

1. `git status`. Note uncommitted files. Leave them in place. If any dirty file is also changed by the incoming merge, stop and ask.
2. List commits on source that destination lacks, and files changed on both sides since the merge-base.
3. Simulate the merge without touching the working tree:

```bash
git merge-tree --write-tree origin/<destination> origin/<source>
```

4. Classify every overlapping file:
   - **mechanical:** imports, helpers, formatting, or one side only added a function the other does not have. Keep both.
   - **business logic:** user-visible behaviour, permissions, menu flags, field meaning, workflow gates, or an auto-merge that would silently change destination behaviour.

Git can auto-merge a file and still change product behaviour. Treat that as a business-logic conflict.

## Consult

If any business-logic item exists, stop and ask. For each item state:

- what destination does now
- what source would change
- what the auto-merge would keep
- a recommended choice

Wait for the answers. Do not merge while those questions are open.

If every overlap is mechanical, say so in a few lines and continue when the user already asked to merge.

## Merge

```bash
git merge origin/<source> --no-edit
```

Resolve conflicts with the user's choices. Typical keep-both: destination helpers and aliases stay; source bugfixes and new helpers come in.

After resolving:

- no conflict markers remain
- destination-only product flags still match the consult answers
- source fixes the user accepted are present

Finish the merge commit. Author and committer come from this machine's `git config`. Leave `GIT_AUTHOR_*` and `GIT_COMMITTER_*` unset. Do not change git config.

## Deliver

If `destination` is protected, or the user cannot push it:

1. If the tree is dirty and the user asked to include that work, commit it. Otherwise leave it uncommitted and say so.
2. Create `chore/merge-<source>-into-<destination>` from the merge result.
3. Push that branch.
4. Open the PR into `destination` with `/drop-pr`. Read and follow [../drop-pr/SKILL.md](../drop-pr/SKILL.md).

If `destination` is not protected and the user asked only to merge, stop after the merge commit. Push only when asked.

## Done

Reply with:

- source and destination
- business-logic choices that were applied
- merge commit
- PR URL when delivery used a branch

Keep it short. No file-by-file recap.
