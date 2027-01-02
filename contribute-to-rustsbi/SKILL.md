---
name: contribute-to-rustsbi
description: Prepare, review, split, or reword focused commits for rustsbi/rustsbi and related RustSBI community repositories. Use when drafting RustSBI commit messages, checking English header/body/footer format, choosing a scope or Conventional Commit type, adding DCO sign-off and issue references, updating per-module CHANGELOG files, or auditing a branch before a pull request. Do not use as the sole authority when a target repository declares a newer local policy.
---

<!-- SPDX-License-Identifier: MIT OR MulanPSL-2.0 -->

# Contribute to RustSBI

Prepare an atomic, reviewable RustSBI contribution and a commit message that can
serve as useful project history. Inspect and advise by default; create, amend,
rebase, or push commits only when the user authorizes that mutation.

## Establish the Applicable Policy

1. Identify the target repository, base branch, changed modules, and whether the
   work is already committed or published.
2. Read repository-local contribution instructions, `CHANGELOG.md` files, CI,
   and recent accepted commits. Treat a newer repository-local rule as the
   authority and report any difference from this skill.
3. Inspect the complete diff and untracked files. Preserve unrelated user work,
   and do not stage it merely to make the tree clean.
4. Load [references/commit-message-rules.md](references/commit-message-rules.md)
   before drafting or reviewing a message.

## Build One Complete Commit

- Make each commit solve one logical problem completely. Split unrelated fixes,
  formatting, dependency updates, or refactors into separate commits when they
  can stand alone.
- Keep required tests, documentation, and migration notes with the behavior they
  validate or explain.
- For `rustsbi/rustsbi`, update the corresponding module's `CHANGELOG.md` for
  every change under that module unless the current repository policy explicitly
  differs.
- Verify the staged diff, not only the working-tree diff. Never infer that a
  generated, vendored, or lock file belongs in the commit without inspecting it.

If the existing changes cannot form an atomic commit without discarding or
rewriting user work, explain the boundary and stop before changing history.

## Draft the Message

Use this structure:

```text
scope-or-type: imperative subject

Explain what prompted the change, why it matters, and how this commit addresses it.

Refs: issue-or-primary-reference
Signed-off-by: configured contributor identity
```

Apply all of these rules:

- Write the entire message in English.
- Use `scope: subject` or `type(scope): subject`; select the narrowest accurate
  scope from the changed module rather than guessing from a filename alone.
- Keep the subject imperative, normally lowercase, without a trailing period;
  prefer at most 50 characters and never exceed 72 characters.
- Leave a blank line after the header and before the footer. Include a meaningful
  body for a commit submitted directly to the project.
- Keep every line at 100 characters or fewer.
- Add `Signed-off-by` through `git commit -s`. Use the contributor's configured
  name and email; never invent or silently replace their identity.
- Use `Fix:` for a fixed issue, `Refs:` for supporting references, and `!` or a
  `BREAKING CHANGE:` footer for an incompatible change.

Do not claim tests, compatibility, performance, or issue resolution that the diff
and available evidence do not establish.

## Execute Only the Authorized Operation

- For a draft or review request, return the proposed message and findings without
  changing Git state.
- For a requested commit, inspect the staged paths, obtain a valid configured
  identity, and use the sign-off option. Stage only paths in the agreed scope.
- Amend, split, reorder, or squash history only when explicitly requested. Check
  whether commits are published before rewriting them.
- Do not push, open a pull request, or notify maintainers unless the user asks.

## Validate Before Handoff

Read and follow
[references/pre-commit-checklist.md](references/pre-commit-checklist.md). At a
minimum, inspect the final commit diff and message, check line lengths and
sign-off, confirm required changelog coverage, and run the strongest relevant
repository checks that are available.

Report the resulting commit ID only after a commit exists. If no commit was
requested, clearly label the message as a draft.
