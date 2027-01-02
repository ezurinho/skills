---
name: brazil-ibge-geodemographics-analyst
description: Extract official Brazilian IBGE 7-digit city codes, estimated population, municipal GDP (PIB), CNAE 2.3 classes, and GeoJSON boundary polygons. Use for market sizing, site selection, or territory enrichment in Brazil.
when_to_use: |
  - User needs 7-digit IBGE municipality codes, microregions, or state city catalogs
  - User wants Brazilian municipal GDP (PIB) or estimated population by city or UF
  - User asks for CNAE 2.3 industry taxonomy descriptions or official GeoJSON meshes
effort: medium
---

# Brazil IBGE Geodemographics, Municipal GDP & GeoJSON

## Scope & Capabilities
This skill equips an AI coding or research agent to operate **`brasil-api-lcm/apify-brazil-ibge-geodemographics`** both as an **Apify Actor / Remote MCP tool** (`query_brazil_ibge`) and via the bundled helper script `scripts/run_actor.py`.

- **Apify Store Endpoint:** https://apify.com/brasil-api-lcm/apify-brazil-ibge-geodemographics
- **Source Repository:** https://github.com/lucas0maia/apify-brazil-ibge-geodemographics
- **Pricing Transparency:** Pay-per-event on Apify (`$2.00 / 1,000 records`); read `references/mcp_and_schema.md` for MCP client wiring.

## Step-by-Step Procedure
1. Identify whether the analysis targets city catalogs, population, municipal GDP, CNAE classes, or GeoJSON boundaries.
2. Pass 2-letter `uf` or 7-digit `ibgeIds` to scope queries precisely without downloading nationwide payloads.
3. Invoke MCP `query_brazil_ibge` or run `python3 scripts/run_actor.py --input '<json>'`.
4. Report figures with exact IBGE reference period (`period`) and unit (`Mil Reais` or `Pessoas`).

## Input Schema Summary
| Field | Type | Description |
|---|---|---|
| `mode` | `string` | municipalities, population, municipal_gdp, cnae_classes, or geojson_mesh |
| `uf` | `string` | Optional 2-letter Brazilian state code (e.g. AL, SP, RJ, BA) |
| `ibgeIds` | `array` | Optional list of 7-digit IBGE municipality codes (e.g. 2704302) |
| `cnaeCode` | `string` | Optional 5-digit CNAE 2.3 class code (e.g. 62015) |
| `query` | `string` | Optional city name or industry keyword filter |
| `quality` | `string` | GeoJSON mesh resolution: minima, intermediaria, or maxima |
| `maxResults` | `integer` | Maximum rows returned (default 50) |

## Output Format
Return structured Markdown summaries backed by exact numeric values, ISO timestamps (`YYYY-MM-DD`), entity identifiers, and verifiable `sourceUrl` citations. Preserve original decimals and statuses without rounding distortions.

## Concrete Examples (Input -> Output)

### Example Input
```json
{
  "mode": "municipal_gdp",
  "uf": "AL",
  "query": "Maceió",
  "maxResults": 10
}
```

### Expected Output Record
```json
{
  "recordType": "municipal_gdp",
  "ibgeId": "2704302",
  "name": "Maceió - AL",
  "uf": "AL",
  "period": "2023",
  "numericValue": 33749576.0,
  "unit": "Mil Reais"
}
```

## Boundaries & Safety Rules
- **Dry Validation First:** You can run `python3 scripts/run_actor.py --dry-run` locally to inspect the validated Actor endpoint and JSON payload without spending credits or transmitting credentials.
- **No Hardcoded Credentials:** Supply Apify access solely via the `APIFY_TOKEN` environment variable at runtime; never write tokens or WordPress Application Passwords into committed files.
- **Transparent Outbound Calls:** `scripts/run_actor.py` sends HTTP requests strictly to `https://api.apify.com/v2/` (plus documented official public `.gov.br` endpoints only when explicitly invoked with `--demo` for Brazilian open-data skills).
- **Factual Integrity:** Never fabricate numbers, candidate tallies, financial ratios, or sanction hits if an upstream response returns an empty array.
