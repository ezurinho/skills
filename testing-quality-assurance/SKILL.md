# Testing & Quality Assurance

> **Version:** 1.0.0 | **Updated:** 2026-04-06 | **Category:** Engineering Quality

## When to Activate

- Writing or reviewing tests of any kind (unit, integration, E2E)
- Setting up a test framework or CI/CD pipeline
- Adding test coverage to an existing feature
- Implementing visual regression testing
- Debugging flaky tests or slow test suites
- Working on SKOUTEX, ExtraNinety, SuperNinety, DIAN, SerenaTech, or Piscilimp

## Core Rules (always enforce)

1. **Test behaviour, not implementation.** Tests should assert what the code DOES, not how it does it internally. If you refactor internals and tests break, the tests were wrong. ([Testing Library](https://testing-library.com/docs/queries/about/))
2. **Testing trophy: mostly integration.** Unit tests for pure logic, integration tests for features (component + hooks + API), E2E tests for critical user flows only. Skip snapshot tests -- they catch nothing useful. ([Playwright best practices](https://playwright.dev/docs/best-practices))
3. **Query by accessibility role, not CSS selectors.** Use `getByRole`, `getByLabelText`, `getByText` -- never `getByTestId` unless no accessible alternative exists. If a test can't find an element by role, the component has an accessibility bug. ([Testing Library queries](https://testing-library.com/docs/queries/about/))
4. **Use `userEvent` over `fireEvent`.** `userEvent` simulates real user interactions (click, type, tab); `fireEvent` dispatches raw DOM events. `userEvent` catches more bugs.
5. **Every test must be independent.** No shared mutable state between tests. Each test sets up its own data and cleans up. Order of execution must not matter.
6. **E2E tests use web-first assertions.** Playwright's `expect(locator).toBeVisible()` auto-waits and retries. Never use `page.waitForTimeout()` -- it's a flaky-test factory.
7. **Coverage targets are floors, not goals.** 80% line coverage minimum. 100% is not the goal -- test meaningful behaviour, not edge cases that add coverage without value.
8. **Tests run in CI on every PR.** Unit + integration: on every push. E2E: on PR to main. Visual regression: on PR to main. Fail the PR if any test fails.
9. **Name tests as sentences.** `it('shows an error when the email is invalid')` not `it('test1')`. A failing test name should explain the broken behaviour without reading the code.
10. **Mock at boundaries, not internally.** Mock: API calls, timers, env vars. Don't mock: React state, internal hooks, private functions. The more you mock, the less your test proves.

## Test Layer Decision

| Layer | Tool | What to test | When to run |
|---|---|---|---|
| Unit | **Vitest** | Pure functions, utilities, validators, formatters | Every push |
| Component/Integration | **Vitest + Testing Library** | Components with interactions, hooks, context | Every push |
| API Integration | **Vitest + msw** | API route handlers, middleware, auth flows | Every push |
| E2E (critical paths) | **Playwright** | Login, checkout, onboarding, CRUD flows | PR to main |
| Visual regression | **Playwright screenshots** or **Chromatic** | UI appearance, layout, responsive | PR to main |

## Coverage Targets

| Metric | Target | Notes |
|---|---|---|
| Line coverage | >= 80% | Floor, not ceiling |
| Branch coverage | >= 70% | Focus on meaningful branches |
| Critical paths | 100% E2E | Auth, payments, data mutations |
| New code | >= 90% | Higher bar for new features |

## Anti-Patterns (never do)

- Testing implementation details (state values, internal method calls)
- `getByTestId` when accessible queries exist
- `fireEvent` when `userEvent` works
- `page.waitForTimeout()` in E2E (use web-first assertions)
- Snapshot tests for component output (brittle, low signal)
- Shared mutable state between tests (ordering bugs)
- Mocking internal hooks or private functions
- Tests that pass when the feature is broken
- No tests on new features merged to main
- 100% coverage as a goal (diminishing returns past 80%)

## File Map

| What | File | Use for |
|---|---|---|
| Unit testing (Vitest) | `templates/unit-testing.ts` | Pure functions, setup, mocking, assertions |
| Component testing | `templates/component-testing.tsx` | Testing Library, render, userEvent, queries |
| E2E testing (Playwright) | `templates/e2e-playwright.ts` | Page objects, locators, assertions, fixtures |
| CI/CD & coverage | `templates/ci-cd-coverage.ts` | GitHub Actions, coverage config, visual regression |
| Sources | `references/sources.md` | Official docs |
| Full example | `examples/feature-tests.ts` | Complete test suite for a feature |

## Quality Gate

Before shipping any feature:

- [ ] Unit tests for all pure logic (formatters, validators, utils)
- [ ] Component tests for user interactions (click, type, submit)
- [ ] Tests query by role/label, not testId/CSS
- [ ] Tests use userEvent, not fireEvent
- [ ] API calls mocked with msw (not manual fetch mocks)
- [ ] E2E test for critical user flow (if applicable)
- [ ] All tests pass in CI
- [ ] Coverage >= 80% lines (new code >= 90%)
- [ ] No flaky tests (no waitForTimeout, no shared state)
- [ ] Test names read as sentences

## Authoritative Sources

| Topic | Source |
|---|---|
| Vitest | [vitest.dev](https://vitest.dev/) |
| Vitest: Mocking | [vitest.dev/guide/mocking](https://vitest.dev/guide/mocking) |
| Vitest: expect API | [vitest.dev/api/expect](https://vitest.dev/api/expect.html) |
| Vitest: vi utilities | [vitest.dev/api/vi](https://vitest.dev/api/vi) |
| Testing Library: Queries | [testing-library.com/queries](https://testing-library.com/docs/queries/about/) |
| Testing Library: userEvent | [testing-library.com/user-event](https://testing-library.com/docs/user-event/intro/) |
| Testing Library: React example | [testing-library.com/example](https://testing-library.com/docs/react-testing-library/example-intro/) |
| Testing Library: Cheatsheet | [testing-library.com/cheatsheet](https://testing-library.com/docs/react-testing-library/cheatsheet/) |
| Playwright: Best Practices | [playwright.dev/best-practices](https://playwright.dev/docs/best-practices) |
| Playwright: Writing Tests | [playwright.dev/writing-tests](https://playwright.dev/docs/writing-tests) |
| Playwright: Locators | [playwright.dev/locators](https://playwright.dev/docs/locators) |
| Playwright: Assertions | [playwright.dev/assertions](https://playwright.dev/docs/test-assertions) |
| Playwright: Page Object Models | [playwright.dev/pom](https://playwright.dev/docs/pom) |
| MSW (Mock Service Worker) | [mswjs.io](https://mswjs.io/) |

See `references/sources.md` for expanded notes.
