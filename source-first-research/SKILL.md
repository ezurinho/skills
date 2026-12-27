---
name: source-first-research
description: >-
  Research technical questions from primary sources and report evidence with
  version and date: official docs, changelogs, source code, and live pages.
  Use when looking up a library API, checking version compatibility, verifying
  a claim, comparing tools, reading release notes, answering "is this still
  true", or when the user asks to search the web, check the docs, or fact-check
  something. Also use before asserting behavior that may have changed.
---

# Source-first research

Answer from evidence, not memory. Model knowledge has a cutoff and drifts on APIs, versions, pricing, and defaults. This skill defines how to look things up and how to report confidence.

## 1. Frame the question

Before searching, write one line: what exactly must be true or false.

Classify freshness:

| Kind | Example | Source |
|---|---|---|
| Stable | language syntax, math, HTTP semantics | reasoning or a standard |
| Versioned | API signature, CLI flag, config key | docs for the pinned version |
| Live | release, price, security advisory, deprecation | vendor page or registry, dated |
| Contested | benchmark, "best" tool, performance claim | primary data plus methodology |

If the project pins a version, that version wins over "latest".

## 2. Source hierarchy

1. Official documentation for the exact version.
2. Changelog, release notes, RFC, OpenAPI/schema, source code.
3. Maintainer issue, pull request, or blog.
4. Community posts (Stack Overflow, blogs, forums) as leads only.

Never cite an AI answer, an SEO listicle, or a search snippet as evidence.

## 3. Retrieve

- Library docs: `context7` → `resolve-library-id` with the official name, then `query-docs` with one concept per call. Include the programming language when it matters.
- Exact page: `webfetch` the canonical URL; prefer `/docs/`, `/changelog`, `/releases`.
- Discovery: `websearch`, then open the primary result. Snippets are not sources.
- Local truth first: `package.json`, lockfile, `pyproject.toml`, `Cargo.toml`, `go.mod`, `.nvmrc`, `Dockerfile`. The installed version decides which docs apply.
- For runtime behavior, reproduce locally before trusting prose.

## 4. Cross-check

- A claim that changes code, money, security, or a user decision needs two independent primary sources, or one primary source plus a local reproduction.
- A single source is acceptable for low-stakes facts; label it.
- Check the publication or update date. Docs older than the current major version are suspect.
- Look for "deprecated", "renamed", "breaking", and migration notes before quoting an API.
- If sources disagree, say so and show both; do not average them.

## 5. Classify the result

Use exactly one label:

- **Verified** — primary source for the matching version, with link and date.
- **Inferred** — reasoned from verified facts but not stated by a source.
- **Unverified** — no reliable source found. Say it and do not build on it.

Citation format: `[Page title](https://...) (vX.Y, updated YYYY-MM)`.

## 6. Report

Answer first, evidence second:

```
Answer: <one or two sentences>
Confidence: verified | inferred | unverified
Evidence: <links with version and date>
Gaps: <what could not be confirmed, or "none">
```

For code answers, name the version the snippet targets. Do not present an untested snippet as working.

## 7. Stop conditions

- Stop when a primary source answers the question.
- After three failed retrieval attempts, report what is missing instead of guessing.
- Do not pad the answer with unrelated links.
- Do not keep searching to avoid committing to an answer.

## 8. Anti-patterns

- Using "latest" docs when the project pins an older major.
- Trusting a search snippet without opening the page.
- Citing a 2022 blog for a 2026 API.
- Quoting a vendor benchmark as neutral.
- Reporting inference with the confidence of a verified fact.
- Ignoring deprecation warnings because the old call still works.
- Hiding uncertainty behind confident prose.

## 9. Example

Question: "Can this project read TOML with the standard library?"

1. Read `pyproject.toml` → requires Python 3.14.
2. Check the Python docs for `tomllib` and the version it was added in.
3. Confirm the project does not need write support, which the module lacks.
4. Report: `Answer: yes, tomllib is in the 3.11+ stdlib and reads binary TOML; it cannot write. Confidence: verified. Evidence: [tomllib docs](https://docs.python.org/3/library/tomllib.html) (3.14, 2026).`
