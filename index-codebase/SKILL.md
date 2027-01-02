---
name: index-codebase
description: Index and semantically search a local codebase with the global codebases/QMD CLI. Use when the user provides a repository path and wants to index or explore it, find implementations or architectural patterns, query an unfamiliar OSS checkout, refresh an existing local index, or remove a repository index without cloud AI services or API keys.
---

# Index Codebase

Use the local `codebases` CLI. It separates implementation source, agent rules, and reference documentation, then provides BM25, vector, hybrid, and locally reranked retrieval.

## Index a repository

1. Resolve the supplied path to an absolute Git root with `git -C <path> rev-parse --show-toplevel`. Accept a readable non-Git directory only when the user clearly intends it.
2. Run `codebases doctor`. Stop if QMD or the local models are unavailable; explain the failing prerequisite.
3. Choose a lowercase hyphenated collection name. Prefer the repository name. Check `codebases list` first and use a distinguishing owner or short path hash when the name would collide with another checkout.
4. Run `codebases add <absolute-root> <collection-name>`.
5. Verify with one representative scoped query:

   ```bash
   codebases source <collection-name> "<implementation question>"
   ```

6. Report the collection name, indexed root, verification result, and the most useful next query. Complete only after retrieval returns evidence from the supplied repository.

Do not install hooks or the global refresh agent unless the user asks for automatic updates. Do not fetch, checkout, edit, build, or execute repository code merely to index it.

## Search

Choose the narrowest lane that answers the question:

- `codebases source <name> <query>` — implementations, call sites, tests, and configuration.
- `codebases guide <name> <query>` — prescriptive `AGENTS.md`/`CLAUDE.md` rules.
- `codebases reference <name> <query>` — README, architecture, and maintained documentation.
- `codebases query <question>` — cross-collection hybrid semantic and lexical retrieval.
- `codebases deep <question>` — hybrid retrieval with the local reranker; use when normal retrieval is ambiguous.
- `codebases search <terms>` — exact or identifier-heavy BM25 lookup.
- `codebases vsearch <question>` — vector-only similarity search.

Prefer `source`, `guide`, or `reference` for repository-specific questions. Use global `query` or `deep` only when cross-repository evidence is useful. Open decisive hits with `codebases get <qmd-path>` before making detailed claims.

## Refresh and cleanup

- Refresh one index with `codebases update <name>`.
- Remove it with `codebases remove <name>`.
- For a path under `/tmp` or `/private/tmp`, state that the index persists after the checkout is deleted and always provide the removal command.
- If the source directory no longer exists, remove its collections rather than repeatedly refreshing a broken path.

## Privacy boundary

Keep indexing, embeddings, query expansion, and reranking local. Never request or configure an AI API key. Do not upload source or query text to an AI service. QMD may download missing open-weight models from Hugging Face on first use; disclose this if a download occurs.
