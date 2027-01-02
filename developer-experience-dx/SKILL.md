---
name: developer-experience-dx
description: Use to improve developer experience — fast feedback loops, one-command setup, clear errors, conventions, test quality
---

# Developer Experience (DX)

## When to Use
- New engineers take more than a day to make their first PR
- `npm run dev` takes > 10 seconds to feedback
- Tests are slow, flaky, or ignored
- Error messages sent engineers on 30-minute debug adventures
- The codebase has three ways to do the same thing

## When NOT to Use
- Bikeshedding formatting when the real problem is architecture
- Adopting new tooling for its own sake rather than a measurable pain
- Pre-PMF, unless DX is actively slowing shipping

## Core Principles
1. Optimise the inner loop: edit → see result. Every second saved is compounded across the team.
2. Errors are UX for developers. Helpful errors are a force multiplier.
3. Conventions beat configuration. Choose one way, document it, enforce it.
4. One-command setup is table stakes. Cloning to running should be `make dev` or similar.
5. Tests are a dev tool, not just a safety net. Fast tests get run.

## Step-by-Step Execution
1. **Measure the inner loop** — stopwatch the edit→reload cycle. Target < 1s for frontend, < 3s for backend.
2. **One-command setup** — `make dev` or `just up` brings up DB, migrations, seed data, app.
3. **Deterministic dev env** — devcontainers, Nix, asdf, or Docker Compose. No "works on my machine".
4. **Hot reload everywhere** — Vite/Turbopack for frontend, tsx/nodemon/Laravel Octane for backend.
5. **Fast tests** — unit tests < 5s, integration tests < 30s. Parallelise. Use test containers.
6. **Good test names** — `it("rejects signup when email already exists")`, not `it("test signup 2")`.
7. **Helpful errors** — wrap third-party errors with context. Zod/Valibot parse errors with field paths.
8. **Linters and formatters** — Biome or ESLint + Prettier, autofix on save. No bikeshedding in reviews.
9. **Typed everything** — strict TypeScript, PHPStan level 8. Let the compiler catch bugs.
10. **README that works** — setup, run, test, deploy. Tested on a fresh clone quarterly.
11. **ADRs** — Architecture Decision Records for non-obvious choices. Short, dated, in-repo.

## Anti-Patterns
- A README that references a Confluence page that references a PDF from 2022
- Error messages like `undefined is not a function` with no stack context
- Three state management libraries in the same frontend
- Tests named `test1`, `test_works`, `test_new`
- A 15-step setup process that includes "ask Steve for credentials"
- Skipping `.env.example` — every new engineer has to guess which vars are required
- Committing only on green CI without local test runs (slow inner loop)

## Examples

### Makefile / justfile (one-command setup)
```makefile
.PHONY: dev setup test lint fmt

setup:
	cp -n .env.example .env || true
	docker compose up -d db redis
	npm ci
	npm run db:migrate
	npm run db:seed
	@echo "Ready. Run: make dev"

dev:
	npm run dev

test:
	npm run test -- --run

lint:
	npm run lint

fmt:
	npm run fmt
```

### Helpful error with context (TypeScript)
```ts
import { z } from "zod";

const Env = z.object({
  DATABASE_URL: z.string().url(),
  STRIPE_SECRET_KEY: z.string().startsWith("sk_"),
  RESEND_API_KEY: z.string().min(10),
});

export const env = (() => {
  const parsed = Env.safeParse(process.env);
  if (!parsed.success) {
    const issues = parsed.error.issues
      .map((i) => `  - ${i.path.join(".")}: ${i.message}`)
      .join("\n");
    console.error(`\nEnvironment configuration is invalid:\n${issues}\n\nCheck .env.example for required variables.\n`);
    process.exit(1);
  }
  return parsed.data;
})();
```

### Devcontainer for deterministic env
```json
{
  "name": "uk-legal-ai",
  "image": "mcr.microsoft.com/devcontainers/typescript-node:20",
  "features": {
    "ghcr.io/devcontainers/features/docker-in-docker:2": {},
    "ghcr.io/devcontainers/features/github-cli:1": {}
  },
  "postCreateCommand": "make setup",
  "forwardPorts": [3000, 5432, 6379],
  "customizations": {
    "vscode": {
      "extensions": ["biomejs.biome", "ms-azuretools.vscode-docker"]
    }
  }
}
```

### Good test names (PHPUnit)
```php
<?php
class SignupTest extends TestCase
{
    public function test_rejects_signup_when_email_already_exists(): void { /* ... */ }
    public function test_sends_welcome_email_after_successful_signup(): void { /* ... */ }
    public function test_creates_default_workspace_on_signup(): void { /* ... */ }
    public function test_does_not_activate_account_until_email_verified(): void { /* ... */ }
}
```

## Architecture Guidance
- **Monorepo vs polyrepo**: monorepo reduces DX friction for small teams. Turborepo, Nx, Moon.
- **Shared tooling config at the root** — one tsconfig, one lint config, one prettier config.
- **Lockfiles committed**, always. Reproducibility comes first.
- **Task runner**: just, make, or npm scripts. Document with `make help`.
- **CI mirrors local** — same commands, same versions. A failing CI should be reproducible locally.

## Performance Considerations
- Vite/Turbopack dev server: cold start < 2s, HMR < 200ms.
- Test parallelisation: Vitest `--pool=threads`, PHPUnit `--parallel`.
- Incremental TypeScript builds (`tsc --build --incremental`) for large repos.
- `--watch` modes everywhere possible. Eliminate the manual re-run.
- Keep CI under 10 minutes. Beyond that, engineers batch commits.

## Always Research Latest Information
Per Rule 17, before applying verify:
- Current state of Biome vs ESLint+Prettier (Biome moves fast)
- Vite vs Turbopack vs Rspack vs esbuild for your stack
- Latest devcontainer features and GitHub Codespaces pricing
- Test runner benchmarks (Vitest, Jest, bun test)
- PHP tooling: Laravel Herd, PHPStan, Pest, Rector versions

## References
- Kent Beck, "Tidy First?"
- Dan Abramov, "Before You memo()"
- GitLab and Basecamp handbooks on developer productivity
- Related skills: `technical-debt-management`, `production-readiness-checklist`
