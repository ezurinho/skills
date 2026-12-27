---
name: codebase-onboarding
description: >-
  Map an unfamiliar codebase before changing it: read manifests and CI for the
  real run and test commands, find entry points, trace module boundaries, and
  record conventions and gotchas. Use when opening a new or unfamiliar
  repository, when asked "how does this work", "where is X", "how do I run or
  test this", or before planning a change in code you have not touched yet.
---

# Codebase onboarding

Understand before editing. A wrong mental model costs more than a slow start.

## 1. Ground truth, not README claims

Read in this order:

1. `README` — intent, not truth.
2. Manifest and lockfile — language, runtime, package manager, scripts.
3. CI config (`.github/workflows`, `.gitlab-ci.yml`, `Jenkinsfile`) — the commands that actually gate merges.
4. Build files (`Makefile`, `justfile`, `Taskfile`, `Dockerfile`, `docker-compose.yml`).
5. `.env.example`, config schemas, migrations.
6. `docs/`, ADRs, `CONTRIBUTING`.

The lockfile decides the package manager: `package-lock.json` → npm, `pnpm-lock.yaml` → pnpm, `yarn.lock` → yarn, `bun.lock` or `bun.lockb` → bun, `uv.lock` → uv, `poetry.lock` → poetry, `Pipfile.lock` → pipenv, `Cargo.lock` → cargo.

If README and CI disagree, CI wins. Say so.

## 2. Answer four questions first

- How do I install dependencies?
- How do I run the app or the relevant binary?
- How do I run the fastest meaningful test?
- Where does the change I need most likely live?

Write the commands down; run the install and the fast test before reading deeply. A repo that does not build is a finding, not a blocker to hide.

## 3. Map the shape

- Entry points: `main`, `cmd/`, `bin/`, `src/index.*`, server bootstrap, route tables.
- Top-level modules and their responsibility in one line each.
- Dependency direction: what imports what; find cycles only if relevant.
- Data flow for the task at hand: request → handler → service → store.
- Cross-cutting: auth, logging, config, errors, feature flags.
- Tests: unit/integration/e2e layout, fixtures, how to run one test file.

Use `glob` and `grep` before opening files. Read the smallest set that answers the question.

## 4. Extract conventions

Sample 2–3 neighboring files and match them:

- naming and file layout
- error handling and result types
- logging and telemetry
- dependency injection or globals
- test style and assertion library
- formatting and lint rules

Follow the local pattern even if another is "better". Note deviations instead of fixing them mid-task.

## 5. Record the map

If the work will span sessions, write `.opencode/CODEBASE.md` with:

```markdown
# <project> map
- Stack:
- Package manager:
- Install:
- Run:
- Test (fast / full):
- Entry points:
- Modules:
- Conventions:
- Gotchas:
```

Keep it under 60 lines and update it when reality changes. Do not commit it unless the user wants it shared.

## 6. Verify assumptions

- Run the fast test command and record the result.
- Open one route or handler end to end before claiming to understand it.
- Check the runtime version against the manifest; mismatches explain many "works on my machine" bugs.
- If a command fails, capture the exact error before changing anything.

## 7. Stay read-only until the map is done

No refactors, formatting, dependency bumps, or "quick fixes" during onboarding. If you spot a bug, write it down and finish the map.

## 8. Stop conditions

Stop when you can answer: how to run, how to test, where the change goes, and what could break. If a question remains, name it explicitly instead of guessing.

## 9. Anti-patterns

- Trusting the README's commands without checking CI.
- Reading every file instead of tracing the relevant path.
- Assuming the package manager from the README.
- Editing before the baseline test run.
- Copying patterns from a different repo.
- Calling a repo "simple" before running its tests.

## 10. Checklist

- [ ] Install command confirmed from manifest or CI
- [ ] Fast test run and result recorded
- [ ] Entry point and relevant path traced
- [ ] Conventions sampled from neighboring code
- [ ] Map written if multi-session
- [ ] Open questions listed
