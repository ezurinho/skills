---
name: brazil-cvm-b3-financial-analyst
description: Query official Brazilian CVM and B3 capital markets data including listed companies, FIIs monthly REIT reports, corporate events, and investment funds. Use when analyzing B3 stocks, FII dividends, or CVM filings.
when_to_use: |
  - User researches Brazilian B3 equities, FIIs (REITs) yields/vacancies, or investment funds
  - User asks for Fatos Relevantes, material corporate events, or CVM registered companies
  - User wants structured financial tables from official dados.cvm.gov.br open archives
effort: medium
---

# Brazil CVM & B3 Equities, FIIs & Funds Analyst

## Scope & Capabilities
This skill equips an AI coding or research agent to operate **`brasil-api-lcm/apify-brazil-cvm`** both as an **Apify Actor / Remote MCP tool** (`query_brazil_cvm`) and via the bundled helper script `scripts/run_actor.py`.

- **Apify Store Endpoint:** https://apify.com/brasil-api-lcm/apify-brazil-cvm
- **Source Repository:** https://github.com/lucas0maia/apify-brazil-cvm
- **Pricing Transparency:** Pay-per-event on Apify (`$2.00 / 1,000 records`); read `references/mcp_and_schema.md` for MCP client wiring.

## Step-by-Step Procedure
1. Select `fii_reports` for REITs dividends/equity, `corporate_events` for Fatos Relevantes, or `public_companies` for issuers.
2. Set `onlyActive=true` unless auditing delisted companies.
3. Run via Apify MCP tool `query_brazil_cvm` or `python3 scripts/run_actor.py --input '<json>'`.
4. Present financial ratios in Markdown tables with CNPJ identifiers and official CVM reference dates.

## Input Schema Summary
| Field | Type | Description |
|---|---|---|
| `mode` | `string` | public_companies, fii_reports, corporate_events, investment_funds, or macro_rates |
| `query` | `string` | Company, FII ticker/name, sector, or corporate event keyword |
| `cnpj` | `string` | Optional CNPJ filter |
| `state` | `string` | Optional 2-letter Brazilian state code |
| `year` | `integer` | Reference year for annual CVM ZIP archives (default 2026) |
| `onlyActive` | `boolean` | Filter out canceled/suspended registrations (default true) |
| `maxResults` | `integer` | Max records returned (default 50) |

## Output Format
Return structured Markdown summaries backed by exact numeric values, ISO timestamps (`YYYY-MM-DD`), entity identifiers, and verifiable `sourceUrl` citations. Preserve original decimals and statuses without rounding distortions.

## Concrete Examples (Input -> Output)

### Example Input
```json
{
  "mode": "fii_reports",
  "query": "HGLG",
  "year": 2026,
  "maxResults": 10
}
```

### Expected Output Record
```json
{
  "recordType": "fii_reports",
  "fundName": "CSHG LOGISTICA FDO INV IMOB - FII",
  "cnpj": "11728688000147",
  "dividendYieldPct": 0.78,
  "equityValueBrl": 5240000000.0
}
```

## Boundaries & Safety Rules
- **Dry Validation First:** You can run `python3 scripts/run_actor.py --dry-run` locally to inspect the validated Actor endpoint and JSON payload without spending credits or transmitting credentials.
- **No Hardcoded Credentials:** Supply Apify access solely via the `APIFY_TOKEN` environment variable at runtime; never write tokens or WordPress Application Passwords into committed files.
- **Transparent Outbound Calls:** `scripts/run_actor.py` sends HTTP requests strictly to `https://api.apify.com/v2/` (plus documented official public `.gov.br` endpoints only when explicitly invoked with `--demo` for Brazilian open-data skills).
- **Factual Integrity:** Never fabricate numbers, candidate tallies, financial ratios, or sanction hits if an upstream response returns an empty array.
