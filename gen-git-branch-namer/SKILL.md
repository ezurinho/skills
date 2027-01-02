---
name: gen-git-branch-namer
description: Trigger this Skill whenever a user needs a branch name generated from a task title, issue summary, feature description, bug report, or user story. Use it for phrases such as “generate a branch name,” “what should I name this branch,” “branch name for this task,” “create a branch from this ticket,” “suggest a branch for this fix,” or “feature branch naming convention.” The Skill classifies the work type, extracts a short slug from the input, enforces a naming convention with category prefixes, and optionally appends an issue number or initials. It should produce one or more branch name suggestions, flag ambiguity when the type is unclear, and validate against common branch-naming rules including maximum length, forbidden characters, and reserved names. Not used for creating the actual branch via git commands, managing PR workflows, or determining merge strategies. Do not use it when the user only wants to check out or list branches.
---

# Git Branch Namer

Users provide a task title, issue description, feature request, bug report, or user story. This Skill classifies the work type, extracts a concise slug, and produces a standardized branch name following a configurable naming convention — ready to use with `git checkout -b` or `git switch -c`.

## When to Use This Skill

Use this Skill when the user asks questions such as:

- "Generate a branch name for this task"
- "What should I name this branch?"
- "Branch name for this feature"
- "Create a branch from this ticket"
- "Suggest a branch for this fix"
- "Feature branch naming convention"
- "How should I name my branch for this issue?"
- "Slug for this task title"

Do not use this Skill when the user only wants to run `git branch`, `git checkout`, or `git switch`, or when no task description or issue content is provided.

## Core Workflow

### 1. Classify the Work Type

Map the input to a branch category prefix:

| Category | Prefix | When to Use | Trigger Words |
|----------|--------|-------------|---------------|
| Feature | `feature/` | New feature or user-facing functionality | "feature", "add", "implement", "create", "new" |
| Bug Fix | `fix/` | Bug fix or correction | "fix", "bug", "broken", "resolve", "issue" |
| Hotfix | `hotfix/` | Critical fix for production | "hotfix", "critical", "urgent", "production fix" |
| Refactor | `refactor/` | Code restructuring | "refactor", "clean up", "restructure", "simplify" |
| Chore | `chore/` | Maintenance, dependencies, config | "chore", "upgrade", "update", "migrate", "bump", "config" |
| Docs | `docs/` | Documentation | "docs", "document", "readme", "wiki" |
| Test | `test/` | Testing | "test", "spec", "coverage" |
| Experiment | `experiment/` | Research or spike | "experiment", "spike", "poc", "prototype", "research" |
| Release | `release/` | Release preparation | "release", "version", "deploy" |

**IMPORTANT**: If the type is ambiguous, ask the user or present the top 2 options.

### 2. Extract the Slug

Convert the task title or issue content into a short, kebab-case slug:

| Step | Example Input | Output |
|------|--------------|--------|
| Extract key words | "Add OAuth2 login flow for enterprise customers" | `oauth2-login-flow` |
| Remove noise words | "the", "a", "for", "to", "in", "on", "of", "and", "is", "are" | — |
| Lowercase | "OAuth2 Login Flow" | `oauth2-login-flow` |
| Replace spaces / underscores with hyphens | `oauth2 login flow` | `oauth2-login-flow` |
| Remove special characters | `user's profile & settings` | `users-profile-settings` |
| Collapse multiple hyphens | `oauth2---login` | `oauth2-login` |
| Trim hyphens at start/end | `-oauth2-login-` | `oauth2-login` |
| Truncate to reasonable length | Long title | Keep under 50 chars for the slug part |

Slug rules:

- Lowercase letters, digits, and hyphens only.
- No consecutive hyphens.
- No leading or trailing hyphens.
- Keep the full branch name (prefix + slug) under 100 characters.
- Prefer clarity over brevity: `fix-login-timeout` is better than `fix-lt`.

### 3. Append Issue Reference (Optional)

If an issue or ticket number is provided, append it:

```text
feature/oauth2-login-flow/ISSUE-123
fix/login-timeout/JIRA-456
```

Common formats:

| Issue Tracker | Format | Example |
|---------------|--------|---------|
| GitHub Issues | `#123` | `feature/oauth2-login-flow/#123` |
| Jira | `PROJ-123` | `feature/oauth2-login-flow/PROJ-123` |
| Linear | `TEAM-123` | `feature/oauth2-login-flow/TEAM-123` |
| GitLab | `#123` | `feature/oauth2-login-flow/#123` |

### 4. Append Initials or Username (Optional)

For personal branches or when team convention requires it, append initials:

```text
feature/oauth2-login-flow/jd
```

### 5. Validate Against Naming Rules

Check the generated name against these rules:

| Rule | Check |
|------|-------|
| Length | Full branch name <= 100 characters |
| Characters | Only lowercase letters, digits, `/`, `-`, `_`, `.`, `#` |
| Prefix | Starts with one of the allowed category prefixes followed by `/` |
| Reserved names | Avoid `main`, `master`, `develop`, `staging`, `production`, `HEAD` |
| No consecutive slashes | `feature//oauth2` is invalid |
| No trailing slash | `feature/oauth2/` is invalid |
| No spaces | Replace or reject |
| No emoji or non-ASCII | Replace or reject |

### 6. Output Suggestions

Provide 1-3 suggestions with the preferred option listed first.

## Naming Convention Presets

| Convention | Format | Example |
|------------|--------|---------|
| **Simple** | `<type>/<slug>` | `feature/oauth2-login-flow` |
| **With issue** | `<type>/<slug>/<issue>` | `feature/oauth2-login-flow/ISSUE-123` |
| **With author** | `<type>/<slug>/<initials>` | `feature/oauth2-login-flow/jd` |
| **With both** | `<type>/<slug>/<issue>-<initials>` | `feature/oauth2-login-flow/ISSUE-123-jd` |
| **GitHub Flow** | `<type>/<issue>-<slug>` | `feature/123-oauth2-login-flow` |
| **Jira convention** | `<type>/<PROJ-NUM>-<slug>` | `feature/ABC-123-oauth2-login-flow` |

## Output Template

```markdown
## Branch Name Suggestion

### Preferred

```text
<type>/<slug>
```

### Alternatives

```text
<type>/<slug>/<issue>
<type>/<slug>/<initials>
```

### Classification

- **Type**: <category>
- **Slug**: <extracted slug>
- **Issue reference**: <if provided>
- **Reason**: <why this type and slug were chosen>

### Create Branch

```bash
git checkout -b <type>/<slug>
```

### Validation

- [ ] Length OK (< 100 characters)
- [ ] No forbidden characters
- [ ] Prefix matches convention
- [ ] Not a reserved branch name
- [ ] No ambiguity with existing branch names

### Notes

<Any assumptions, alternatives, or context>
```

## Common Pitfalls

### Pitfall 1: Vague Slugs

Bad:

```text
feature/new-stuff
feature/update
fix/bug
```

Good:

```text
feature/oauth2-login-flow
fix/login-token-expiry-handling
feature/user-profile-avatar-upload
```

### Pitfall 2: Wrong Type Prefix

Bad:

```text
feature/fix-login-bug
chore/new-oauth2-flow
```

Good:

```text
fix/login-bug
feature/oauth2-login-flow
```

### Pitfall 3: Overly Long Names

Bad:

```text
feature/add-oauth2-login-flow-for-enterprise-customers-with-sso-integration
```

Good:

```text
feature/oauth2-sso-integration
```

### Pitfall 4: Inconsistent Separators

Bad:

```text
feature/oauth2_login_flow
feature/oauth2+login+flow
feature_oauth2-login-flow
```

Good:

```text
feature/oauth2-login-flow
```

### Pitfall 5: Using Reserved Names

Bad:

```text
feature/main-update
fix/master-patch
```

Good:

Use a different slug:

```text
feature/update-default-branch-config
fix/merge-conflict-resolution
```

## Quick Reference

| Input | Type | Suggested Branch |
|-------|------|-----------------|
| "Add user profile settings" | `feature` | `feature/user-profile-settings` |
| "Fix login timeout bug" | `fix` | `fix/login-timeout` |
| "Hotfix: payment crash in prod" | `hotfix` | `hotfix/payment-crash` |
| "Refactor billing module" | `refactor` | `refactor/billing-module` |
| "Upgrade Express to v5" | `chore` | `chore/upgrade-express-v5` |
| "Update API documentation" | `docs` | `docs/api-reference` |
| "Add integration tests for auth" | `test` | `test/auth-integration` |
| "Spike: evaluate GraphQL vs REST" | `experiment` | `experiment/graphql-vs-rest` |
| "Release v2.1.0" | `release` | `release/v2.1.0` |

## Automation

Use the included script to generate a branch name from a task title or issue description:

```bash
python3 scripts/name-branch.py "Add OAuth2 login flow for enterprise customers" --type feature
```

Or pipe issue content:

```bash
echo "Add OAuth2 login flow for enterprise customers" | python3 scripts/name-branch.py
```

With issue reference and initials:

```bash
python3 scripts/name-branch.py "Fix login timeout" --type fix --issue ISSUE-123 --initials jd
```

The script has no external dependencies and runs by default on Ubuntu 24 aarch64 with Python 3.

## References

| Reference | When to Read |
|-----------|--------------|
| `references/naming-conventions.md` | When defining or customizing branch naming conventions for a team or project. |
| `references/examples.md` | When you need examples of branch names for different work types, edge cases, and multi-word titles. |