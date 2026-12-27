# TypeScript & Code Architecture

> **Version:** 1.0.0 | **Updated:** 2026-04-06 | **Category:** Engineering Foundations

## When to Activate

- Writing or reviewing TypeScript code in any project
- Designing module boundaries, folder structure, or package architecture
- Building reusable component or utility libraries
- Integrating with APIs (REST, tRPC, GraphQL) using typed contracts
- Refactoring existing code or reducing blast radius of changes
- Setting up or modifying a monorepo (Turborepo, Nx)
- Working on SKOUTEX, ExtraNinety, SuperNinety, DIAN, SerenaTech, or Piscilimp

## Core Rules (always enforce)

1. **Strict mode, no exceptions.** `"strict": true` in every `tsconfig.json`. Never use `// @ts-ignore` or `any` without a code-review-worthy comment explaining why. ([typescriptlang.org](https://www.typescriptlang.org/tsconfig/#strict))
2. **Types express intent, not just shape.** Use branded types for IDs (`UserId`, `ProjectId`), discriminated unions for state machines, and `satisfies` to validate literals without widening. Prefer `type` for data shapes, `interface` for extendable contracts.
3. **Contract-first API integration.** Define the API schema (OpenAPI, tRPC router, or Zod schema) FIRST. Generate or derive client types from the schema. Never hand-write API response types that drift from the server.
4. **Single source of truth for shared types.** Shared types live in one package (`packages/types` or `packages/shared`). App code imports from there. Never duplicate type definitions across apps.
5. **Validate at boundaries, trust internally.** Use Zod (or similar) to parse external input (API responses, user input, env vars) at the boundary. Inside the boundary, trust the types -- no redundant runtime checks.
6. **Barrel exports with intent.** Each module's `index.ts` exports ONLY the public API. Internal helpers stay unexported. This is your module boundary -- breaking it is a breaking change.
7. **Colocate by feature, not by type.** Group files by feature (`features/projects/`) not by kind (`components/`, `hooks/`, `utils/`). Each feature folder is self-contained with its types, components, hooks, and tests.
8. **Small surface area, deep modules.** Modules should have a narrow public API (few exports) with substantial internal logic. Prefer fewer, richer modules over many thin wrappers.
9. **Refactor behind the interface.** When changing internals, keep the public API stable. Consumers shouldn't need to change. If the public API must change, deprecate-then-remove across two releases.
10. **Monorepo packages own their dependencies.** Each package has its own `package.json` with explicit dependencies. Never rely on hoisting. Internal packages use `"workspace:*"` protocol.

## TypeScript Config Baseline

```jsonc
// tsconfig.json (base -- extend in each package)
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitReturns": true,
    "noFallthroughCasesInSwitch": true,
    "forceConsistentCasingInFileNames": true,
    "exactOptionalPropertyTypes": true,
    "moduleResolution": "bundler",
    "module": "esnext",
    "target": "es2022",
    "lib": ["es2023", "dom", "dom.iterable"],
    "jsx": "react-jsx",
    "isolatedModules": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "resolveJsonModule": true
  }
}
```

## Anti-Patterns (never do)

- `any` without a justifying comment -- use `unknown` + narrowing
- `// @ts-ignore` -- use `// @ts-expect-error` with explanation if unavoidable
- Hand-written API response types that drift from the server schema
- Duplicated type definitions across packages
- Barrel files that re-export everything (`export * from`)
- Feature code split by kind (`components/`, `hooks/`) instead of feature
- Circular dependencies between packages
- Implicit dependency on monorepo hoisting
- Refactoring that changes public API and internals in the same PR
- `enum` for new code -- use `as const` objects or union literals

## File Map

| What | File | Use for |
|---|---|---|
| Type-driven development | `templates/type-driven-development.ts` | Branded types, discriminated unions, satisfies, utility patterns |
| Contract-first API | `templates/contract-first-api.ts` | Zod schemas, OpenAPI codegen, tRPC, type-safe clients |
| Monorepo structure | `templates/monorepo-structure.ts` | Turborepo layout, internal packages, dependency rules |
| Safe refactoring | `templates/safe-refactoring.ts` | Blast radius reduction, deprecation, interface stability |
| Component libraries | `templates/component-libraries.ts` | Reusable packages, barrel exports, versioning |
| Sources | `references/sources.md` | Official docs |
| Full example | `examples/feature-module.ts` | Complete feature module with types, validation, API |

## Quality Gate

Before shipping any TypeScript code:

- [ ] `strict: true` in tsconfig (no overrides)
- [ ] Zero `any` (or each one has a justifying comment)
- [ ] External data validated with Zod at the boundary
- [ ] Shared types imported from single source, not duplicated
- [ ] API types derived from schema (not hand-written)
- [ ] Feature code colocated by feature, not by kind
- [ ] Module barrel exports only the public API
- [ ] No circular dependencies between packages
- [ ] Refactoring PR keeps public API stable (or deprecates first)
- [ ] Internal packages have own `package.json` with explicit deps

## Authoritative Sources

| Topic | Source |
|---|---|
| TypeScript Handbook | [typescriptlang.org/docs/handbook](https://www.typescriptlang.org/docs/handbook/intro.html) |
| Utility Types | [typescriptlang.org/docs/handbook/utility-types](https://www.typescriptlang.org/docs/handbook/utility-types.html) |
| Discriminated Unions | [typescriptlang.org/docs/handbook/narrowing](https://www.typescriptlang.org/docs/handbook/2/narrowing.html) |
| Template Literal Types | [typescriptlang.org/docs/handbook/template-literal-types](https://www.typescriptlang.org/docs/handbook/2/template-literal-types.html) |
| TSConfig reference | [typescriptlang.org/tsconfig](https://www.typescriptlang.org/tsconfig/) |
| Zod (runtime validation) | [zod.dev](https://zod.dev/) |
| Turborepo: Internal Packages | [turbo.build/repo/docs/core-concepts/internal-packages](https://turbo.build/repo/docs/core-concepts/internal-packages) |
| Turborepo: Structuring a Repo | [turbo.build/repo/docs/crafting-your-repository/structuring-a-repository](https://turbo.build/repo/docs/crafting-your-repository/structuring-a-repository) |
| Turborepo: Sharing Code | [turbo.build/repo/docs/handbook/sharing-code](https://turbo.build/repo/docs/handbook/sharing-code) |
| OpenAPI TypeScript codegen | [github.com/astahmer/openapi-zod-client](https://github.com/astahmer/openapi-zod-client) |

See `references/sources.md` for expanded notes.
