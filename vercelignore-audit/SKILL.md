---
name: vercelignore-audit
description: "Audits, safely configures, and verifies project .vercelignore files without breaking production builds or touching application architecture."
risk: low
source: user-defined
date_added: "2026-09-22"
---

# Vercel Ignore Audit & Optimization

Guide for safely auditing, creating, maintaining, and verifying `.vercelignore` files across web projects deployed to Vercel.

## Core Mandates
- **Zero Architecture Changes:** Do not modify UI, features, backend, database, API, routing, or code architecture.
- **Zero Accidental Deletions:** Do not delete files simply because they are large.
- **Dependency & Import Tracing:** Always verify if an asset, directory, or script is imported before ignoring it.
- **Mandatory Production Verification:** Always execute a full production build (`npm run build`, `next build`, etc.) after modifying `.vercelignore`.
- **Project Boundary Isolation:** In parent directories housing multiple projects, treat each project independently. Never apply a single global `.vercelignore` at the container level unless the container itself is the deployed entity.

---

## Multi-Project / Parent Workspace Protocol
When invoked in a workspace that contains multiple sub-projects:
1. **Scan & Discover First:** Detect all project roots (via `package.json`, `next.config.*`, `index.html`, etc.).
2. **Isolate Deployment Target:** Determine which specific sub-projects are deployed or intended for deployment to Vercel (look for `.vercel/project.json`, Vercel SDK packages like `@vercel/blob` / `@vercel/postgres`, or live deployment URLs in documentation).
3. **Scope Ignore Files:** Create or update `.vercelignore` strictly at each individual project root. Do NOT create a `.vercelignore` at the parent container level.
4. **Omit Non-Vercel Projects:** Do NOT generate `.vercelignore` files for unrelated static or local-only projects that are not deployed to Vercel unless explicitly requested.

---

## The 6-Phase Workflow

### Phase 1 — Inspect
1. Check if `.vercelignore` already exists.
2. Check `.gitignore` for existing project ignore patterns.
3. Identify framework (e.g., Next.js App Router, Vite, Astro), package manager, build scripts, and output directory (`.next`, `dist`, `out`).
4. Trace required directories versus development/test/doc artifacts:
   - Git & CI (`.git/`, `.github/`)
   - Local env files (`.env*.local`, `.env`)
   - Logs & temporary files (`*.log`, `.tmp/`)
   - Editor/OS files (`.vscode/`, `.idea/`, `.DS_Store`, `Thumbs.db`)
   - Local build caches (`*.tsbuildinfo`)
   - Documentation & standalone design/diagram files (`docs/`, `diagram-*.html`, `*.md`)
   - Test suites and coverage (`coverage/`, `.nyc_output/`, `test*.js`, `scratch/`)

### Phase 2 — Safety Check (Strict Invariants)
NEVER ignore these directories unless proven unused and excluded by design:
- `src/` (or root source folders: `app/`, `pages/`, `components/`, `lib/`, `utils/`)
- `public/` (and runtime assets)
- `package.json`, lockfiles (`package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`)
- Framework config files (`next.config.ts`, `postcss.config.mjs`, `tsconfig.json`)
- Schema files required for build-time generation (e.g. `prisma/schema.prisma`)

### Phase 3 — Create / Update `.vercelignore`
- If updating, preserve valid project-specific entries.
- Group patterns into clear logical sections:
  1. Dependencies & Package Managers
  2. Git & Version Control
  3. Local Environment & Secrets
  4. Build Caches & TypeScript Artifacts
  5. Local Dev Logs & Temporary Files
  6. IDE & OS Artifacts
  7. Test Files, Coverage & Scratch Scripts
  8. Documentation & Non-Production Assets
  9. Platform-Specific Native Binaries (e.g. Windows DLLs/node binaries on Linux build runners)

### Phase 4 — Large Asset Scan
Scan project files (excluding `node_modules`, `.git`, `.next`) and categorize the largest files:
- **KEEP:** Actively referenced in production UI or runtime.
- **OPTIMIZE:** High-resolution assets that can be converted (e.g. PNG to WebP/AVIF).
- **MOVE OUT OF DEPLOYMENT:** Large media, archives, or user content suited for object storage (e.g., Supabase Storage, S3).
- **IGNORE:** Standalone design files, test files, or documentation not imported by the bundle.
- **REMOVE:** Dead files with user approval.

### Phase 5 — Verification
1. Run the project's production build (`npm run build`).
2. Verify TypeScript typechecking and linting.
3. Verify that all referenced assets and routes resolve properly.
4. Verify `.vercelignore` syntax and negation rules.

### Phase 6 — Structured Reporting
Deliver a comprehensive report covering:
1. Prior existence of `.vercelignore`.
2. Explicit changes made.
3. Inventory of ignored patterns and the safety justification for each.
4. Large file inventory and status.
5. Storage recommendations for external assets.
6. Build verification status.
