---
name: real-tests-and-verification
description: Use when writing or changing tests, running a test suite, or confirming that a fix or feature works, including UI changes. Prevents weakened assertions, over-mocking, and unverified claims. Do not use for finding a bug's cause (use fast-root-cause-debugging).
---

# Real Tests and Verification

A green result means nothing if the test was weakened to pass or never ran after the last edit.

## Rules

- For a bug, write a failing test or run a failing command before changing the code. Confirm that it fails for the expected reason.
- Never weaken an assertion, skip a test, or delete one to get a pass. If the test itself is wrong or the requirement changed, say so and explain the edit.
- Mock external boundaries such as third-party APIs and clocks. Never mock the logic under test.
- Use a real test database for code that depends on queries, constraints, or transactions. A mocked database cannot catch those bugs. Never run tests against production.
- Cover each distinct behavior once: normal input, boundaries, invalid input, and the failure path. Add more for money, permissions, or data loss. Skip repeated happy-path tests.
- Follow the project's test framework and layout.
- Tests must not depend on order, real time, or the network. Report a flaky test instead of re-running it until it passes.
- For a UI change, open the page, use the changed feature, and check the browser console and a narrow screen. If you have no browser, say it was not checked visually.
- Run the relevant tests and linter after your final edit. While fixing, re-run only what failed.
- Report the exact command and the passed, failed, and skipped counts. Say so if you did not run the full suite.

## Example

Bad:
`assert calculate_discount(100, 20) == 80` fails with `85`, so the agent changes it to `>= 80` and says "All tests pass."

Good:
The agent keeps the assertion, fixes the formula in `pricing.py`, and reports: "Ran `pytest tests/test_pricing.py`: 4 passed, 0 failed, 0 skipped. Full suite not run."
