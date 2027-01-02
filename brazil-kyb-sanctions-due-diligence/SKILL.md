---
name: brazil-kyb-sanctions-due-diligence
description: Run automated Brazilian KYB and ESG due diligence on CNPJ or CPF entities across Receita QSA, CGU CEIS/CNEP/CEPIM, MTE Slave Labor, and IBAMA embargoes. Use for supplier onboarding, AML checks, or fraud screening.
when_to_use: |
  - User wants KYB/KYC risk screening for Brazilian suppliers, partners, or CNPJs/CPFs
  - User asks to check CGU CEIS, CNEP, CEPIM, Lista Suja do Trabalho Escravo, or IBAMA embargoes
  - User needs a 0-100 risk score and Receita Federal QSA corporate structure in JSON/CSV
effort: high
---

# Brazil KYB, Sanctions & ESG Supplier Screening

## Scope & Capabilities
This skill equips an AI coding or research agent to operate **`brasil-api-lcm/apify-brazil-kyb-compliance`** both as an **Apify Actor / Remote MCP tool** (`screen_brazil_kyb_compliance`) and via the bundled helper script `scripts/run_actor.py`.

- **Apify Store Endpoint:** https://apify.com/brasil-api-lcm/apify-brazil-kyb-compliance
- **Source Repository:** https://github.com/lucas0maia/apify-brazil-kyb-compliance
- **Pricing Transparency:** Pay-per-event on Apify (`$0.05 / entity screened ($50/1k)`); read `references/mcp_and_schema.md` for MCP client wiring.

## Step-by-Step Procedure
1. Strip punctuation from CNPJs/CPFs or pass clean digit arrays into `documents`.
2. Keep `includeIbama=false` for sub-3s supplier onboarding checks unless agribusiness/deforestation ESG check is needed.
3. Invoke MCP `screen_brazil_kyb_compliance` or execute `python3 scripts/run_actor.py --input '<json>'`.
4. Report `riskScore` (0-100), `riskLevel`, QSA partners, and exact registry hits without altering sanction dates.

## Input Schema Summary
| Field | Type | Description |
|---|---|---|
| `mode` | `string` | screen_entities, ceis_sanctions, cnep_punishments, cepim_impediments, slave_labor_registry, or ibama_embargoes |
| `documents` | `array` | List of 14-digit CNPJs or 11-digit CPFs for screen_entities |
| `query` | `string` | Optional company name, person, agency, or city filter |
| `uf` | `string` | Optional 2-letter Brazilian state code (SP, PA, MT, RJ) |
| `includeReceita` | `boolean` | Enrich CNPJs with Receita Federal registration & QSA partners (default true) |
| `includeIbama` | `boolean` | Include full ~47 MB IBAMA deforestation embargo cross-check (default false) |
| `maxResults` | `integer` | Max records in registry search modes (default 50) |

## Output Format
Return structured Markdown summaries backed by exact numeric values, ISO timestamps (`YYYY-MM-DD`), entity identifiers, and verifiable `sourceUrl` citations. Preserve original decimals and statuses without rounding distortions.

## Concrete Examples (Input -> Output)

### Example Input
```json
{
  "mode": "screen_entities",
  "documents": [
    "33000167000101",
    "11338577000124"
  ],
  "includeReceita": true,
  "includeIbama": false
}
```

### Expected Output Record
```json
{
  "document": "33000167000101",
  "legalName": "PETROLEO BRASILEIRO S A PETROBRAS",
  "registrationStatus": "ATIVA",
  "riskScore": 0,
  "riskLevel": "LOW",
  "sanctionsCount": 0,
  "slaveLaborHit": false
}
```

## Boundaries & Safety Rules
- **Dry Validation First:** You can run `python3 scripts/run_actor.py --dry-run` locally to inspect the validated Actor endpoint and JSON payload without spending credits or transmitting credentials.
- **No Hardcoded Credentials:** Supply Apify access solely via the `APIFY_TOKEN` environment variable at runtime; never write tokens or WordPress Application Passwords into committed files.
- **Transparent Outbound Calls:** `scripts/run_actor.py` sends HTTP requests strictly to `https://api.apify.com/v2/` (plus documented official public `.gov.br` endpoints only when explicitly invoked with `--demo` for Brazilian open-data skills).
- **Factual Integrity:** Never fabricate numbers, candidate tallies, financial ratios, or sanction hits if an upstream response returns an empty array.
