---
name: akhandagrwl-29__unit-tests-skill
description: Writes comprehensive unit tests for source code by first analyzing the target files and enumerating every execution path (basic/happy-path behavior, branches, loops, boundary and edge cases such as empty/null/zero/max inputs, and error/exception states), then implementing tests that cover that full list using the project's existing test framework and conventions. Use when asked to write, generate, improve, or increase coverage of unit tests for a file, function, class, module, or PR diff.
---

# Comprehensive Unit Test Writer

Write unit tests in two explicit phases: **analyze and enumerate paths first**, **then write tests**. Never skip straight to writing tests from a quick read of the code — the enumeration step is what makes the resulting suite comprehensive instead of superficial.

## Phase 0: Scope the task

Before analyzing, figure out exactly what needs tests:

1. Identify the target: a specific file, function/class, module, or a PR/diff. If the user didn't specify, ask, or infer from the current conversation/changed files (`git --no-pager diff`, `git --no-pager status`).
2. Determine the language and existing test framework/conventions already used in the repo (e.g. Go `testing` + `testify`, Jest/Vitest, pytest, JUnit/Mockito, RSpec, xUnit). Look for:
   - An existing test file next to the target (`foo.go` → `foo_test.go`, `foo.py` → `test_foo.py`, `Foo.java` → `FooTest.java`, `foo.ts` → `foo.test.ts`/`foo.spec.ts`).
   - Test helpers, fixtures, mocking libraries, and naming conventions already in use elsewhere in the repo.
   - The test runner command (check `package.json`, `Makefile`, `go.mod`/CI config, `pytest.ini`/`pyproject.toml`, `pom.xml`/`build.gradle`) so you can run tests after writing them.
3. If a test file for the target already exists, read it fully — you are extending/filling gaps, not duplicating existing cases.

See `references/language-conventions.md` for framework-specific defaults if the repo has no established convention yet.

## Phase 1: Analyze the code and enumerate execution paths

Read the full target file(s), plus anything it directly depends on (called functions, types, constants, error definitions) enough to understand behavior. Do not rely on function names alone — read the actual logic.

For every function/method in scope, produce an explicit written list (in your response, before writing any test code) covering:

1. **Basic/happy-path functionality** — one entry per distinct normal behavior (e.g. each meaningful branch of an `if`/`switch`, each type in a type-switch, each loop with typical non-empty input).
2. **Boundary and edge cases**:
   - Empty/nil/null/zero-value inputs (empty string, empty slice/array/map, nil pointer/interface, zero, `""`, `0`, `false`).
   - Single-element vs. many-element collections.
   - Minimum/maximum/overflow values, off-by-one boundaries (e.g. length 0, 1, N, N+1).
   - Duplicate values, unsorted input where sorting is assumed, whitespace-only strings, unicode/special characters where relevant.
   - Concurrent/async edge cases if the code is concurrent (race conditions, cancellation, timeouts).
3. **Error and failure states**:
   - Every explicit error return, thrown/raised exception, panic, or rejected promise, and the specific condition that triggers each one.
   - Failures from dependencies/collaborators (a mocked DB call fails, an HTTP client times out, a parser gets malformed input) — trace each call to an external dependency and ask "what if this fails or returns an unexpected value?".
   - Invalid/malformed input that should be rejected (wrong type, out-of-range value, invalid format).
4. **State and side-effect paths** (if applicable) — different outcomes depending on object/struct state, ordering of calls, or mutation of shared state.

Use `references/path-analysis-checklist.md` as a systematic prompt while doing this — walk every conditional, loop, early return, error return, and type assertion in the code and ask "what input reaches this line, and is it in my list?".

Present the enumerated list to the user (or inline in your working notes) as a short checklist, e.g.:

```
ParseConfig(path string) (*Config, error)
- [ ] valid config file parses into expected struct
- [ ] second valid config with different optional fields set
- [ ] empty path -> error
- [ ] path does not exist -> error wraps os error
- [ ] file exists but is empty -> error "empty config"
- [ ] file has invalid YAML -> parse error returned
- [ ] file has valid YAML but missing required field -> validation error
- [ ] file has valid YAML with all optional fields omitted -> defaults applied
```

This list is the acceptance criteria for the test suite you're about to write. Every checked-off item must map to at least one test case.

## Phase 2: Write the tests

1. Follow the repo's existing conventions exactly: file naming/location, table-driven vs. individual test functions, assertion library, mocking approach, fixture/builder helpers already defined elsewhere.
2. One test case per enumerated path from Phase 1. Prefer table-driven / parameterized tests (Go subtests, `pytest.mark.parametrize`, Jest `it.each`, JUnit `@ParameterizedTest`) when the cases share shape, to keep the suite readable.
3. Name tests descriptively so the enumerated path is obvious from the test name alone (e.g. `Test_ParseConfig_MissingRequiredField_ReturnsValidationError`, `it("returns validation error when required field is missing")`).
4. Mock/stub external dependencies (network, filesystem, clock, randomness, DB) rather than hitting them for real, unless the repo's convention is integration-style tests.
5. Assert on both the return value/output *and* observable side effects (state mutations, calls made to mocks, errors' type/message where the code contract cares about it) — don't just assert "no error".
6. Keep each test focused on one path; avoid asserting unrelated behavior in the same test.
7. Don't test private implementation details that aren't part of the function's contract — test observable behavior.

## Phase 3: Validate

1. Run the test suite (or at minimum the new/changed test file) using the repo's actual test command. Fix compile errors and failing assertions.
2. Re-check the Phase 1 checklist against the tests you wrote — confirm every enumerated path has a corresponding test, and call out explicitly (to the user) any item you intentionally left uncovered and why (e.g. untestable without a live external service).
3. If the repo has a coverage tool configured, consider running it on the target file to sanity-check nothing significant was missed, but treat the Phase 1 checklist as the source of truth over raw coverage percentage — 100% line coverage can still miss edge-case *values* within a covered line.
4. Report a short summary: what was analyzed, how many paths were enumerated, how many tests were added, and the command used to run them.
