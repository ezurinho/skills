---
name: testing-debugging
description: "Use when writing or fixing tests in PromptForge V2, or when diagnosing a failure: Vitest unit and integration tests, adapter tests with mocked fetch, streaming tests, security tests, Playwright end-to-end flows, build failures, TypeScript errors, runtime exceptions, or a bug that needs a root cause. Invoke for reproducing a bug, writing a regression test, separating mock from live API tests, and for reporting real test results. Skip for feature work that needs no verification and for pure styling."
---

# Testing and debugging (PromptForge V2)

Verification discipline for V2. V1 has its own tests and must not be modified.

## Hard rules

- Work only inside `v2/`. Never edit V1 tests.
- Never delete, skip or weaken a test to make a suite pass. If a test is wrong,
  fix the test and say why.
- Never report a test as passing unless the command actually ran and exited zero.
- Never turn a skipped live API test into a pass. No key means SKIPPED, reported as
  skipped.
- Never claim a build succeeded when it was killed or never ran.

## Test layout

```
v2/lib/ai/__tests__/
  errors.test.ts          error codes, redaction, retry classification
  model-manager.test.ts   catalog queries, defaults, validation
  model-router.test.ts    routing by task and capability
  router.test.ts          manual provider and model selection
  model-catalog.test.ts   live fetch, cache, fallback, parsing
  adapters.test.ts        request shape, streaming, cancellation per provider
  security.test.ts        key leakage, guards, bundle hygiene
  live-api.test.ts        real API calls, skipped without keys
v2/tests/setup.ts         jsdom cleanup and jest-dom matchers
```

Vitest config: `v2/vitest.config.ts`. Scripts in `v2/package.json`:

| Command | Purpose |
|---------|---------|
| `npm test` | unit and integration suites, excludes live tests |
| `npm run test:live` | live API tests only, skipped without keys |
| `npm run live:check` | standalone live provider check script |
| `npx tsc --noEmit` | typecheck |
| `npm run build` | production build |

## Writing a test

- Mock `fetch` at the boundary. Assert the request the adapter built: URL, method,
  headers, body shape. A test that only checks the response is not enough.
- For streaming, feed a fake SSE body and assert the chunk sequence, including the
  terminating chunk and any usage payload.
- Cover the failure paths: non-2xx status, malformed JSON, network error, timeout
  and cancellation. A provider adapter is mostly error handling.
- Keep tests deterministic. No real network, no wall-clock sleeps, no dependence on
  key presence.
- One behaviour per test, named after the behaviour.

## Mock versus live

- Mock tests prove the adapter builds the right request and parses the right
  response. They do not prove the provider is reachable or the key is valid.
- Live tests are separated into `live-api.test.ts` and `scripts/live-api-check.mjs`.
  They read keys from the environment and skip with a clear SKIPPED status when a
  key is absent.
- Report the two groups separately. Never add them into one pass count.

## Debugging a failure

1. Read the actual error. Do not guess from the symptom.
2. Reproduce it with the smallest possible case, usually a single test.
3. Find the root cause before changing code. A stack trace that points at a
   library is usually a symptom; look at what your code passed in.
4. Fix the cause with the smallest safe change.
5. Add a regression test that fails before the fix and passes after.
6. Re-run the full suite, the typecheck and the build.

For each bug, report: what failed, the root cause, the change, and the verification.

## Common failure classes

| Symptom | Usual cause |
|---------|-------------|
| Build fails with missing-suspense-with-csr-bailout | `useSearchParams` without a `<Suspense>` boundary |
| Build killed with no error | sandbox out of memory; report it, do not retry blindly |
| `tsc` cannot find `describe` / `it` | `types` missing `vitest/globals` in tsconfig |
| Module import throws in jsdom | server-only module imported into a client test |
| Test passes locally, fails in CI | real network call or a key read from the environment |
| Stream test hangs | SSE parser waiting for a terminator that never arrives |
| Retry test loops | retrying a non-retryable status such as 401 or 404 |

## Build and memory in the sandbox

- The sandbox has little RAM. Raise the heap for `tsc` and `next build`, and if the
  build is killed, report the out-of-memory failure with the command and the point
  it died.
- Do not disable type checking in the build to make it pass.

## Reporting

- List each check with its real result: typecheck, unit tests, live tests, build.
- Give the actual counts and name any failure.
- State what could not be verified and why.
- Never round a failure up to a pass.

## Common pitfalls

- Deleting a failing test instead of fixing the cause.
- Counting a skipped live test as a pass.
- Claiming a build passed after it was killed.
- Writing a test that hits the real network.
- Fixing a symptom and skipping the regression test.