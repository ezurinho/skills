---
name: brazil-bcb-central-bank-macro
description: Fetch Banco Central do Brasil (BCB) Selic, CDI, IPCA, IGP-M time series, Focus Market Expectations, PTAX FX spreads, and bank lending rates. Use for Brazil macro analysis, FX treasury, or credit benchmarking.
when_to_use: |
  - User asks for Selic target, CDI, IPCA inflation, IGP-M, or BCB SGS macroeconomic series
  - User wants weekly Focus report consensus (median/mean forecasts) for Brazil macro indicators
  - User needs PTAX USD/EUR/GBP buy-sell FX spreads or interest rates ranked by Brazilian bank
effort: medium
---

# Brazil Central Bank (BCB) Macro, Focus & PTAX

## Scope & Capabilities
This skill equips an AI coding or research agent to operate **`brasil-api-lcm/apify-brazil-bcb-macro`** both as an **Apify Actor / Remote MCP tool** (`query_brazil_central_bank`) and via the bundled helper script `scripts/run_actor.py`.

- **Apify Store Endpoint:** https://apify.com/brasil-api-lcm/apify-brazil-bcb-macro
- **Source Repository:** https://github.com/lucas0maia/apify-brazil-bcb-macro
- **Pricing Transparency:** Pay-per-event on Apify (`$2.00 / 1,000 records`); read `references/mcp_and_schema.md` for MCP client wiring.

## Step-by-Step Procedure
1. Choose the matching BCB mode (`focus_expectations`, `sgs_series`, `bank_interest_rates`, or `ptax_fx`).
2. For SGS mode, pick standard BCB codes (`432` Selic, `12` CDI, `433` IPCA, `189` IGP-M).
3. Call MCP `query_brazil_central_bank` or run `python3 scripts/run_actor.py --input '<json>'`.
4. Report dates in ISO format (`YYYY-MM-DD`) alongside spread in basis points (`spreadBpsOrChange`) when comparing FX or bank rates.

## Input Schema Summary
| Field | Type | Description |
|---|---|---|
| `mode` | `string` | focus_expectations, sgs_series, bank_interest_rates, or ptax_fx |
| `sgsCode` | `integer` | 432=Selic, 12=CDI, 433=IPCA, 189=IGP-M, 24369=Unemployment, 21082=Delinquency |
| `lastN` | `integer` | Recent observations to fetch in sgs_series (default 20) |
| `indicator` | `string` | Focus indicator filter (IPCA, Selic, PIB Total, Câmbio, IGP-M) |
| `currency` | `string` | PTAX currency code (USD, EUR, GBP, JPY, CHF) |
| `startDate` | `string` | Optional start date (YYYY-MM-DD or MM-DD-YYYY) |
| `endDate` | `string` | Optional end date (YYYY-MM-DD or MM-DD-YYYY) |
| `query` | `string` | Bank institution or credit modality filter |
| `maxResults` | `integer` | Max normalized records (default 50) |

## Output Format
Return structured Markdown summaries backed by exact numeric values, ISO timestamps (`YYYY-MM-DD`), entity identifiers, and verifiable `sourceUrl` citations. Preserve original decimals and statuses without rounding distortions.

## Concrete Examples (Input -> Output)

### Example Input
```json
{
  "mode": "focus_expectations",
  "indicator": "IPCA",
  "maxResults": 5
}
```

### Expected Output Record
```json
{
  "recordType": "focus_expectations",
  "indicator": "IPCA",
  "reportDate": "2026-11-13",
  "targetYear": "2026",
  "valuePrimary": 5.1082,
  "valueSecondary": 5.1123,
  "respondents": 146
}
```

## Boundaries & Safety Rules
- **Dry Validation First:** You can run `python3 scripts/run_actor.py --dry-run` locally to inspect the validated Actor endpoint and JSON payload without spending credits or transmitting credentials.
- **No Hardcoded Credentials:** Supply Apify access solely via the `APIFY_TOKEN` environment variable at runtime; never write tokens or WordPress Application Passwords into committed files.
- **Transparent Outbound Calls:** `scripts/run_actor.py` sends HTTP requests strictly to `https://api.apify.com/v2/` (plus documented official public `.gov.br` endpoints only when explicitly invoked with `--demo` for Brazilian open-data skills).
- **Factual Integrity:** Never fabricate numbers, candidate tallies, financial ratios, or sanction hits if an upstream response returns an empty array.
