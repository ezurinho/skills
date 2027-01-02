---
name: folder-structure-standards
description: Organise code with vertical slices, feature folders, consistent naming, co-located tests, and minimal barrel exports
---

# Folder Structure Standards

## When to Use
- Starting a new project, service, or package
- A codebase where "where does this go?" is a recurring question on PRs
- Migrating from a layered (MVC) structure that has become an import spaghetti
- Onboarding — a clear structure cuts ramp-up time significantly

## When NOT to Use
- Tiny projects (< 20 files) where any structure is overhead
- Strictly framework-opinionated layouts (Next.js app router, Rails, Django) — follow the framework
- Legacy codebases mid-migration — pick a direction and converge, don't layer structures

## Core Principles
1. **Organise by feature, not by type**: `features/checkout/*` beats `controllers/`, `models/`, `views/` split across the tree.
2. **Co-locate what changes together**: test next to source, styles next to component, schema next to handler.
3. **Consistent naming**: pick one case per artefact class and never mix. Folders `kebab-case`, React components `PascalCase.tsx`, utilities `camelCase.ts`.
4. **Minimise barrel exports**: they hurt tree-shaking and create hidden circular deps.
5. **Public API per module**: one `index.ts` at the module root defines what's exported; internals stay internal.

## Step-by-Step Execution
1. Pick an organising axis: **vertical slice** (feature folders) for apps, **layered** for pure libraries.
2. Define the file-naming convention in a `STYLEGUIDE.md` or enforce via ESLint `unicorn/filename-case`.
3. For each feature create: `feature/{components,hooks,api,types,__tests__,index.ts}`.
4. Co-locate tests: `foo.ts` + `foo.test.ts` in the same folder — easier to move, rename, delete together.
5. Gate cross-feature imports with `eslint-plugin-boundaries` or path restrictions.
6. Limit `index.ts` to the module's public surface — never re-export everything.
7. Add a `README.md` at the repo root explaining the structure in 15 lines.

## Anti-Patterns

Bad — layered, scattered, hard to delete a feature:
```
src/
  controllers/  userController.ts  orderController.ts  paymentController.ts
  services/     userService.ts     orderService.ts     paymentService.ts
  models/       user.ts            order.ts            payment.ts
  views/        userView.tsx       orderView.tsx       paymentView.tsx
```
Deleting "payment" means touching four folders.

Good — vertical slice, delete = `rm -rf features/payment`:
```
src/features/
  payment/
    components/PaymentForm.tsx
    hooks/usePayment.ts
    api/chargeCard.ts
    types.ts
    __tests__/chargeCard.test.ts
    index.ts           # public API of the feature
```

Bad — mixed case, unclear what's what:
```
src/
  UserProfile.ts
  user_service.ts
  userController.TS
  UTILS/helpers.ts
```

Good — consistent, predictable:
```
src/
  features/
    user-profile/
      UserProfile.tsx         # React component
      useUserProfile.ts       # hook
      userProfileApi.ts       # API client
      index.ts
  shared/
    utils/
      format-date.ts
      format-date.test.ts
```

Bad — god barrel file causing circular imports and large bundles:
```typescript
// src/index.ts
export * from "./features/a";
export * from "./features/b";
export * from "./features/c";
// importing one thing drags in everything
```

Good — explicit, per-module public API:
```typescript
// src/features/checkout/index.ts
export { CheckoutPage } from "./components/CheckoutPage";
export { useCheckout } from "./hooks/useCheckout";
export type { CheckoutState } from "./types";
```

## Examples
- **Frontend (React)**: `src/features/{feature}/{components,hooks,api,types}` + `src/shared/{ui,utils,config}` + `src/app/` for routing/entry.
- **Backend (Node/Go/Python)**: `src/modules/{module}/{handler,service,repository,schema,tests}` + `src/shared/{db,logger,errors}`.
- **Test co-location**: `userService.ts` next to `userService.test.ts`. Integration tests in `__tests__/integration/`.

## Architecture Guidance
- Three top-level folders at most: `features/` (or `modules/`), `shared/`, `app/` (entrypoints).
- A feature can depend on `shared/`, never on another feature directly. Cross-feature communication goes through `shared/` (events, contracts, types).
- Keep the dependency graph a **DAG**: enforce with `madge --circular src` in CI.
- One module = one reason to change. If a module serves two unrelated features, split it.
- Name folders for **business concepts** (`checkout`, `invoicing`), not technical ones (`utils`, `helpers`).

## Performance Considerations
- Flat barrel files defeat tree-shaking — a 2 MB bundle becomes 200 KB when you import only what you need.
- Deep trees (> 5 levels) slow down IDE file search and TS project references. Keep it 3–4 deep.
- Co-locating tests means the test runner's file watcher has fewer directories to scan — noticeable on 10k-file repos.
- Module-scoped `index.ts` files keep TS's incremental compilation fast by bounding the recompile graph.


## ⚠️ Always Research Latest Information

Before applying this skill, verify current information online: framework versions, library APIs, AI model capabilities, prices, regulations, security advisories. Training data is stale. Use WebFetch, WebSearch, `npm view <package>`, or `pip show <package>` to confirm. This skill is a guide — the internet is the source of truth for anything that changes. (See Rule 17 in `~/.claude/rules/`.)

## References
- Kent C. Dodds, "Colocation" (kentcdodds.com/blog/colocation)
- Dan Abramov, "The WET Codebase"
- "Screaming Architecture" — Robert C. Martin
- Feature-Sliced Design methodology: https://feature-sliced.design
- Google TypeScript Style Guide (naming conventions section)
