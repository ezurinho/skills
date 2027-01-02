---
name: gen-changelog-updater
description: Trigger this Skill whenever a user needs to update CHANGELOG.md from recent commits, a release version, or a set of merged pull requests. Use it for phrases such as “update the changelog,” “sync commits to changelog,” “add release notes to CHANGELOG,” “generate changelog from git log,” “what should go in the changelog for this release,” or “append release entries.” The Skill reads commits since the last release tag or a specified base, classifies them by the Keep a Changelog categories (Added, Changed, Deprecated, Removed, Fixed, Security), formats them into grouped bullet lists under a version header, and inserts or appends them into the existing CHANGELOG.md file while preserving existing content. It handles conventional commit types, filters out routine chore commits, deduplicates similar entries, and validates the output format. Not used for generating commit messages, writing PR descriptions, or drafting release blog posts. Do not use it when the user only wants to view the git log or list tags.
---

# Changelog Updater

Users provide a git tag, branch, commit range, or nothing (defaults to commits since the last release tag). This Skill extracts key changes, classifies them by Keep a Changelog categories, and produces formatted entries ready to insert into an existing CHANGELOG.md file.

## When to Use This Skill

Use this Skill when the user asks questions such as:

- "Update the changelog"
- "Sync commits to CHANGELOG.md"
- "Add release notes to the changelog"
- "Generate changelog entries from the git log"
- "What should go in the changelog for version X?"
- "Append the latest changes to CHANGELOG"
- "Prepare the changelog for this release"

Do not use this Skill when the user only wants to view `git log`, tag a release, write a blog post, or when no commits or version information is provided.

## Core Workflow

### 1. Collect the Source Data

Determine the commit range:

| Scenario | Command / Method |
|----------|-----------------|
| Since last tag | `git describe --tags --abbrev=0` then `git log <tag>..HEAD` |
| Specific version | `git log v1.0.0..v1.1.0` |
| Custom range | `git log <base>..<head>` |
| User-provided commits | Parse pasted commit log |

Also extract:

- The new version number (from user input, package.json, or by inferring from the most recent `feat`/`fix` commits).
- The release date (defaults to today).

### 2. Classify Commits into Changelog Categories

Map conventional commit types to Keep a Changelog categories:

| Conventional Commit Type | Changelog Category |
|-------------------------|-------------------|
| `feat` | **Added** |
| `fix` | **Fixed** |
| `perf` | **Changed** (if user-visible) or omit |
| `refactor` | Omit (unless user-visible behavior change) |
| `docs` | Omit (unless external-facing docs) |
| `style` | Omit |
| `test` | Omit |
| `chore` | Omit |
| `ci` | Omit |
| `build` | Omit |
| Deprecation notice | **Deprecated** |
| Removal | **Removed** |
| Security fix | **Security** |
| Breaking change | **Changed** with BREAKING note |

**IMPORTANT**: Changelogs are for end users and maintainers. Filter out commits that only matter to developers (internal refactors, CI changes, style fixes, routine chores). If a commit does not tell a user what changed, omit it.

### 3. Format Entries

Each entry should be:

- A single bullet point under the appropriate category.
- Written in the past tense from the user's perspective.
- Specific enough to understand without reading the diff.
- Grouped by area or module when multiple entries share a scope.

Template:

```markdown
## [X.Y.Z] - YYYY-MM-DD

### Added

- <New feature or capability for users>
- <New feature or capability for users>

### Changed

- <Change in existing functionality>

### Deprecated

- <Soon-to-be-removed features>

### Removed

- <Removed features>

### Fixed

- <Bug fixes>

### Security

- <Security vulnerability fixes>
```

### 4. Insert into Existing CHANGELOG.md

Rules for insertion:

| Scenario | Action |
|----------|--------|
| CHANGELOG.md does not exist | Create it with the header and first release entry. |
| Version entry does not exist yet | Insert the new version entry after the header and before the first existing version. |
| Version entry already exists | Update the existing entry with new categories or entries. Do not duplicate. |
| Unreleased section exists | Replace `[Unreleased]` entries with the new version entry, or update `[Unreleased]` if still pre-release. |

Preserve all existing content. Do not reformat or reorder existing entries.

### 5. Validate the Output

Check:

- [ ] Version header follows `[X.Y.Z] - YYYY-MM-DD` format (or `[Unreleased]`).
- [ ] Categories match the Keep a Changelog spec.
- [ ] Entries are in past tense, user-facing language.
- [ ] No duplicate entries for the same change.
- [ ] No internal-only details (file names, function names, commit hashes).
- [ ] Breaking changes are clearly marked with **BREAKING**.
- [ ] Links to diffs or compare URLs are included if the project convention uses them.

## Output Template

```markdown
## Changelog Entry

The following entry will be inserted into CHANGELOG.md after the header:

```markdown
## [<version>] - <YYYY-MM-DD>

### Added

- <entry>
- <entry>

### Changed

- <entry>

### Fixed

- <entry>
```

### Insertion Point

This entry will be inserted after the `## [Unreleased]` header (or before the first existing version entry).

### Commits Included

| Hash | Type | Description |
|------|------|-------------|
| `abc1234` | feat | Add feature X |
| `def5678` | fix | Fix bug Y |

### Commits Omitted

| Hash | Reason |
|------|--------|
| `ghi9012` | Internal refactor — no user-facing change |
| `jkl3456` | CI configuration — not relevant to users |
```

## Keep a Changelog Rules

### Category Definitions

| Category | Description |
|----------|-------------|
| **Added** | New features. |
| **Changed** | Changes in existing functionality. |
| **Deprecated** | Soon-to-be removed features. |
| **Removed** | Now removed features. |
| **Fixed** | Any bug fixes. |
| **Security** | Vulnerability fixes. |

### Writing Style

- Use past tense: "Added", "Fixed", "Changed".
- Write from the user's perspective: what does this mean for someone using the project?
- Be specific: "Fixed login timeout when using Safari on iOS 17" not "Fixed login bug".
- Avoid internal jargon: "Optimized the token refresh loop" not "Refactored refreshTokenGenerator in auth/utils.ts".

### What to Include

Include changes that a user or downstream consumer would care about:

- New features and capabilities.
- Breaking changes and migration notes.
- Bug fixes that affected users.
- Security patches.
- Deprecation notices with migration paths.
- Performance improvements that are user-visible.

### What to Omit

Omit changes that only matter to developers:

- Internal refactors.
- Test additions or changes.
- CI/CD pipeline changes.
- Code style or formatting changes.
- Dependency version bumps (unless they fix a user-facing bug).
- Documentation updates (unless they are release notes themselves).
- Commit hashes, file paths, function names.

## Common Pitfalls

### Pitfall 1: Including Every Commit

Bad:

```markdown
### Fixed
- Fixed typo in variable name.
- Updated ESLint configuration.
- Refactored internal helper function.
- Added unit test for edge case.
```

Good:

```markdown
### Fixed
- Fixed login timeout when using Safari on iOS 17.
```

### Pitfall 2: Developer-Centric Language

Bad:

```markdown
### Added
- Implemented refreshTokenGenerator in auth/utils.ts.
```

Good:

```markdown
### Added
- Automatic token refresh for sessions longer than 24 hours.
```

### Pitfall 3: Vague Entries

Bad:

```markdown
### Changed
- Updated dependencies.
- Improved performance.
```

Good:

```markdown
### Changed
- Upgraded minimum Node.js version to 20 LTS.
- Improved search query performance by 40 percent for large datasets.
```

### Pitfall 4: Wrong Category

Bad:

```markdown
### Added
- Fixed the login timeout bug.
```

Good:

```markdown
### Fixed
- Login timeout when using Safari on iOS 17.
```

## Quick Reference

| Commit Type | Keep a Changelog Category | Example Entry |
|-------------|--------------------------|---------------|
| `feat:` | Added | "Added OAuth2 login with Google and GitHub providers." |
| `fix:` | Fixed | "Fixed race condition in token refresh during concurrent API requests." |
| `perf:` | Changed | "Improved search query response time by 40 percent for datasets over 10k records." |
| `feat!:` or `BREAKING CHANGE` | Changed | "**BREAKING**: The `GET /api/users/:id` response no longer includes `fullName`. Use `displayName` instead." |
| Deprecation commit | Deprecated | "Deprecated the `/v1` API endpoints. Migrate to `/v2` by Q4." |
| Code removal | Removed | "Removed support for Node.js 16." |
| Security fix | Security | "Fixed a potential SQL injection in the search query builder." |

## Automation

Use the included script to generate changelog entries from commits:

```bash
python3 scripts/update-changelog.py --version 1.2.0
```

Custom base:

```bash
python3 scripts/update-changelog.py --version 1.2.0 --base v1.1.0
```

From a file of commit messages:

```bash
python3 scripts/update-changelog.py --version 1.2.0 --input commits.txt
```

The script has no external dependencies and runs by default on Ubuntu 24 aarch64 with Python 3.

## References

| Reference | When to Read |
|-----------|--------------|
| `references/keep-a-changelog-spec.md` | When you need the full Keep a Changelog specification and edge cases. |
| `references/examples.md` | When you need worked examples of changelog entries generated from real commit logs. |