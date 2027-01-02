---
name: html-table-to-json-extractor
description: Extract HTML tables from any webpage into typed JSON records, CSV-ready arrays, and clean Markdown tables with zero layout noise. Use when scraping financial statistics, pricing grids, or Wikipedia tables.
when_to_use: |
  - User wants structured JSON rows parsed directly from HTML tables on a URL
  - User needs to filter out tiny layout tables using a minimum row threshold
  - User asks to convert web data tables into Markdown or JSON for spreadsheets or BI tools
effort: medium
---

# HTML Table to Structured JSON & Markdown Extractor

## Scope & Capabilities
This skill equips an AI coding or research agent to operate **`brasil-api-lcm/html-table-to-json-mcp`** both as an **Apify Actor / Remote MCP tool** (`extract_html_tables`) and via the bundled helper script `scripts/run_actor.py`.

- **Apify Store Endpoint:** https://apify.com/brasil-api-lcm/html-table-to-json-mcp
- **Source Repository:** https://github.com/lucas0maia/html-table-to-json-mcp
- **Pricing Transparency:** Pay-per-event on Apify (`$1.00 / 1,000 tables`); read `references/mcp_and_schema.md` for MCP client wiring.

## Step-by-Step Procedure
1. Set `minRows` to at least 2 (or 5 on content-heavy sites) so navigation layout tables are filtered out.
2. Call MCP `extract_html_tables` or run `python3 scripts/run_actor.py --input '<json>'`.
3. Validate inferred column header names and export `rows` as clean JSON or CSV.

## Input Schema Summary
| Field | Type | Description |
|---|---|---|
| `urls` | `array` | Required list of URLs containing HTML tables |
| `minRows` | `integer` | Minimum data rows to ignore layout tables (default 2) |
| `includeMarkdown` | `boolean` | Include rendered Markdown table alongside JSON rows (default true) |
| `maxTablesPerPage` | `integer` | Maximum tables captured per URL (default 20) |
| `timeoutSeconds` | `integer` | HTTP timeout per page (default 20) |

## Output Format
Return structured Markdown summaries backed by exact numeric values, ISO timestamps (`YYYY-MM-DD`), entity identifiers, and verifiable `sourceUrl` citations. Preserve original decimals and statuses without rounding distortions.

## Concrete Examples (Input -> Output)

### Example Input
```json
{
  "urls": [
    "https://en.wikipedia.org/wiki/List_of_countries_by_GDP_(nominal)"
  ],
  "minRows": 5,
  "includeMarkdown": true
}
```

### Expected Output Record
```json
{
  "url": "https://en.wikipedia.org/wiki/List_of_countries_by_GDP_(nominal)",
  "tableIndex": 0,
  "headers": [
    "Country/Territory",
    "IMF Forecast",
    "Year"
  ],
  "rowCount": 212,
  "rows": [
    {
      "Country/Territory": "United States",
      "IMF Forecast": "29,167,779"
    }
  ]
}
```

## Boundaries & Safety Rules
- **Dry Validation First:** You can run `python3 scripts/run_actor.py --dry-run` locally to inspect the validated Actor endpoint and JSON payload without spending credits or transmitting credentials.
- **No Hardcoded Credentials:** Supply Apify access solely via the `APIFY_TOKEN` environment variable at runtime; never write tokens or WordPress Application Passwords into committed files.
- **Transparent Outbound Calls:** `scripts/run_actor.py` sends HTTP requests strictly to `https://api.apify.com/v2/` (plus documented official public `.gov.br` endpoints only when explicitly invoked with `--demo` for Brazilian open-data skills).
- **Factual Integrity:** Never fabricate numbers, candidate tallies, financial ratios, or sanction hits if an upstream response returns an empty array.
