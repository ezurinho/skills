---
name: gen-pr-description
description: Trigger this Skill whenever a user needs a Pull Request description drafted from commit messages, git log output, diff summaries, or a branch's commit history. Use it for phrases such as “draft a PR description,” “write a pull request summary,” “generate PR from commits,” “what should my PR description say,” “summarize these commits into a PR,” “create a PR template for this branch,” or “pull request body from git log.” The Skill reads commit messages from a branch, classifies changes by type and impact, extracts key details from commit bodies, and produces a structured PR description with sections for summary, changes, testing, screenshots, breaking changes, and checklist. It should surface what reviewers need to know, flag risky or incomplete areas, and adapt to the target platform (GitHub, GitLab, Bitbucket). Not used for generating commit messages, managing PR approvals or merges, or writing release notes. Do not use it when the user only wants to push code or view the diff.
---

# PR Description Drafter

Users provide commit history, a branch name, or a reference to a branch with multiple commits. This Skill reads the commits, classifies changes, extracts key details, and produces a structured Pull Request description ready to paste into GitHub, GitLab, or Bitbucket.

## When to Use This Skill

Use this Skill when the user asks questions such as:

- "Draft a PR description for this branch"
- "Write a pull request summary from these commits"
- "Generate a PR description"
- "Summarize the commits on this branch"
- "What should my PR description say?"
- "Create a PR template"
- "Pull request body for this feature"
- "Build a PR from the git log"

Do not use this Skill when the user only wants to push changes, merge branches, review code, or when no commit history is provided.

## Core Workflow

### 1. Collect the Source Data

Accept input in one of these forms:

| Input | Command |
|-------|---------|
| Commits on a branch | `git log main..HEAD --oneline` or `git log origin/main..HEAD` |
| Last N commits | `git log -n 10 --format="%h %s%n%b"` |
| Specific commit range | `git log <base>..<head>` |
| Raw commit messages | User-pasted commit log |
| Diff + commits | `git diff origin/main...HEAD --stat` + `git log` |

Run the appropriate `git log` command if the user has not provided the output.

### 2. Parse and Classify Commits

For each commit, extract:

| Field | Example |
|-------|---------|
| Hash | `a1b2c3d` |
| Subject | `feat(auth): add OAuth2 login flow` |
| Body | Explanation of what and why |
| Type | `feat`, `fix`, `refactor`, `chore`, `docs`, `test`, etc. |
| Scope | `auth`, `api`, `billing` |
| Breaking? | Yes / No |

Group commits by type and scope.

### 3. Summarize the High-Level Changes

From the grouped commits, extract:

| Summary Element | Source |
|-----------------|--------|
| What was built or fixed | Commit subjects and bodies |
| Why it matters | Commit bodies, issue references |
| How it works (briefly) | Commit bodies, architectural notes |
| What changed structurally | Refactor, rename, or move commits |
| What reviewers should focus on | Risky, large, or complex commits |
| What is out of scope | Commits that reference future work |

### 4. Generate the PR Description

Structure the PR with these sections:

| Section | Required | Content |
|---------|----------|---------|
| Summary | Yes | 2-4 sentences describing the change and why. |
| Changes | Yes | Bullet list of what was changed, grouped by area. |
| Motivation / Context | Recommended | Issue links, user feedback, technical rationale. |
| How to Test | Recommended | Steps to verify the change works. |
| Screenshots / Recordings | If applicable | Before/after UI screenshots. |
| Breaking Changes | If applicable | What breaks and how to migrate. |
| Dependencies | If applicable | PRs or releases this depends on. |
| Checklist | Optional | A reviewer checklist (tested, linted, docs updated). |
| Related Issues | Optional | Links to issues that are closed or related. |

### 5. Adapt for the Platform

| Platform | Format Notes |
|----------|-------------|
| GitHub | Markdown, `Closes #123`, task lists with `- [ ]`, collapsible sections with `<details>`. |
| GitLab | Markdown, `Closes #123`, GitLab-specific quick actions. |
| Bitbucket | Markdown, fewer platform-specific features. |
| Azure DevOps | Markdown, work item links with `AB#123`. |

## Output Template

```markdown
## PR Description: <Feature or Fix Title>

### Summary

<2-4 sentences: what this PR does, why it matters, and the high-level approach.>

### Changes

- **<Area>**: <what changed>
  - <detail>
- **<Area>**: <what changed>
  - <detail>

### Motivation

<Why this change is needed. Link to issues, user feedback, or tech debt.>

Closes #<issue-number>
Related to #<issue-number>

### How to Test

1. <Step 1>
2. <Step 2>
3. <Expected result>

### Screenshots / Recordings

| Before | After |
|--------|-------|
| <screenshot> | <screenshot> |

### Breaking Changes

<If applicable, describe what breaks and migration steps.>

**Migration**:
- <step>
- <step>

### Dependencies

- Depends on: #<PR-number> (merged: <yes/no>)
- Blocks: #<PR-number>

### Checklist

- [ ] Code compiles and builds without errors
- [ ] Tests pass locally and in CI
- [ ] Linting passes
- [ ] No new warnings
- [ ] Related documentation updated
- [ ] Breaking changes documented in CHANGELOG
- [ ] Self-review complete
```

## Commit-to-PR Mapping

| Commit Pattern | PR Section |
|---------------|------------|
| `feat(scope): description` | Changes, Summary |
| `fix(scope): description` | Changes, Related Issues |
| `refactor(scope): description` | Changes (refactor section) |
| `docs(scope): description` | Changes (docs section) |
| `test(scope): description` | Changes (tests section), How to Test |
| `chore(scope): description` | Changes (chore section) |
| `BREAKING CHANGE:` in body | Breaking Changes section |
| `Closes #123` / `Fixes #456` | Related Issues |
| `Co-authored-by:` | Footer or acknowledgment |
| WIP commits | Omit from Changes; summarize intent |

## Reviewer Guidance

Automatically flag for reviewers:

| Signal | Note to Add |
|--------|------------|
| Commit touches 10+ files | "Large diff — focus review on the core logic in `<files>`." |
| Commit adds a migration | "Includes a database migration. Review the migration carefully." |
| Commit changes authentication or permissions | "Changes auth/permissions — verify security implications." |
| Commit has `BREAKING CHANGE` | "This is a breaking change. Ensure migration steps are clear." |
| Commit adds a new dependency | "New dependency added: `<package>`. Review the license and size impact." |
| Commit touches CI/CD | "CI/CD changes — verify the pipeline runs correctly." |
| No test commits present | "No test files were changed. Consider adding tests for the new behavior." |

## Common Pitfalls

### Pitfall 1: Copying Commit Subjects Verbatim

Bad:

```markdown
## Changes
- feat(auth): add OAuth2 login flow
- fix(auth): fix typo in OAuth2 login flow
- fix(auth): fix another typo
```

Good (summarized):

```markdown
## Changes
- **Auth**: Added OAuth2 login flow with support for Google and GitHub providers.
  - Includes token refresh and session persistence.
  - Several minor corrections were applied during development.
```

### Pitfall 2: Missing Testing Instructions

Bad:

```markdown
## How to Test
Run the tests.
```

Good:

```markdown
## How to Test
1. Pull the branch and run `npm install`.
2. Set `OAUTH_GOOGLE_CLIENT_ID` and `OAUTH_GOOGLE_CLIENT_SECRET` in `.env`.
3. Start the dev server and visit `/login`.
4. Click "Sign in with Google" and complete the OAuth flow.
5. Confirm you are redirected to `/dashboard` with a valid session.
6. Run `npm test -- --testPathPattern=auth` and confirm all tests pass.
```

### Pitfall 3: Omitting Breaking Changes

Bad:

```markdown
## Changes
- Updated the user endpoint response format.
```

Good:

```markdown
## Breaking Changes

The `GET /api/users/:id` response no longer includes the `fullName` field.
Use `displayName` instead.

**Migration**:
- Update any client code that reads `fullName` to read `displayName`.
- If you cache user responses, invalidate the cache after deploying.
```

### Pitfall 4: Leaving WIP Commits in the Description

Bad:

```markdown
- WIP: started OAuth flow
- WIP: almost working
- WIP: fixed the thing
- feat(auth): add OAuth2 login flow
```

Good:

```markdown
- **Auth**: Added OAuth2 login flow with Google and GitHub providers.
```

Squash or summarize WIP commits. The PR description should reflect the final change, not the development journey.

## Quick Reference

| Commit Count | Strategy |
|-------------|----------|
| 1 commit | Use the commit subject as the PR title. Expand the body into the PR description. |
| 2-5 commits | Group by area. List changes. Write a 2-3 sentence summary. |
| 6-15 commits | Group by area and type. Prioritize what the reviewer needs to know. |
| 16+ commits | Summarize at a feature level. Link to issues. Consider squashing before review. |

| Platform | Special Markup |
|----------|---------------|
| GitHub | `Closes #123`, task lists `- [ ]`, `<details>` collapsible, ````suggestion` code suggestions |
| GitLab | `Closes #123`, `/assign`, `/label`, `/merge` quick actions |
| Bitbucket | `Closes #123`, `**bold**` and bullet lists only |

## References

| Reference | When to Read |
|-----------|--------------|
| `references/pr-templates.md` | When you need ready-to-use PR description templates for features, fixes, refactors, and hotfixes. |
| `references/examples.md` | When you need full worked examples of PR descriptions generated from real commit logs. |
| `references/reviewer-checklist.md` | When building a reviewer checklist or deciding what to flag for the reviewer. |