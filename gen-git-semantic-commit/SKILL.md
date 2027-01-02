---
name: gen-git-semantic-commit
description: Trigger this Skill whenever a user needs a semantic commit message generated from a git diff, staged changes, unstaged changes, or a description of what was changed. Use it for phrases such as “generate a commit message,” “write a semantic commit for these changes,” “what commit message should I use,” “summarize my diff into a conventional commit,” “feat/fix commit for this diff,” or “commit message for this PR.” The Skill reads the current git diff, classifies changes by type, scope, and impact, then produces one or more commit messages following the Conventional Commits specification (feat, fix, refactor, chore, docs, test, style, perf, ci, build). It handles multi-scope changes by suggesting separate commits when appropriate. Not used for writing commit messages without seeing the actual diff, generating changelogs, or managing git branches and merges. Do not use it when the user only wants to run git commands or view the diff without generating a commit message.
---

# Semantic Commit Generator

Users provide a git diff, staged changes, or a description of recent code changes. This Skill analyzes the diff, classifies the change type and scope, and generates one or more commit messages following the Conventional Commits specification — ready to paste into `git commit -m`.

## When to Use This Skill

Use this Skill when the user asks questions such as:

- "Generate a commit message for these changes"
- "What commit message should I use?"
- "Summarize my diff into a conventional commit"
- "Write a semantic commit for this"
- "Give me a feat/fix commit message"
- "What did I change and how should I commit it?"
- "Commit message for this PR"
- "Conventional commit for staged changes"

Do not use this Skill when the user only wants to run `git diff` without generating a message, when no diff or description is provided, or when the user wants to manage branches or merges.

## Core Workflow

### 1. Read the Diff

Accept input in one of the following forms:

| Input | Command / Source |
|-------|-----------------|
| Staged changes | `git diff --cached` |
| Unstaged changes | `git diff` |
| Both staged and unstaged | `git diff --cached` + `git diff`, or `git diff HEAD` |
| Specific files | `git diff -- <paths>` |
| User-described change | Natural language description of what changed |

Run the appropriate `git diff` command if the user has not provided the output.

### 2. Classify Change Types

Map the diff content to one or more conventional commit types:

| Type | When to Use | Detection Hints |
|------|-------------|-----------------|
| `feat` | New feature or user-facing functionality | New files, new public APIs, new UI components, new routes or endpoints |
| `fix` | Bug fix or correction of unintended behavior | Logic changes in existing code, error handling additions, condition corrections |
| `refactor` | Code restructuring without feature or fix | Renames, extractions, moved code, no user-facing change |
| `perf` | Performance improvement | Algorithm changes, caching, query optimization, lazy loading |
| `test` | Adding or updating tests | New test files, test case additions, test utility changes |
| `docs` | Documentation changes | README, comments, docstrings, changelog, wiki |
| `style` | Formatting, whitespace, linting | Indentation, semicolons, quotes, code style without logic change |
| `chore` | Maintenance, tooling, config | Dependency updates, config files, build scripts, dev tooling |
| `ci` | CI/CD pipeline changes | GitHub Actions, Jenkins, Docker, deployment config |
| `build` | Build system or external dependencies | Package manager files, bundler config, compiler settings |

### 3. Identify Scope

Extract a short scope descriptor from the changed files:

| Extraction Rule | Example |
|-----------------|---------|
| Common directory or module name | `auth`, `api`, `dashboard`, `billing` |
| Primary file or component changed | `login-form`, `user-model`, `payment-gateway` |
| If changes span many areas, use a broader scope or none | `auth`: if all changes are auth-related; omit scope if too broad |

Scope format: lowercase, kebab-case, max 20 characters.

### 4. Determine Breaking Changes

Mark a change as `BREAKING CHANGE` if:

- A public API signature was changed or removed.
- A data migration is required and not backward-compatible.
- A configuration key or environment variable was renamed or removed.
- A behavior that external consumers relied on was changed.
- A dependency major version was upgraded.

Breaking changes require a `!` after the type/scope or a `BREAKING CHANGE:` footer.

### 5. Generate the Commit Message

Assemble the message following this format:

```text
<type>(<scope>): <short description>

<body — optional, for multi-line or complex changes>

<footer — optional, for issues, breaking changes, or co-authors>
```

### 6. Suggest Splitting When Appropriate

If the diff contains multiple independent changes, suggest separate commits:

| Signals to Split | Action |
|------------------|--------|
| Feature + unrelated refactor | Propose separate `feat` and `refactor` commits. |
| Feature + unrelated fix | Propose separate `feat` and `fix` commits. |
| Logic change + formatting | Propose committing formatting separately as `style`. |
| Core change + test additions | Suggest keeping together if tests cover the change; split if tests are for unrelated code. |

## Output Template

### Single Change

```markdown
## Suggested Commit Message

```text
<type>(<scope>): <short description>
```

### Summary

- **Type**: <type>
- **Scope**: <scope>
- **Files changed**: N (<list of files>)
- **Breaking**: Yes / No

### What Changed

<2-4 bullet points describing the changes at a high level>

### Usage

```bash
git commit -m "<type>(<scope>): <short description>"
```
```

### Multiple Changes (Split Recommendation)

```markdown
## Suggested Commits

The diff contains <N> independent changes. Consider committing separately:

### Commit 1: <type>(<scope>): <description>

- Files: <list>
- Why separate: <reason>

### Commit 2: <type>(<scope>): <description>

- Files: <list>
- Why separate: <reason>

### Or, as a single commit:

```text
<type>(<scope>): <broader description>
```
```

## Commit Message Rules

### Short Description

- Maximum 72 characters (ideally <= 50).
- Lowercase first word, no trailing period.
- Imperative mood: "add" not "added", "fix" not "fixed".
- Be specific: "fix race condition in login token renewal" not "fix bug".

### Body (when needed)

- Wrap at 72 characters.
- Explain what changed and why, not how.
- Include migration notes or upgrade steps if relevant.

### Footer

Common footer formats:

```text
BREAKING CHANGE: <description of what breaks and how to migrate>
Closes #123
Refs #456
Co-authored-by: Name <email>
```

## Type Decision Flowchart

```
Does this change the user-facing behavior?
├── Yes, it adds something new -> feat
├── Yes, it corrects wrong behavior -> fix
└── No
    ├── Does it restructure code without changing behavior? -> refactor
    ├── Does it improve speed or resource usage? -> perf
    ├── Does it add or change tests? -> test
    ├── Does it update docs or comments? -> docs
    ├── Does it change formatting or style only? -> style
    ├── Does it update CI/CD config? -> ci
    ├── Does it change build or dependencies? -> build
    └── Otherwise -> chore
```

## Breaking Change Detection

If any of these are true, add `!` or a `BREAKING CHANGE:` footer:

| Signal | Example |
|--------|---------|
| Public API signature changed | Function parameters added, removed, or reordered |
| Exported type or interface changed | Required fields added to a public type |
| Environment variable renamed or required | `API_KEY` renamed to `SERVICE_API_KEY` |
| CLI flag removed or changed | `--old-flag` removed or behavior changed |
| Database schema incompatible | Column removed or type changed without migration |
| Response format changed | JSON field renamed or response structure altered |
| Dependency major version bump | `package.json` shows major version change |

**IMPORTANT**: If you are unsure whether a change is breaking, note it as a risk in the body but do not mark it as breaking unless it clearly is.

## Common Pitfalls

### Pitfall 1: Vague Descriptions

Bad:

```text
fix: fix bug
```

Good:

```text
fix(auth): handle expired token during concurrent refresh requests
```

### Pitfall 2: Wrong Type

Bad:

```text
feat: rename internal helper function
```

Good:

```text
refactor(utils): rename internal helper function for clarity
```

### Pitfall 3: Too Many Changes in One Commit

Bad:

```text
feat(core): add user profiles, refactor auth, fix login bug, update docs
```

Good:

Split into separate commits:

```text
feat(profile): add user profile endpoint
refactor(auth): extract token validation into utility
fix(auth): handle expired token during concurrent refresh
docs(readme): update auth setup instructions
```

### Pitfall 4: Missing Breaking Change Marker

Bad:

```text
feat(api): change response format for user endpoint
```

Good:

```text
feat(api)!: change user endpoint response to match new schema

BREAKING CHANGE: The `GET /api/users/:id` response no longer includes
the `fullName` field. Use `displayName` instead.
```

## Quick Reference

| Change Type | Conventional Commit | Example |
|-------------|-------------------|---------|
| New feature | `feat(scope): description` | `feat(auth): add OAuth2 login flow` |
| Bug fix | `fix(scope): description` | `fix(api): prevent duplicate order creation on retry` |
| Refactor | `refactor(scope): description` | `refactor(billing): extract tax calculation into service` |
| Performance | `perf(scope): description` | `perf(search): add composite index for user queries` |
| Tests | `test(scope): description` | `test(auth): add integration tests for token refresh` |
| Docs | `docs(scope): description` | `docs(api): document rate-limiting headers` |
| Style | `style(scope): description` | `style(dashboard): apply consistent indentation` |
| Chore | `chore(scope): description` | `chore(deps): bump express to 4.19.0` |
| CI | `ci: description` | `ci: add staging deployment workflow` |
| Build | `build(deps): description` | `build(deps): migrate to esbuild` |
| Breaking change | `feat(scope)!: description` | `feat(api)!: remove deprecated v1 endpoints` |

## Automation

Use the included script to analyze a diff and suggest a semantic commit message:

```bash
python3 scripts/semantic-commit.py --diff "$(git diff --cached)"
```

Or pipe the diff directly:

```bash
git diff --cached | python3 scripts/semantic-commit.py
```

The script has no external dependencies and runs by default on Ubuntu 24 aarch64 with Python 3.

## References

| Reference | When to Read |
|-----------|--------------|
| `references/conventional-commits-spec.md` | When you need the full specification and edge-case rules. |
| `references/commit-examples.md` | When you need examples for common scenarios (feature, fix, refactor, breaking change, monorepo). |
| `references/diff-analysis-guide.md` | When analyzing a complex or large diff and need to classify changes by file and impact. |