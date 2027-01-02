---
name: github-actions-ci-cd
description: Use when building GitHub Actions pipelines — workflows, matrix, caching, OIDC, reusable, security
---

# GitHub Actions CI/CD

## When to Use
- Setting up continuous integration for a repo hosted on GitHub
- Designing deployment pipelines that build, test, scan, and release artifacts
- Sharing pipeline logic across many repos via reusable workflows or composite actions
- Replacing long-lived cloud secrets with short-lived OIDC credentials
- Diagnosing slow or flaky CI pipelines
- Hardening workflows against supply chain attacks and secret exfiltration

## When NOT to Use
- Self-hosted CI needs (Jenkins, Buildkite, CircleCI) where team policy forbids GitHub runners
- Repos outside GitHub — use the native CI of the host
- Extremely long builds (hours) where a dedicated farm is cheaper and faster

## Core Principles
1. **Least privilege:** workflows declare the minimum `permissions` they need.
2. **Pin third-party actions by SHA:** tags can be moved; SHAs cannot.
3. **Cache everything reusable:** package managers, Docker layers, test artifacts.
4. **Fast feedback:** split fast and slow jobs; run the fast ones first and fail early.
5. **OIDC over long-lived secrets:** federate to cloud providers with short-lived tokens.
6. **Reusable workflows:** DRY up pipeline logic instead of copy-pasting YAML.
7. **Deterministic builds:** pin toolchain versions and use lockfiles for every language.

## Step-by-Step Execution
1. Create `.github/workflows/ci.yml` with a single `push`/`pull_request` trigger.
2. Set `permissions: contents: read` at the top; grant more only per-job when needed.
3. Define a matrix over OS, Node/Python/Go versions, and keep the matrix small and intentional.
4. Use `actions/setup-*` with caching enabled; cache language dependencies and build outputs.
5. Run linters, type checks, and unit tests first; integration and e2e after.
6. Use `concurrency` to cancel superseded runs on the same branch.
7. For deploys, configure OIDC with the cloud provider and assume a role with scoped permissions.
8. Extract shared steps into composite actions or reusable workflows called via `uses: owner/repo/.github/workflows/x.yml@sha`.
9. Scan dependencies and containers (Dependabot, Trivy) and upload SARIF to code scanning.
10. Sign artifacts with cosign or similar and generate SLSA provenance for releases.

## Key Patterns / Examples

```yaml
name: ci
on:
  pull_request:
  push: { branches: [main] }

permissions:
  contents: read

concurrency:
  group: ci-${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  lint-test:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@b4ffde65f46336ab88eb53be808477a3936bae11 # v4.1.1
      - uses: actions/setup-node@60edb5dd545a775178f52524783378180af0d1f8 # v4.0.2
        with:
          node-version: 20
          cache: npm
      - run: npm ci --no-audit --no-fund
      - run: npm run lint
      - run: npm run typecheck
      - run: npm test -- --ci

  deploy:
    needs: lint-test
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-24.04
    permissions:
      id-token: write   # for OIDC
      contents: read
    steps:
      - uses: actions/checkout@b4ffde65f46336ab88eb53be808477a3936bae11
      - uses: aws-actions/configure-aws-credentials@e3dd6a429d7300a6a4c196c26e071d42e0343502 # v4.0.2
        with:
          role-to-assume: arn:aws:iam::123456789012:role/ci-deploy
          aws-region: eu-west-2
      - run: ./scripts/deploy.sh
```

```yaml
# Reusable workflow
# .github/workflows/release.yml
on:
  workflow_call:
    inputs:
      environment: { type: string, required: true }
    secrets:
      registry_token: { required: true }
jobs:
  release:
    runs-on: ubuntu-24.04
    environment: ${{ inputs.environment }}
    steps:
      - uses: actions/checkout@b4ffde65f46336ab88eb53be808477a3936bae11
      # ...
```

## Anti-Patterns

**Bad:**
```yaml
- uses: some-org/some-action@v1   # tag can be moved
permissions: write-all            # worst case default
env:
  AWS_ACCESS_KEY_ID: ${{ secrets.AWS_KEY }}  # long-lived key
```

**Good:** SHA-pinned actions, minimal `permissions`, OIDC for cloud auth.

**Bad:** One mega-job running 40 minutes of everything; fails at minute 39.
**Good:** Linter and unit tests in a 2-minute job that fails fast before integration tests run.

## Checklist
- [ ] `permissions` declared at workflow and job level with least privilege
- [ ] Third-party actions pinned by commit SHA
- [ ] Concurrency group cancels superseded runs
- [ ] Dependency caches enabled per language
- [ ] Lockfiles committed and used for installs
- [ ] Fast jobs (lint, type, unit) run before slow ones
- [ ] OIDC used for cloud credentials where supported
- [ ] Secrets scoped per environment, not repo-wide where possible
- [ ] Reusable workflows or composite actions for shared logic
- [ ] Dependabot enabled for actions and dependencies
- [ ] Code scanning with SARIF upload
- [ ] Release artifacts signed and attested

## Common Pitfalls
- **Tag-pinned actions** — supply-chain attacks when an attacker moves a tag.
- **Excessive `write-all` permissions** — a compromised action can push to the repo.
- **Cache poisoning** — shared caches across branches reintroduce stale code; scope keys carefully.
- **Flaky tests masked by retries** — `continue-on-error` hides real bugs.
- **Secret leakage in logs** — debug output prints env; mask or avoid echoing.
- **Slow cold starts** — installing toolchains every run; use prebuilt images or caching.

## Further Reading
- GitHub Actions documentation — authoritative workflow syntax and runners
- OpenSSF "Scorecard" and "SLSA" — supply-chain security frameworks
- GitHub's security hardening for GitHub Actions guide
- "Keeping your GitHub Actions and workflows secure" (Adnan Khan's blog)
- Step Security "Harden-Runner" — runtime monitoring for workflow egress
