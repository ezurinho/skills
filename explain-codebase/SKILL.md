---
name: explain-codebase
description: Maps an unfamiliar codebase and explains its architecture, main flows, and where to make changes, optionally writing an onboarding guide. Use when the user is new to a repository, asks "how does this project work", "where is X handled", or wants an architecture overview.
---

# Explain a Codebase

Give a newcomer the mental model that normally takes a week of reading: what the pieces are, how a request flows through them, and where to make typical changes.

## 1. Survey (breadth first)

- Top-level layout: `ls`, then one level deeper into source directories. Note tests, docs, scripts, deploy configs.
- Manifests and build files to identify languages, frameworks, and key dependencies. Dependencies say a lot: an ORM, a queue client, a web framework.
- Entry points: `main` packages, `cmd/`, `__main__.py`, `manage.py`, server bootstrap files, `package.json` `bin`/`scripts`, Dockerfile `CMD`/`ENTRYPOINT`.
- Existing docs: README, `docs/`, ADRs, `CLAUDE.md`, `CONTRIBUTING.md`. Trust code over docs when they disagree, and point out the disagreement.
- Size and hotspots: `git ls-files | wc -l`, and the most frequently changed files: `git log --format= --name-only | sort | uniq -c | sort -rn | head -20`.

## 2. Trace the main flows (depth second)

Pick the 2–3 most important flows (e.g. "HTTP request to DB write", "job is enqueued and processed", "CLI command runs") and follow each through the code from entry point to side effect, noting file and function names along the way.

## 3. Explain

Structure the answer as:

1. **One-paragraph summary**: what the system does and its main building blocks.
2. **Architecture diagram**: a Mermaid `flowchart` of components and data stores (keep it under ~12 nodes).
3. **Directory guide**: a table of important directories with a one-line purpose each.
4. **Key flows**: each traced flow as numbered steps with `path/to/file.go:FuncName` references.
5. **Core concepts**: domain terms and the main types/models, with where they are defined.
6. **How to…**: where to add an endpoint, add a DB migration, add a config option, run tests, run locally.
7. **Gotchas**: surprising conventions, generated code not to edit by hand, global state, legacy areas.

Cite real paths for every claim so the reader can verify it. Say explicitly when something is inferred rather than confirmed.

If the user wants it saved, write it to `docs/ARCHITECTURE.md` (or the location they name) rather than only printing it.
