---
name: verify-versions-and-dependencies
description: Use when adding, upgrading, or removing a package, or when calling a third-party library whose API or version you have not confirmed. Prevents invented APIs, version mismatches, and needless dependencies. Do not use for standard library code.
---

# Verify Versions and Dependencies

Models mix up major versions, invent plausible method names, and install packages for problems the standard library already solves.

## Rules

- Find the exact version in use. Search the lockfile for that one package, or run `pip show <pkg>` or `npm ls <pkg>` inside the project's own environment. `requirements.txt`, `pyproject.toml`, and `package.json` may give only a range.
- Confirm an uncertain name, parameter, or flag from the installed source, its type hints, `--help`, or the official docs for that version. Do not guess.
- Do not mix major versions, such as Pydantic v1 `.dict()` with v2 `.model_dump()`, or React Router v5 `Switch` with v6 `Routes`.
- Use the libraries the project already has. Do not add a second HTTP client or logger.
- Add a dependency only when the task needs it and the user agrees. First check its exact name, publisher, license, and recent releases on the official registry, because near-miss names can be malicious.
- Add packages with the project's package manager, so the manifest and lockfile change together. Never edit a lockfile by hand.
- Do not upgrade unrelated packages. For a major upgrade, read the migration notes and run the tests.

## Example

Bad:
Calling `user.dict()` from memory in a Pydantic v2 project, or installing a package to flatten a nested list.

Good:
Searching the lockfile with `rg -A 2 'name = "pydantic"' poetry.lock`, seeing v2, using `.model_dump()`, and flattening the list with a comprehension.
