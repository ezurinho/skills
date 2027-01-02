---
name: tdd-feedback-loops
description: >-
  Enforces small verified steps where feedback rate is the speed limit: failing
  test, pass, refactor; types, lint, and browser checks as needed. Use when
  implementing features, fixing bugs, expanding scope, or when the user mentions
  TDD, feedback loops, outrunning headlights, or unverified large edits.
---

# TDD and feedback loops

## Principles

- Speed limit = feedback frequency. Expand scope only when the last step is green.
- Do not land large unverified blobs.
- Prefer `@file` refs and targeted test runs over pasting whole suites into chat.

## Workflow

1. Name the cheapest useful feedback for this change (unit test, typecheck, lint, build, browser snapshot, log).
2. Make test-design decisions explicit before broad tests:
   - What behavior matters?
   - What is the right unit size?
   - What to mock vs exercise for real?
3. Default loop: write or update a failing test → make it pass → refactor.
4. Run verification in non-watch mode before finishing.
5. For UI work, observe the running app (browser tools or equivalent) when applicable—do not guess visual state.

## Rules

- One small step at a time; if feedback is red, fix before adding more surface area.
- Prefer tests at module interfaces once `deep-modules-architecture` boundaries exist.
- Keep tasks scoped so feedback stays cheap (`token-efficiency` task scoping).

## Sibling skills

- Shared terms for behaviors under test come from `ubiquitous-language`.
- Structure that makes tests cheap points to `deep-modules-architecture`.
- After design alignment via `grill-me`, implement with this loop—not a single speculative dump.
