---
name: javascript-standards
description: JavaScript and TypeScript coding standards - module style, naming, async correctness, error handling, types, security, Node specifics, and tests. Use when writing, reviewing, or refactoring any .js/.mjs/.cjs/.ts/.tsx file, or when a plan or task touches JavaScript or Node code.
---

# JavaScript / TypeScript standards

Applies to every `.js` `.mjs` `.cjs` `.ts` `.tsx` file. Extends the root constitution: smallest viable change, clarity over cleverness, fail loud at boundaries, no secrets.

**Match the file you are editing first.** An existing repo convention beats a rule here; if the two conflict, follow the repo and note the divergence rather than reformatting unrelated code.

## Non-negotiables

| Rule | Why |
|------|-----|
| No `var` | Block scoping only: `const` by default, `let` when reassigned |
| No `==` / `!=` | Use `===` / `!==`; the one exception is `x == null` to catch null and undefined together |
| No floating promises | Every promise is awaited, returned, or explicitly handled |
| No empty `catch` | Swallowing an error hides the failure that matters |
| No `eval` / `new Function` on input | Arbitrary code execution |
| No secrets in source | Read from env; never commit keys, tokens, or `.env` |
| No `any` as a shortcut | Use `unknown` and narrow, or write the real type |

## 1. Modules and structure

1. ESM (`import` / `export`) for new code; only use CJS when the package or host requires it
2. Prefer named exports; a default export only when the module has one obvious subject
3. No deep relative chains (`../../../`) - use a path alias or move the file
4. One concern per module; split when a file grows past roughly 300 lines of logic
5. Import order: node builtins, external deps, internal aliases, relative - blank line between groups
6. No side effects at import time beyond constant definitions

## 2. Naming

- `camelCase` for variables and functions, `PascalCase` for classes, types, and components
- `SCREAMING_SNAKE_CASE` only for module-level constants that are truly fixed
- Booleans read as predicates: `isReady`, `hasAccess`, `shouldRetry`
- Async functions describe the result, not the mechanism: `fetchUser`, not `doFetchUserAsync`
- No abbreviations outside the repo vocabulary; `i`, `j`, `id`, `db` are fine

## 3. Functions

1. One job per function; extract when a block needs a comment to explain what it does
2. Prefer early returns over nested `if` pyramids
3. Three or more parameters: take an options object
4. Default and rest parameters over `arguments` and manual `undefined` checks
5. Pure where practical - a function that both computes and writes is two functions

## 4. Async correctness

1. `async`/`await` over `.then()` chains; do not mix both in one function
2. Independent work runs concurrently with `Promise.all`; sequential `await` in a loop must be deliberate
3. Use `Promise.allSettled` when partial failure is acceptable, and inspect every result
4. Never `await` inside a `for` loop just to keep code tidy - that serializes network calls
5. Every external call has a timeout or an abort signal
6. Do not create a promise you never consume; do not wrap an already-async value in `new Promise`

```js
// bad - serial, and one rejection loses the rest
for (const id of ids) results.push(await fetchUser(id));

// good
const results = await Promise.all(ids.map((id) => fetchUser(id)));
```

## 5. Errors

1. Throw `Error` (or a subclass), never a string or plain object
2. Preserve context when rethrowing: `throw new Error("loading config failed", { cause: err })`
3. Catch only what you can handle; otherwise let it propagate to a boundary that logs
4. Validate inputs at every boundary - HTTP handler, CLI entry, message consumer, public export
5. Do not use exceptions for expected control flow; return a result value instead
6. Log the error object, not just `err.message` - the stack is the useful part

## 6. Types

1. TypeScript projects run in `strict` mode; plain-JS projects use JSDoc types on exported functions
2. `unknown` at the edges, narrowed before use; `any` needs a comment justifying it
3. Parse external data (API responses, config, request bodies) into a validated shape before use - a type annotation is not a runtime check
4. Prefer `type` for unions and `interface` for object contracts that others extend
5. No non-null assertion (`!`) to silence the compiler; prove the value exists or handle the absence
6. Return types on exported functions are explicit

## 7. Data and immutability

1. Do not mutate function parameters or shared module state
2. Prefer `map` / `filter` / `reduce` over accumulating into a mutable array, unless the loop is clearer
3. `reduce` is for folding to one value; if the accumulator is an array, use `map` or `flatMap`
4. Copy before sorting: `[...items].sort()` - `sort` and `reverse` mutate in place
5. Beware shallow copies - spread does not deep-clone nested objects
6. Use `Object.freeze` for exported constant tables

## 8. Security

1. Validate and normalize every input crossing a trust boundary
2. Never build SQL, shell commands, or HTML by string concatenation - use parameterized queries, argument arrays, and safe DOM APIs
3. No `child_process.exec` with interpolated input; use `execFile` or `spawn` with an argument array
4. Resolve and contain user-supplied paths before touching the filesystem; reject anything escaping the intended root
5. Secrets come from `process.env`, are never logged, and never appear in error messages returned to callers
6. Do not disable TLS verification, even in development
7. Keep dependencies few and current; a new dependency needs a reason in the plan

## 9. Node specifics

1. Use the `node:` prefix for builtins: `import fs from "node:fs/promises"`
2. Async fs APIs in request paths; sync only at startup
3. Stream large payloads instead of buffering whole files into memory
4. `process.exit` only from a top-level entry point, after flushing output
5. Handle `unhandledRejection` and `uncaughtException` at the process entry - log, then exit non-zero
6. Set `"engines"` in `package.json` when the code needs a specific Node version

## 10. Tests

1. Test behavior through the public surface, not internals
2. Arrange / act / assert, one behavior per test; the name states the expected outcome
3. Cover the risky surfaces the root constitution names: auth, data integrity, money, public APIs
4. Assert on errors too - that the right error is thrown, not merely that something failed
5. No sleeping in tests; use fake timers or await the real signal
6. Tests are deterministic: no live network, no real clock, no shared mutable fixtures

## 11. Tooling

1. Formatting is not a review topic - Prettier (or the repo formatter) decides
2. ESLint errors are blocking; disable comments name the rule and the reason
3. Lint, typecheck, and test scripts all pass before `/converge` reports **Converged**
4. Never weaken a lint rule or a test to make a change pass

## Hook scripts in this repo

The harness hook scripts under `.claude/hooks/` and `claude-plugin/scripts/` have tighter rules:

- Node stdlib only, zero dependencies
- Read JSON from stdin, write Claude Code hook JSON to stdout, write nothing else
- Never throw on malformed input - fall back to allow
- Keep them small and fast; they run on every matching tool call

## Review checklist

Used by `feature-reviewer` on JavaScript diffs:

- [ ] No `var`, no loose equality, no floating promises, no empty catch
- [ ] Inputs validated at boundaries; external data parsed, not just annotated
- [ ] Errors thrown as `Error` with cause preserved; nothing swallowed
- [ ] Concurrency deliberate - no accidental serialization, no unhandled rejection
- [ ] No mutation of parameters or shared state
- [ ] No injection surface (SQL, shell, HTML, path)
- [ ] No secrets, no disabled TLS, no new dependency without justification
- [ ] Types honest - no stray `any` or `!`
- [ ] Tests cover the risky path and assert on failure modes
- [ ] Lint, typecheck, and tests pass
