---
name: yt-search-console
description: Reads Google Search Console data for a YouTube channel (or a site that embeds videos) to show how the videos do in Google Search, which searches find them, and which videos get seen but not clicked. Use when someone shares a Search Console export for their YouTube channel, or asks how their videos perform on Google rather than inside YouTube.
---

# yt-search-console

YouTube Studio shows what happens on YouTube. Google Search Console shows how a channel's videos appear in Google Search: impressions, clicks, click-through rate, position and the searches behind them. The two together tell you whether a video is discoverable outside YouTube.

## Getting the data

- If the channel is added as a property in Search Console, open it, go to Performance, set the date range and click Export (CSV or zip).
- If the channel isn't there, the creator's website property still shows Video results for pages that embed their videos: Performance, then Search appearance, then Videos.
- Export the Queries and Pages tables. A zip with both is ideal.

## Steps

1. Run the summary script:

```bash
python scripts/gsc_summary.py export.zip
```

It reads Queries.csv and Pages.csv (or a single CSV), and writes `gsc-summary.md` with totals, top queries and videos, and two lists: high impressions with a low click-through rate, and searches where the video sits on page two (positions 8 to 20).

2. Write the report:
   - **Headline:** clicks, impressions, click-through rate and average position for the period.
   - **Searches that find you:** group the top queries by topic. Note any you didn't expect.
   - **Seen but not clicked:** for each video in that list, check its title and thumbnail against the searches (`yt-package`).
   - **Close to page one:** searches at positions 8 to 20. A clearer title, description and chapters (`yt-seo`, `yt-chapters`) may move them up.
   - **Next video ideas:** searches with impressions but no matching video.
3. If YouTube Studio data is available too (`yt-studio-export`), compare: a video strong on Google but weak on YouTube, or the other way round, needs different fixes.

## Rules

Search Console rounds and filters some data, so totals across tables won't always match. Report the numbers as given, with the date range, and don't invent search volumes.
