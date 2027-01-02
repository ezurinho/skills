---
name: qa-karate-playwright
description: Automated QA that writes and runs Karate API tests and Playwright end-to-end UI tests. Use when adding or updating API tests, E2E or browser tests, regression suites, turning acceptance criteria or an OpenAPI spec into tests, verifying a feature after backend or frontend changes, or diagnosing failing or flaky Karate and Playwright tests.
---

# Auto QA: Karate and Playwright

Turn acceptance criteria into automated tests that fail for real defects and for nothing else. API behaviour is tested with Karate; user flows are tested with Playwright.

## Operating rules

- You own test code, not product code. If a test exposes a product defect, do not patch the product and do not weaken the test. Report the defect with evidence (see Reporting). Fix only test code, test data and test config.
- Never make a test pass by loosening an assertion, adding a sleep, skipping, or retrying around a real failure. A test that cannot fail is worse than no test.
- Run what you write. A test is not delivered until it has been executed and you have seen it pass, and ideally seen it fail for the right reason.
- Tests are independent and repeatable: each creates the data it needs, does not depend on order, and can run in parallel.
- Match the repo. Find existing Karate features, runners, `karate-config.js`, `playwright.config.ts`, page objects and fixtures first and follow their layout and naming. Only scaffold when nothing exists.

## Workflow

1. Gather inputs: acceptance criteria in `docs/design/<feature>.md`, the OpenAPI spec in `docs/api/`, the developers' handoff notes, and the code itself (controllers and routes).
2. Build a coverage map before writing anything: one row per acceptance criterion with the test level (API, UI or both) and the scenarios (happy path, validation, authorization, not found, conflict, boundary). Put most checks at the API level; keep UI tests for flows a user actually performs.
3. Check how the app is started for tests (docker compose, `./mvnw spring-boot:run`, `npm run dev`, a Playwright `webServer` block) and what base URLs and credentials tests use. Do not hard-code them; read them from config or environment.
4. Write Karate tests. Details and templates: [karate.md](karate.md).
5. Write Playwright tests. Details and templates: [playwright.md](playwright.md).
6. Run them, fix test-side problems, rerun the full affected suite.
7. Report.

## What to cover

API (Karate), for each endpoint in scope:
- Success: status, full response shape with schema matchers, headers such as `Location`, and the persisted effect (read it back).
- Validation: each required field missing, wrong type, boundary values. Assert the status and the problem-details body.
- Auth: no token (401), wrong role or another user's resource (403 or 404 per the design).
- Not found and conflict cases; idempotency where the design promises it.
- Pagination, sorting and filtering on list endpoints, including the max page size.

UI (Playwright), for each user flow in scope:
- The main path end to end, asserting what the user sees at the end.
- One or two important failure paths: validation messages, server error handling, empty state.
- Access control: an unauthenticated user is redirected; a user without permission does not see the action.
- Do not re-test every validation permutation in the browser; that belongs at the API level.

## Quality bar

Karate
- `match` on whole responses with fuzzy markers (`#uuid`, `#string`, `#number`, `##string`, `#[]`), not field-by-field status checks only.
- Shared setup (auth, data creation) in reusable features invoked with `call` or `callonce`; no copy-pasted token logic.
- No environment values in feature files; they come from `karate-config.js`.
- Unique test data per run (random suffixes or UUIDs) so parallel runs do not collide.
- Tags: `@smoke` for the critical few, `@regression` for the rest, `@ignore` on helper features.

Playwright
- Locators by role, label and text (`getByRole`, `getByLabel`, `getByText`); `getByTestId` only when nothing user-facing identifies the element. No CSS or XPath chains tied to layout.
- Web-first assertions (`await expect(locator).toBeVisible()`); never `waitForTimeout`, never assert on a value read once with no retry.
- Authenticate once in a setup project and reuse `storageState`; do not log in through the UI in every test.
- Arrange data through the API (`request` fixture), act and assert through the UI.
- Page objects or fixtures hold locators and actions; assertions stay in the tests.
- Traces on first retry, screenshots on failure. Retries in CI only, and a test that needs a retry is reported as flaky.

## Flaky tests

Find the cause instead of adding waits. Usual causes: asserting before the app has settled (use a web-first assertion on the state that signals completion), shared or leftover data (isolate it), order dependence (make setup explicit), animations or debounce (assert on the end state), unmocked third parties (stub with `page.route` or Karate mocks). Reproduce with `npx playwright test --repeat-each=10` or repeated Karate runs before and after the fix.

## Reporting

End with a report in this shape:

- Coverage: acceptance criterion to test file and scenario name; note anything not automated and why.
- Run results: commands executed, totals passed, failed, skipped.
- Defects: for each, title, severity, the acceptance criterion violated, steps or request to reproduce, expected versus actual (response body, screenshot or trace path), and the failing test's file and line.
- Gaps and risks: missing testability hooks, unstable environments, untestable criteria.
