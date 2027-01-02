---
name: monorepo-structure
description: Organise multi-package repos with pnpm/yarn workspaces, Turborepo/Nx, shared packages, and cached build orchestration
---

# Monorepo Structure

## When to Use
- Multiple apps or services that share code (types, UI components, clients, utilities)
- A single team or small org where atomic cross-cutting changes are common
- You want one CI pipeline, one version of every dependency, one PR for a cross-app refactor
- You need end-to-end type safety between frontend and backend

## When NOT to Use
- Teams that deploy and release on wildly different cadences with no shared code
- Hard tenancy boundaries (open source + proprietary in one repo is painful)
- Very large binaries or datasets that don't belong in git (use LFS or a separate artifact store)
- When your tooling (CI, IDE, git host) can't handle the repo size

## Core Principles
1. **One version of everything**: single lockfile, single TypeScript version, single lint config. No drift.
2. **Explicit package boundaries**: each package has a `package.json` with `exports` and a typed public API.
3. **Cached, incremental builds**: only rebuild what changed, reuse everything else. Local and remote cache.
4. **No circular dependencies**: packages form a DAG. Enforce with tooling.
5. **Apps depend on packages, never the reverse**: `apps/*` consume `packages/*`; packages never import from apps.

## Step-by-Step Execution
1. Pick a package manager with workspaces: **pnpm** (fast, strict, best hoisting) > yarn berry > npm.
2. Layout:
   ```
   repo/
     apps/           # deployable units (web, api, worker)
     packages/       # shared libraries (ui, db, config, types)
     tools/          # repo scripts, codegen, migrations
     .github/workflows/
     pnpm-workspace.yaml
     turbo.json      # or nx.json
   ```
3. Configure workspaces in `pnpm-workspace.yaml`:
   ```yaml
   packages:
     - "apps/*"
     - "packages/*"
     - "tools/*"
   ```
4. Add Turborepo or Nx for task orchestration with caching.
5. Define a shared TS config (`packages/tsconfig/base.json`) that every package extends.
6. Enforce boundaries with `eslint-plugin-boundaries` or Nx tags — no deep imports, no cross-app imports.
7. Set up remote cache (Turbo Cloud, Nx Cloud, or self-hosted S3) so CI and devs share build artifacts.

## Anti-Patterns

Bad — deep cross-package import, no public API:
```typescript
import { parseInvoice } from "../../packages/billing/src/internal/parser";
```

Good — import from the package's public entry:
```typescript
import { parseInvoice } from "@acme/billing";
```
```json
// packages/billing/package.json
{
  "name": "@acme/billing",
  "exports": { ".": "./src/index.ts" },
  "types": "./src/index.ts"
}
```

Bad — `turbo.json` without input specificity (cache miss on every unrelated change):
```json
{ "pipeline": { "build": { "outputs": ["dist/**"] } } }
```

Good — declare inputs and deps; cache hits on unrelated changes:
```json
{
  "pipeline": {
    "build": {
      "dependsOn": ["^build"],
      "inputs": ["src/**", "package.json", "tsconfig.json"],
      "outputs": ["dist/**"]
    },
    "test": { "dependsOn": ["build"], "inputs": ["src/**", "test/**"] }
  }
}
```

## Examples
- **Shared types**: `packages/types` exports Zod schemas used by both `apps/api` (validate requests) and `apps/web` (type the client).
- **Shared UI**: `packages/ui` with Tailwind + Radix, consumed by `apps/web` and `apps/admin`, single source of design tokens.
- **Affected-only CI**: `turbo run test --filter=...[origin/main]` runs tests only for packages touched by the PR.

## Architecture Guidance
- Keep **apps thin**: composition, routing, config. All logic lives in packages so it's testable and reusable.
- Layer packages: `types` → `db` → `services` → `ui`/`api`/`worker`. No upward imports.
- One `tsconfig.base.json` with `paths` mapping to package sources for instant IDE type resolution, no build step needed in dev.
- Separate **publishable** packages (go to npm) from **internal** ones with `"private": true` on internal.
- Use Changesets for versioning if you publish, otherwise one commit = one version across the whole repo.

## Performance Considerations
- pnpm's content-addressed store cuts cold `install` from minutes to seconds on repeat clones.
- Turbo remote cache turns a 10-minute CI into 30 seconds when nothing in the affected graph changed.
- `tsc --build` with project references is 5–10x faster than per-package builds from scratch.
- Avoid barrel files (`index.ts` re-exporting everything) — they break tree-shaking and slow down TS.


## ⚠️ Always Research Latest Information

Before applying this skill, verify current information online: framework versions, library APIs, AI model capabilities, prices, regulations, security advisories. Training data is stale. Use WebFetch, WebSearch, `npm view <package>`, or `pip show <package>` to confirm. This skill is a guide — the internet is the source of truth for anything that changes. (See Rule 17 in `~/.claude/rules/`.)

## References
- pnpm workspaces: https://pnpm.io/workspaces
- Turborepo handbook: https://turbo.build/repo/docs
- Nx documentation and "Monorepo Tactics" guide
- Google's "Why Google stores billions of lines of code in a single repository" (CACM 2016)
- Changesets documentation for versioning flows
