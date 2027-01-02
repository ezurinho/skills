---
name: apify-google-lens-api
description: Run Google Lens style reverse image search from code with the Apify Google Lens API Actor (johnvc/google-lens-api). Send one image URL and get ranked matches as JSON. Three search types per lookup; visual_matches for similar images with title, source, url and thumbnail, products for shoppable matches with price, currency and stock, exact_matches for pages using the same image with the page url and date. Country and language biasing, optional text refinement, up to hundreds of rows per lookup with paging handled. Use when the user wants a google lens api, reverse image search api, search by image from code, visual product search, or image matches as JSON or CSV. Pay per result, MCP-ready for Claude and other AI agents.
author: John Cole
author_url: https://github.com/johnisanerd
license: MIT
metadata:
  version: "1.0"
---

# Google Lens API. Reverse Image Search as Structured JSON

A working reverse image search API. One image URL in, ranked visual, product, or exact matches out as JSON rows.

## When to use this skill

- The user wants a "google lens api" or "reverse image search api" they can call from code.
- They have an image URL and want to know what it shows, where it appears, or what it costs.
- They want visual product search: a product photo in, shoppable matches with prices out.
- They are building bulk reverse image lookups over a list of URLs.

Not for: image attribution and theft sweeps (use the companion apify-image-attribution-checker skill, tuned for exact_matches), keyword image search (Google Images API), or a second-index opinion (Yandex Reverse Image Search). See `references/actor-index.md`.

## What you get

One dataset row per match. `searchType` echoes the mode; fields fill by type:

- All rows: `position`, `title`, `source` (the site showing it), `url`, `thumbnail`, `queryImage` echo
- `visual_matches` rows add `image`, `imageWidth`, `imageHeight` for the matched image file
- `products` rows add `price`, `currency`, `inStock`, plus `rating` and `reviewCount` when shown
- `exact_matches` rows add `date` when the source page shows one

## Prerequisites

- Apify account (sign up at https://apify.com?fpr=9n7kx3&fp_sid=skillrepo).
- Authentication via `apify login`, or an `APIFY_TOKEN` environment variable (Apify Console, Settings, Integrations).

## The Actor

- Store page: https://apify.com/johnvc/google-lens-api?fpr=9n7kx3&fp_sid=skillrepo
- Actor ID: `johnvc/google-lens-api`
- Pricing: pay per event; see the cost section below and `references/gotchas.md` for live-price commands.

## Run it with the Apify CLI

Visual matches for an image (50 rows):

```bash
apify actors call "johnvc/google-lens-api" -i '{"image_url":"https://i.imgur.com/HBrB8p0.png","search_type":"visual_matches","max_results":50}' \
  --json \
  --user-agent apify-awesome-skills/apify-google-lens-api \
  2>/dev/null
```

Shoppable product matches with prices:

```bash
apify actors call "johnvc/google-lens-api" -i '{"image_url":"https://i.imgur.com/HBrB8p0.png","search_type":"products","max_results":25}' \
  --json \
  --user-agent apify-awesome-skills/apify-google-lens-api \
  2>/dev/null
```

Confirm live pricing and the input schema before a large batch:

```bash
apify actors info "johnvc/google-lens-api" --json \
  --user-agent apify-awesome-skills/apify-google-lens-api \
  2>/dev/null
```

Every call carries the three flags this repo expects: `--json`, `--user-agent apify-awesome-skills/apify-google-lens-api`, and `2>/dev/null`.

## Run it from Claude or another AI agent (MCP)

The Actor is MCP-ready. Add the hosted server URL:

`https://mcp.apify.com/?tools=actors,docs,johnvc/google-lens-api`

Then ask, for example: "Reverse search this image URL and list the top 10 visual matches with their source sites." MCP setup docs: https://docs.apify.com/platform/integrations/mcp

## Workflow

1. Host the image at a direct, publicly reachable URL; signed or login-gated links return nothing.
2. Pick `search_type` by the question: what does it look like (visual_matches), what does it cost (products), who is using it (exact_matches).
3. Add `query` text only to disambiguate ("red variant"); leave it empty for a pure image lookup.
4. Set `country` and `language` when the user cares about a market; prices and sources shift with them.
5. Bound with `max_results` (default 50), run, and read rows ordered by `position`.

## Inputs

- `image_url` (string, required): direct, publicly reachable image URL
- `search_type` (enum `visual_matches`, `products`, `exact_matches`, default `visual_matches`)
- `query` (string): optional text refinement, for example "red sneakers"
- `max_results` (integer, default 50): the cost driver
- `country` (string): two-letter region bias, for example `us` or `de`
- `language` (string): interface language, for example `en`

## Cost

Billing is pay per event, plus a negligible platform fee per dataset row. Prices below are the BRONZE tier at the time of writing; confirm live prices with the info command above.

- visual_matches: about $0.00025 per row. A default 50-row lookup is about $0.0125.
- products: about $0.0008 per row. exact_matches: about $0.0003 per row.
- A 100-image bulk sweep at 50 visual rows each is about $1.25.

Suggested confirmation thresholds: warn the user over about $5; get explicit confirmation over about $20. Present cost as "around $X", never a guarantee.

## Honest limits

- Match volume depends on the image. Distinctive product shots fill the cap; generic textures may return a handful of rows.
- `products` prices come from the listing pages the engine indexed and can lag the live store price.
- There is no similarity score field; `position` order is the only ranking signal.

## Troubleshooting

- Zero rows: the image URL is not directly fetchable (login, signature, expired link). Rehost and retry.
- Rows look off-topic: crop the image to the subject or add a short `query` hint.
- One `errorMessage` row: the lookup failed cleanly; the message says whether it was the image fetch or the search.

See `references/gotchas.md` for cost guardrails and error recovery, and `references/actor-index.md` for the Actor routing table.

## Related Actors

- Yandex Reverse Image Search: https://apify.com/johnvc/yandex-reverse-image-search?fpr=9n7kx3&fp_sid=skillrepo
- Google Images API: https://apify.com/johnvc/google-images-api?fpr=9n7kx3&fp_sid=skillrepo
