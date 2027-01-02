---
name: apify-tripadvisor-hotel-reviews
description: Build a fresh hotel reviews dataset from Tripadvisor with the Apify Tripadvisor API Actor (johnvc/tripadvisor-api). Chain search to reviews and get sentiment-ready rows per hotel with the full review text, title, rating, reviewDate, tripDate, tripType (business, couples, family, solo), language, helpful votes and authorName. Feed guest feedback analysis, competitor benchmarking, review monitoring on a schedule, or an LLM sentiment pipeline that needs current hotel reviews instead of a stale dump. Use when the user wants hotel reviews data, guest review analysis, a hotel reviews dataset or export, or review monitoring for a set of properties. Pay per review, MCP-ready for Claude and other AI agents.
author: John Cole
author_url: https://github.com/johnisanerd
license: MIT
metadata:
  version: "1.0"
---

# Hotel Reviews Dataset Builder for Sentiment and Guest Insight

A current hotel reviews dataset for any market, built in two calls per hotel and ready for sentiment analysis, benchmarking, or scheduled monitoring.

## When to use this skill

- The user wants "hotel reviews" for one property or a competitive set as data, not screenshots.
- They are doing guest sentiment analysis and need full review text with dates and trip context.
- They want to benchmark a hotel against neighbors on rating trend and complaint themes.
- They want a weekly or monthly review pull for the same properties on a schedule.

Not for: hotel prices (Google Hotels, see `references/actor-index.md`), restaurant-first markets (the same Actor covers them, but the workflow below is tuned for hotels), or generic Tripadvisor extraction (use the companion apify-tripadvisor-scraper skill).

## What you get

Review rows are the product; search rows are the lookup step. Sentiment-relevant fields per review:

- `snippet` holds the full review text; `title` is the reviewer's headline
- `rating` (1 to 5), `reviewDate`, `tripDate`, `tripType` (business, couples, family, friends, solo)
- `language` for routing to the right sentiment model, `votes` for weighting by helpfulness
- `authorName`, `authorUsername`, `authorContributions` for reviewer credibility signals
- `placeId` ties every review back to the hotel it belongs to

## Prerequisites

- Apify account (sign up at https://apify.com?fpr=9n7kx3&fp_sid=skillrepo).
- Authentication via `apify login`, or an `APIFY_TOKEN` environment variable (Apify Console, Settings, Integrations).

## The Actor

- Store page: https://apify.com/johnvc/tripadvisor-api?fpr=9n7kx3&fp_sid=skillrepo
- Actor ID: `johnvc/tripadvisor-api`
- Pricing: pay per event; see the cost section below and `references/gotchas.md` for live-price commands.

## Run it with the Apify CLI

Find the hotels to track (20 places, UK domain):

```bash
apify actors call "johnvc/tripadvisor-api" -i '{"search_mode":"search","query":"hotels in edinburgh","max_results":20,"tripadvisor_domain":"www.tripadvisor.co.uk"}' \
  --json \
  --user-agent apify-awesome-skills/apify-tripadvisor-hotel-reviews \
  2>/dev/null
```

Pull 100 reviews for one hotel:

```bash
apify actors call "johnvc/tripadvisor-api" -i '{"search_mode":"reviews","place_id":"188151","max_results":100}' \
  --json \
  --user-agent apify-awesome-skills/apify-tripadvisor-hotel-reviews \
  2>/dev/null
```

Confirm live pricing and the input schema before a large batch:

```bash
apify actors info "johnvc/tripadvisor-api" --json \
  --user-agent apify-awesome-skills/apify-tripadvisor-hotel-reviews \
  2>/dev/null
```

Every call carries the three flags this repo expects: `--json`, `--user-agent apify-awesome-skills/apify-tripadvisor-hotel-reviews`, and `2>/dev/null`.

## Run it from Claude or another AI agent (MCP)

The Actor is MCP-ready. Add the hosted server URL:

`https://mcp.apify.com/?tools=actors,docs,johnvc/tripadvisor-api`

Then ask, for example: "Pull the 50 latest Tripadvisor reviews for placeId 188151 and summarize the top three complaint themes with example quotes." MCP setup docs: https://docs.apify.com/platform/integrations/mcp

## Workflow

1. Resolve each hotel to a `placeId` once via search mode; cache the ids, they are stable.
2. Pull reviews per hotel with `search_mode` `reviews` and a `max_results` that matches your window.
3. Store `reviewId` and dedupe on it across scheduled runs; new rows are new reviews.
4. Split by `language` before sentiment scoring; group by `tripType` to separate business from leisure complaints.
5. Trend `rating` by `reviewDate` month over month per hotel to catch inflections early.

## Inputs

- `search_mode` (enum `search`, `reviews`, required, default `search`)
- `query` (string): what to search for, for example "hotels in paris"
- `place_id` (string): Tripadvisor location id, required for `reviews` mode; search rows return it as `placeId`
- `place_types` (array): optional place-type filter for search, for example hotels or restaurants
- `max_results` (integer, default 100): the cost driver
- `tripadvisor_domain` (enum of 10 regional domains, default `www.tripadvisor.com`): switches the regional site, for example `www.tripadvisor.co.uk` or `www.tripadvisor.de`

## Cost

Billing is pay per event, plus a negligible platform fee per dataset row. Prices below are the BRONZE tier at the time of writing; confirm live prices with the info command above.

- Reviews: about $0.0015 per review. A 100-review pull per hotel is about $0.15.
- A 10-hotel weekly monitor at 50 reviews each is about $0.75 per week.
- The one-time search lookup is about $0.0005 per place row.

Suggested confirmation thresholds: warn the user over about $5; get explicit confirmation over about $20. Present cost as "around $X", never a guarantee.

## Honest limits

- Reviews arrive newest-first for monitoring, but there is no server-side date filter; window client-side on `reviewDate`.
- `tripDate` and `tripType` are reviewer-supplied and sometimes missing; do not drop rows over it.
- Language mix follows the regional domain and the property's guest base; expect multilingual rows for European hotels.

## Troubleshooting

- Reviews look stale: you cached a `placeId` from the wrong regional domain; resolve and pull on the same domain.
- Duplicate reviews across runs: dedupe on `reviewId`, not on text; edited reviews keep their id.
- One `errorMessage` row: upstream fetch failed cleanly; retry once, then check the `place_id`.

See `references/gotchas.md` for cost guardrails and error recovery, and `references/actor-index.md` for the Actor routing table.

## Related Actors

- Yelp Search API: https://apify.com/johnvc/yelp-search-api?fpr=9n7kx3&fp_sid=skillrepo
- OpenTable Reviews API: https://apify.com/johnvc/opentable-reviews-api?fpr=9n7kx3&fp_sid=skillrepo
- Google Hotels Search: https://apify.com/johnvc/google-hotels-search-scraper?fpr=9n7kx3&fp_sid=skillrepo
