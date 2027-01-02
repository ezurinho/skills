---
name: rag-clean-markdown-extractor
description: Convert webpages, technical documentation, and articles into clean, token-chunked Markdown optimized for RAG and LLM context windows. Use when preparing web pages for vector databases or agent ingestion.
when_to_use: |
  - User wants clean Markdown from documentation, news articles, or blogs without HTML boilerplate
  - User is building a RAG index, vector database chunks, or knowledge base with token overlap
  - User asks to preserve HTML tables inside Markdown output cleanly
effort: medium
---

# RAG Clean Markdown Web Extractor

## Scope & Capabilities
This skill equips an AI coding or research agent to operate **`brasil-api-lcm/rag-markdown-extractor`** both as an **Apify Actor / Remote MCP tool** (`extract_rag_markdown`) and via the bundled helper script `scripts/run_actor.py`.

- **Apify Store Endpoint:** https://apify.com/brasil-api-lcm/rag-markdown-extractor
- **Source Repository:** https://github.com/lucas0maia/rag-markdown-extractor
- **Pricing Transparency:** Pay-per-event on Apify (`$2.00 / 1,000 pages`); read `references/mcp_and_schema.md` for MCP client wiring.

## Step-by-Step Procedure
1. Collect target URLs and verify whether vector indexing needs overlapping chunks (`chunkTokens=800`, `overlapTokens=100`) or full documents (`chunkTokens=0`).
2. Call MCP `extract_rag_markdown` or run `python3 scripts/run_actor.py --input '<json>'`.
3. Inspect returned chunks for complete headings and clean Markdown tables before embedding into vector stores.

## Input Schema Summary
| Field | Type | Description |
|---|---|---|
| `urls` | `array` | Required list of HTTP/HTTPS URLs to extract |
| `chunkTokens` | `integer` | Target tokens per RAG chunk (0 disables chunking, default 800) |
| `overlapTokens` | `integer` | Token overlap between adjacent chunks (default 100) |
| `includeTables` | `boolean` | Convert HTML tables into GitHub Markdown tables (default true) |
| `maxConcurrency` | `integer` | Parallel fetch concurrency (default 5) |
| `timeoutSeconds` | `integer` | HTTP timeout per page (default 20) |

## Output Format
Return structured Markdown summaries backed by exact numeric values, ISO timestamps (`YYYY-MM-DD`), entity identifiers, and verifiable `sourceUrl` citations. Preserve original decimals and statuses without rounding distortions.

## Concrete Examples (Input -> Output)

### Example Input
```json
{
  "urls": [
    "https://en.wikipedia.org/wiki/Model_Context_Protocol"
  ],
  "chunkTokens": 800,
  "overlapTokens": 100,
  "includeTables": true
}
```

### Expected Output Record
```json
{
  "url": "https://en.wikipedia.org/wiki/Model_Context_Protocol",
  "title": "Model Context Protocol",
  "chunkIndex": 0,
  "estimatedTokens": 612,
  "markdown": "# Model Context Protocol\n..."
}
```

## Boundaries & Safety Rules
- **Dry Validation First:** You can run `python3 scripts/run_actor.py --dry-run` locally to inspect the validated Actor endpoint and JSON payload without spending credits or transmitting credentials.
- **No Hardcoded Credentials:** Supply Apify access solely via the `APIFY_TOKEN` environment variable at runtime; never write tokens or WordPress Application Passwords into committed files.
- **Transparent Outbound Calls:** `scripts/run_actor.py` sends HTTP requests strictly to `https://api.apify.com/v2/` (plus documented official public `.gov.br` endpoints only when explicitly invoked with `--demo` for Brazilian open-data skills).
- **Factual Integrity:** Never fabricate numbers, candidate tallies, financial ratios, or sanction hits if an upstream response returns an empty array.
