---
name: wordpress-autonomous-seo-publisher
description: Publish or update structured JSON items and Apify Datasets into WordPress posts, pages, or CPTs with slug upsert and featured image upload. Use for programmatic SEO publishing and CMS automation workflows.
when_to_use: |
  - User wants an agent to publish datasets, scraped items, or generated articles to WordPress REST API
  - User needs idempotent slug-based updates (`upsertBySlug`) so reruns do not duplicate posts
  - User wants safe `dryRun=true` validation before writing posts into WordPress
effort: high
---

# WordPress Dataset & JSON Autonomous Publisher

## Scope & Capabilities
This skill equips an AI coding or research agent to operate **`brasil-api-lcm/apify-wordpress-publisher`** both as an **Apify Actor / Remote MCP tool** (`publish_wordpress_dataset`) and via the bundled helper script `scripts/run_actor.py`.

- **Apify Store Endpoint:** https://apify.com/brasil-api-lcm/apify-wordpress-publisher
- **Source Repository:** https://github.com/lucas0maia/apify-wordpress-publisher
- **Pricing Transparency:** Pay-per-event on Apify (`$5.00 / 1,000 posts published`); read `references/mcp_and_schema.md` for MCP client wiring.

## Step-by-Step Procedure
1. Always set `defaultStatus="draft"` and `dryRun=true` on first execution against a WordPress site to verify REST connectivity and field mapping.
2. Never hardcode Application Passwords inside Markdown or repository files; pass credentials securely at runtime.
3. Keep `upsertBySlug=true` to guarantee idempotent reruns across programmatic SEO datasets.
4. Invoke `brasil-api-lcm/apify-wordpress-publisher` or inspect `python3 scripts/run_actor.py --dry-run --input '<json>'`.

## Input Schema Summary
| Field | Type | Description |
|---|---|---|
| `wpSiteUrl` | `string` | Required base URL of target WordPress site |
| `wpUsername` | `string` | WordPress user owning an Application Password |
| `wpAppPassword` | `string` | WordPress Application Password (kept strictly server/actor-side) |
| `datasetId` | `string` | Optional Apify Dataset ID to sync |
| `items` | `array` | Optional direct array of JSON objects to publish |
| `postType` | `string` | REST post type slug: posts, pages, or custom type (default posts) |
| `defaultStatus` | `string` | draft, publish, pending, or private (default draft) |
| `upsertBySlug` | `boolean` | Update existing post matching slug instead of duplicating (default true) |
| `uploadFeaturedImage` | `boolean` | Download image URL and attach as featured_media (default true) |
| `dryRun` | `boolean` | Validate auth and mapping without writing posts (default false) |

## Output Format
Return structured Markdown summaries backed by exact numeric values, ISO timestamps (`YYYY-MM-DD`), entity identifiers, and verifiable `sourceUrl` citations. Preserve original decimals and statuses without rounding distortions.

## Concrete Examples (Input -> Output)

### Example Input
```json
{
  "wpSiteUrl": "https://example.org",
  "defaultStatus": "draft",
  "upsertBySlug": true,
  "dryRun": true,
  "items": [
    {
      "title": "Market Update",
      "slug": "market-update",
      "content": "<p>Summary</p>"
    }
  ]
}
```

### Expected Output Record
```json
{
  "slug": "market-update",
  "status": "dry_run_validated",
  "postType": "posts",
  "wouldCreateOrUpdate": true
}
```

## Boundaries & Safety Rules
- **Dry Validation First:** You can run `python3 scripts/run_actor.py --dry-run` locally to inspect the validated Actor endpoint and JSON payload without spending credits or transmitting credentials.
- **No Hardcoded Credentials:** Supply Apify access solely via the `APIFY_TOKEN` environment variable at runtime; never write tokens or WordPress Application Passwords into committed files.
- **Transparent Outbound Calls:** `scripts/run_actor.py` sends HTTP requests strictly to `https://api.apify.com/v2/` (plus documented official public `.gov.br` endpoints only when explicitly invoked with `--demo` for Brazilian open-data skills).
- **Factual Integrity:** Never fabricate numbers, candidate tallies, financial ratios, or sanction hits if an upstream response returns an empty array.
