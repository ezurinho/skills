---
name: bing-search
description: Web search using Bing. No API key required. Use this skill to search the web for current information, facts, documentation, news, or any topic. Triggers when the user asks to search the web, look something up online, find current information, or research a topic.
---

# Bing Search

Search the web via Bing HTML scraping — no API key or dependencies needed, just Python 3 (stdlib only).

## Search

```bash
python3 {baseDir}/scripts/search.py "query"
python3 {baseDir}/scripts/search.py "query" --count 5
python3 {baseDir}/scripts/search.py "query" --json
```

Returns a numbered list of results with title, URL, and snippet. Use `--count` to control how many results to return (default: 10, max: 50). Use `--json` for structured output.

## Fetch Page Content

To read the content of a specific URL from the search results:

```bash
python3 {baseDir}/scripts/fetch.py https://example.com
python3 {baseDir}/scripts/fetch.py https://example.com --limit 3000
python3 {baseDir}/scripts/fetch.py https://example.com --json
python3 {baseDir}/scripts/fetch.py https://example.com --no-verify-ssl
```

Extracts readable text from a web page, stripping scripts, styles, and navigation. Use `--limit` to control character output (default: 5000). Use `--no-verify-ssl` to disable SSL certificate verification if needed (use with caution).

## Workflow

1. Run `search.py` with the user's query
2. Present the results (titles, URLs, snippets) to the user
3. If deeper information is needed, run `fetch.py` on the most relevant URL(s)
4. Summarize the findings

## Notes

- No setup or installation required — uses Python 3 stdlib only
- Results come directly from Bing's HTML search page
- If a query returns no results, try rephrasing with different keywords
- For time-sensitive queries, add the current year to the query for fresher results
- URL validation ensures only http/https URLs are fetched
- Error messages distinguish between parsing failures and genuinely empty search results
- SSL verification can be disabled with `--no-verify-ssl` if encountering certificate errors
