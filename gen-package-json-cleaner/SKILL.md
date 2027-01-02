---
name: gen-package-json-cleaner
description: Trigger this Skill whenever a user needs to analyze, clean, or audit their project's dependency manifest for redundancy, version conflicts, outdated packages, unused dependencies, or security vulnerabilities. Use it for phrases such as "clean up my package.json," "find unused dependencies," "resolve version conflicts," "audit my node_modules," "optimize dependencies," "dependency health check," "remove redundant packages," or "fix dependency bloat." The Skill reads the project's package.json (or requirements.txt, Cargo.toml, composer.json, etc.), analyzes the dependency tree, identifies packages that are not imported in source code, packages with overlapping functionality, version range conflicts, deprecated packages, and packages with known security issues. It produces a prioritized action plan with safe removal steps, version pinning recommendations, and alternative suggestions. Not used for writing application code, generating lock files, or managing CI/CD pipelines. Do not use it when the user only wants to install a new package or update a single dependency without analysis.
---

# Package.json Cleaner

Users need to clean up and optimize their project's dependency manifest. This Skill analyzes the dependency tree, identifies problems, and produces a prioritized remediation plan.

## When to Use This Skill

Use this Skill when the user asks questions such as:

- "Clean up my package.json"
- "Find unused dependencies"
- "Resolve version conflicts"
- "Audit my node_modules"
- "Optimize dependencies"
- "Dependency health check"
- "Remove redundant packages"
- "Fix dependency bloat"

Do not use this Skill when the user wants to install a new package, update a single dependency, write application code, or manage CI/CD pipelines.

## Core Workflow

### 1. Detect the Dependency Manifest

Scan the project root for these files in priority order:

| File | Ecosystem | Tooling |
|------|-----------|---------|
| `package.json` + `package-lock.json` / `yarn.lock` / `pnpm-lock.yaml` | Node.js / npm / Yarn / pnpm | `npm ls`, `npm audit`, `depcheck`, `npm-check-updates` |
| `requirements.txt` + `pip freeze` | Python (pip) | `pipdeptree`, `pip-audit`, `pip-check-reqs` |
| `pyproject.toml` + `poetry.lock` / `Pipfile.lock` | Python (Poetry / Pipenv) | `poetry show`, `poetry check`, `pip-audit` |
| `Cargo.toml` + `Cargo.lock` | Rust | `cargo tree`, `cargo audit` |
| `go.mod` + `go.sum` | Go | `go mod tidy`, `go mod graph`, `govulncheck` |
| `pom.xml` | Java (Maven) | `mvn dependency:tree`, `mvn dependency:analyze` |
| `build.gradle` + `gradle.lockfile` | Java (Gradle) | `gradle dependencies`, `gradle dependencyInsight` |
| `Gemfile` + `Gemfile.lock` | Ruby | `bundle check`, `bundle-audit` |
| `composer.json` + `composer.lock` | PHP | `composer show`, `composer audit` |
| `packages.config` / `.csproj` | .NET | `nuget list`, `dotnet list package --vulnerable` |

Also check for:

- `.depcheckrc` / `depcheck` configuration → unused dependency detection
- `.ncurc.json` / `.ncurc` → npm-check-updates config
- `.snyk` / `snyk` → Snyk security scanning config
- `.github/dependabot.yml` → Dependabot configuration

### 2. Identify Categories of Issues

Run analysis across these dimensions:

| Category | Detection Method | Severity |
|----------|-----------------|----------|
| **Unused dependencies** | Parse imports/requires in source code, compare against manifest | High |
| **Missing dependencies** | Import used in code but not listed in manifest | High |
| **Redundant / overlapping** | Two packages solve the same problem (e.g., `lodash` + native methods) | Medium |
| **Version conflicts** | `npm ls` / lockfile analysis shows multiple versions installed | Medium |
| **Deprecated packages** | `npm audit` / registry query marks package as deprecated | High |
| **Security vulnerabilities** | `npm audit`, `snyk test`, `cargo audit` output | Critical |
| **Outdated packages** | Registry query for latest vs installed version | Low |
| **Peer dependency issues** | `peerDependency` not satisfied | High |
| **Large / bloated packages** | Bundlephobia / packagephobia size analysis | Low |
| **Duplicate transitive deps** | Multiple versions of same transitive dependency resolved | Low |

### 3. Analyze the Dependency Tree

For Node.js projects, run these commands (or equivalent for other ecosystems):

```bash
# List installed packages
npm ls --all

# Audit for security issues
npm audit --json

# Check for outdated packages
npm outdated --json

# List duplicate packages
npm ls --all | grep "deduped\|extraneous"

# Why is this package installed?
npm ls <package-name>

# Explain why a package is needed
npm explain <package-name>
```

For comprehensive unused detection:

```bash
# Using depcheck (Node.js)
npx depcheck --json

# Using npm-check-updates
npx npm-check-updates --interactive
```

### 4. Generate the Remediation Plan

Rank issues by severity and impact:

| Priority | Action | Example |
|----------|--------|---------|
| **P0 - Critical** | Fix security vulnerabilities immediately | `npm audit fix` or upgrade affected packages |
| **P1 - High** | Remove unused dependencies | `npm uninstall <pkg>` |
| **P2 - High** | Resolve missing dependencies | `npm install <pkg>` |
| **P3 - Medium** | Resolve version conflicts | Pin versions, use `resolutions` / `overrides` |
| **P4 - Medium** | Replace deprecated packages | Update to recommended successor |
| **P5 - Low** | Update outdated packages | `npm update` or targeted upgrade |
| **P6 - Low** | Remove redundant / overlapping packages | Replace with lighter alternative |
| **P7 - Low** | Deduplicate transitive dependencies | `npm dedupe` |

### 5. Produce the Output Report

```markdown
## Dependency Analysis Report

### Summary
- Total dependencies: 142
- Direct dependencies: 32
- Dev dependencies: 28
- Unused: 7
- Outdated: 12
- Deprecated: 3
- Vulnerable: 2 (critical)
- Version conflicts: 4

### Critical Issues

#### Security Vulnerabilities (P0)
| Package | Installed | Patched In | Severity | Fix |
|---------|-----------|------------|----------|-----|
| `lodash` | 4.17.15 | 4.17.21 | high | `npm install lodash@latest` |
| `express` | 4.17.1 | 4.17.3 | moderate | `npm install express@latest` |

### High Priority

#### Unused Dependencies (P1)
| Package | Version | Reason | Safe to Remove |
|---------|---------|--------|---------------|
| `@types/jest` | 29.x | Not imported in source | Yes |
| `react-test-renderer` | 18.x | No test files use it | Yes |
| `moment` | 2.x | Replaced by `date-fns` | Yes |

#### Missing Dependencies (P2)
| Import Used | Package Needed | Install Command |
|------------|----------------|-----------------|
| `import axios from 'axios'` | `axios` not in deps | `npm install axios` |

### Medium Priority

#### Version Conflicts (P3)
| Package | Resolved | Wanted | Location | Fix |
|---------|----------|--------|----------|-----|
| `react` | 18.2.0 | 18.2.0 | root | OK |
| `react` | 17.0.2 | ^18.0.0 | sub-dep A | Upgrade sub-dep A |

#### Deprecated Packages (P4)
| Package | Replacement | Action |
|---------|-------------|--------|
| `request` | `fetch` / `undici` | Replace with native fetch |
| `@types/react-xxx` | Built-in types | Remove if using TS >= 4.5 |

### Low Priority

#### Outdated Packages (P5)
| Package | Installed | Latest | Update Command |
|---------|-----------|--------|---------------|
| `typescript` | 5.0.0 | 5.3.0 | `npm install typescript@latest` |
| `eslint` | 8.44.0 | 8.51.0 | `npm install eslint@latest` |

### Recommended Commands

```bash
# Fix critical vulnerabilities
npm audit fix

# Remove unused packages
npm uninstall @types/jest react-test-renderer moment

# Install missing packages
npm install axios

# Update outdated packages
npm update typescript eslint

# Deduplicate transitive deps
npm dedupe
```

### Next Steps
1. Run `npm audit fix` to address security issues
2. Remove unused dependencies
3. Install missing dependencies
4. Resolve version conflicts via `overrides` or upgrades
5. Replace deprecated packages
6. Update outdated packages at next maintenance window
```

## Language-Specific Analysis Commands

### Node.js (npm)

```bash
# Core analysis commands
npm ls --all                    # Full dependency tree
npm audit --json               # Security audit
npm outdated --json            # Outdated packages
npm explain <pkg>              # Why is this package needed?
npm ls <pkg>                   # Where is this package?
npx depcheck --json            # Unused dependencies
npx npm-check-updates --interactive  # Interactive updates
```

### Python (pip)

```bash
pip list --outdated            # Outdated packages
pipdeptree --reverse           # Reverse dependency tree
pipdeptree --packages <pkg>    # Why is this package needed?
piprot requirements.txt      # Outdated packages
pip-check-reqs                 # Check for unused requirements
pip-audit                      # Security audit
```

### Python (Poetry)

```bash
poetry show --outdated         # Outdated packages
poetry show --tree             # Dependency tree
poetry check                   # Validate pyproject.toml
poetry audit                   # Security audit
```

### Rust (Cargo)

```bash
cargo tree                     # Dependency tree
cargo tree --duplicates        # Duplicate dependencies
cargo audit                    # Security audit
cargo outdated                 # Outdated packages
```

### Go

```bash
go mod graph                   # Dependency graph
go mod tidy                    # Remove unused dependencies
go mod why <pkg>               # Why is this package needed?
govulncheck ./...              # Security audit
```

## Common Pitfalls

### Pitfall 1: Removing Used Dev Dependencies

Bad: Running `depcheck` without `--dev` flag and removing dev dependencies that are only used in test files.

Good: Always distinguish between production and development dependencies when analyzing:

```bash
npx depcheck --ignore-patterns "test/"
```

### Pitfall 2: Breaking Peer Dependencies

Bad: Upgrading a package without checking peer dependency constraints.

Good: Check peer dependency requirements before upgrading:

```bash
npm ls <package> --depth=0
npm explain <package>
```

### Pitfall 3: Ignoring Transitive Dependencies

Bad: Only looking at direct dependencies and ignoring what gets pulled in transitively.

Good: Always check the full tree:

```bash
npm ls --all | grep <suspect-package>
```

### Pitfall 4: Blindly Running `npm audit fix`

Bad: Running `npm audit fix --force` which can introduce breaking changes.

Good: Review each fix suggestion, check semver compatibility, and test after each change:

```bash
npm audit fix --dry-run
```

### Pitfall 5: Not Re-locking After Changes

Bad: Editing `package.json` manually without updating the lockfile.

Good: Always use the package manager's commands so the lockfile stays consistent:

```bash
npm install <pkg>        # Updates both package.json and lockfile
npm uninstall <pkg>      # Removes from both
```

## Quick Reference

| Problem | Command | Ecosystem |
|---------|---------|-----------|
| Security audit | `npm audit` | Node.js |
| Outdated packages | `npm outdated` | Node.js |
| Unused detection | `npx depcheck` | Node.js |
| Duplicate deps | `npm ls \| grep deduped` | Node.js |
| Why is this here? | `npm explain <pkg>` | Node.js |
| Security audit | `pip-audit` | Python (pip) |
| Outdated packages | `pip list --outdated` | Python (pip) |
| Unused requirements | `pip-check-reqs` | Python (pip) |
| Security audit | `cargo audit` | Rust |
| Outdated packages | `cargo outdated` | Rust |
| Duplicate deps | `cargo tree --duplicates` | Rust |
| Security audit | `govulncheck` | Go |
| Remove unused | `go mod tidy` | Go |

## References

| Reference | When to Read |
|-----------|--------------|
| `references/dependency-analysis-patterns.md` | When you need to understand how to analyze dependency trees, detect circular dependencies, or interpret lockfile structures. |
| `references/conflict-resolution-strategies.md` | When you need to resolve version conflicts, handle peer dependency issues, or manage transitive dependency overrides. |
