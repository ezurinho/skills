---
name: brazil-inmet-climate-risk-alerts
description: Monitor real-time active severe weather alerts in Brazil from INMET across hoje and futuro windows with IBGE cities and GeoJSON polygons. Use for agribusiness risk, parametric insurance, logistics, or Civil Defense alerts.
when_to_use: |
  - User needs live severe weather warnings in Brazil filtered by UF, municipality, or 7-digit IBGE code
  - User is building climate risk automation for agriculture, utilities, fleet routing, or parametric insurance
  - User wants GeoJSON alert polygons, severity levels, and Civil Defense instructions from INMET
effort: medium
---

# Brazil INMET Severe Weather & Agro Climate Alerts

## Scope & Capabilities
This skill equips an AI coding or research agent to operate **`brasil-api-lcm/apify-brazil-inmet-weather-alerts`** both as an **Apify Actor / Remote MCP tool** (`query_brazil_inmet_alerts`) and via the bundled helper script `scripts/run_actor.py`.

- **Apify Store Endpoint:** https://apify.com/brasil-api-lcm/apify-brazil-inmet-weather-alerts
- **Source Repository:** https://github.com/lucas0maia/apify-brazil-inmet-weather-alerts
- **Pricing Transparency:** Pay-per-event on Apify (`$5.00 / 1,000 alerts`); read `references/mcp_and_schema.md` for MCP client wiring.

## Step-by-Step Procedure
1. Pick `alerts_by_state` (with 2-letter `uf`) or `alerts_by_municipality` (with `ibgeCode` or city `query`) to minimize noise.
2. Filter `severityFilter="Perigo"` or `"Grande Perigo"` when triggering automated operational escalations.
3. Call MCP `query_brazil_inmet_alerts` or run `python3 scripts/run_actor.py --input '<json>'`.
4. Display exact `startsAt`/`endsAt` validity timestamps alongside Civil Defense `instructions`.

## Input Schema Summary
| Field | Type | Description |
|---|---|---|
| `mode` | `string` | active_alerts, alerts_by_state, or alerts_by_municipality |
| `uf` | `string` | Optional 2-letter Brazilian state code (e.g. SP, RS, AL, MT) |
| `query` | `string` | Optional city name or weather hazard keyword (e.g. Tempestade) |
| `ibgeCode` | `string` | Optional exact 7-digit IBGE city code |
| `severityFilter` | `string` | all, Perigo Potencial, Perigo, or Grande Perigo |
| `includePolygons` | `boolean` | Include parsed GeoJSON alert polygon (default true) |
| `maxResults` | `integer` | Maximum alerts returned (default 50) |

## Output Format
Return structured Markdown summaries backed by exact numeric values, ISO timestamps (`YYYY-MM-DD`), entity identifiers, and verifiable `sourceUrl` citations. Preserve original decimals and statuses without rounding distortions.

## Concrete Examples (Input -> Output)

### Example Input
```json
{
  "mode": "alerts_by_state",
  "uf": "SP",
  "severityFilter": "all",
  "includePolygons": true
}
```

### Expected Output Record
```json
{
  "recordType": "alerts_by_state",
  "horizon": "hoje",
  "description": "Tempestade",
  "severity": "Perigo Potencial",
  "affectedMunicipalitiesCount": 387
}
```

## Boundaries & Safety Rules
- **Dry Validation First:** You can run `python3 scripts/run_actor.py --dry-run` locally to inspect the validated Actor endpoint and JSON payload without spending credits or transmitting credentials.
- **No Hardcoded Credentials:** Supply Apify access solely via the `APIFY_TOKEN` environment variable at runtime; never write tokens or WordPress Application Passwords into committed files.
- **Transparent Outbound Calls:** `scripts/run_actor.py` sends HTTP requests strictly to `https://api.apify.com/v2/` (plus documented official public `.gov.br` endpoints only when explicitly invoked with `--demo` for Brazilian open-data skills).
- **Factual Integrity:** Never fabricate numbers, candidate tallies, financial ratios, or sanction hits if an upstream response returns an empty array.
