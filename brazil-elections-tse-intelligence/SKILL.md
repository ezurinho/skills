---
name: brazil-elections-tse-intelligence
description: Extract official Brazilian election vote tallies, candidate coalitions, municipal codes, and geocoded polling stations from TSE open data. Use when analyzing Brazil 2018-2026 elections, polls, or electoral geography.
when_to_use: |
  - User asks for Brazilian Presidential, Governor, Senate, Congressional, or Municipal election results
  - User needs TSE municipality codes matched to 7-digit IBGE territory codes
  - User wants geocoded Brazilian polling stations (schools, addresses, section counts)
effort: medium
---

# Brazil Elections & Polling Intelligence (TSE)

## Scope & Capabilities
This skill equips an AI coding or research agent to operate **`brasil-api-lcm/apify-brazil-elections`** both as an **Apify Actor / Remote MCP tool** (`query_brazil_elections`) and via the bundled helper script `scripts/run_actor.py`.

- **Apify Store Endpoint:** https://apify.com/brasil-api-lcm/apify-brazil-elections
- **Source Repository:** https://github.com/lucas0maia/apify-brazil-elections
- **Pricing Transparency:** Pay-per-event on Apify (`$5.00 / 1,000 records`); read `references/mcp_and_schema.md` for MCP client wiring.

## Step-by-Step Procedure
1. Confirm the election cycle (`ele2026` or `ele2024`), geographic `scope` (`br` or UF), and `officeCode`.
2. If the user does not know `electionId`, run `mode="elections_catalog"` first to discover valid `cd_eleicao` IDs.
3. Call MCP tool `query_brazil_elections` via Apify MCP (`mcp.apify.com`), or run `python3 scripts/run_actor.py --input '<json>'`.
4. Validate `votePct` totals and always cite the official TSE CDN `sourceUrl` in journalistic or analytical reports.

## Input Schema Summary
| Field | Type | Description |
|---|---|---|
| `mode` | `string` | Required: results, elections_catalog, municipalities, or polling_stations |
| `cycle` | `string` | TSE cycle slug (e.g. ele2026, ele2024) |
| `electionId` | `integer` | Official TSE cd_eleicao (e.g. 6258 President 2nd round) |
| `scope` | `string` | 'br' for national total or 2-letter state UF (sp, rj, al, ba) |
| `officeCode` | `integer` | 1=Presidente, 3=Governador, 5=Senador, 6=Dep.Fed, 11=Prefeito |
| `municipalityCode` | `string` | Optional 5-digit TSE city code (e.g. 71072 for Sao Paulo) |
| `query` | `string` | Optional case-insensitive candidate, party, city, or school filter |
| `maxResults` | `integer` | Maximum rows to return (default 50) |

## Output Format
Return structured Markdown summaries backed by exact numeric values, ISO timestamps (`YYYY-MM-DD`), entity identifiers, and verifiable `sourceUrl` citations. Preserve original decimals and statuses without rounding distortions.

## Concrete Examples (Input -> Output)

### Example Input
```json
{
  "mode": "results",
  "cycle": "ele2026",
  "electionId": 6258,
  "scope": "br",
  "officeCode": 1,
  "maxResults": 10
}
```

### Expected Output Record
```json
{
  "recordType": "results",
  "cycle": "ele2026",
  "electionId": 6258,
  "scope": "br",
  "office": "Presidente",
  "candidateOrEntity": "CANDIDATO EXEMPLO",
  "partyOrCode": "PARTIDO (13)",
  "votesOrCount": 60345999,
  "votePct": 50.9,
  "status": "Eleito"
}
```

## Boundaries & Safety Rules
- **Dry Validation First:** You can run `python3 scripts/run_actor.py --dry-run` locally to inspect the validated Actor endpoint and JSON payload without spending credits or transmitting credentials.
- **No Hardcoded Credentials:** Supply Apify access solely via the `APIFY_TOKEN` environment variable at runtime; never write tokens or WordPress Application Passwords into committed files.
- **Transparent Outbound Calls:** `scripts/run_actor.py` sends HTTP requests strictly to `https://api.apify.com/v2/` (plus documented official public `.gov.br` endpoints only when explicitly invoked with `--demo` for Brazilian open-data skills).
- **Factual Integrity:** Never fabricate numbers, candidate tallies, financial ratios, or sanction hits if an upstream response returns an empty array.
