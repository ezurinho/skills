---
name: yt-studio-export
description: Reads a YouTube Studio Analytics export (the CSV files from Advanced mode) and turns it into a plain-English channel report, with no API key or login. Use when someone uploads a YouTube Studio export, a "Table data.csv", or asks how their videos are doing.
---

# yt-studio-export

## How to get the export

In YouTube Studio: Analytics, then Advanced mode (top right), pick the date range, then the download arrow and "Comma-separated values (.csv)". YouTube downloads a zip. Unzip it and upload "Table data.csv", or the whole zip.

## Steps

1. Run the summary script on the file:

```bash
python scripts/studio_summary.py "Table data.csv"
```

It finds the columns it knows (views, watch time, average view duration, impressions, click-through rate, subscribers, likes), works out each video's share of views and watch time, and writes `studio-summary.md` plus `studio-summary.csv`.

2. Read the summary and write the report:
   - **Headline:** total views, watch time and subscribers gained in the period.
   - **What's working:** the top videos by watch time, and what they share (topic, format, length, packaging).
   - **What's not:** videos with plenty of impressions but a low click-through rate (packaging problem, see `yt-package`), and videos people click but leave early (content problem, see `yt-retention`).
   - **One priority:** the single change most likely to help, with how to measure it next month.
3. If the export has a "Chart data.csv" too, use it for the trend over time.

## Rules

- Report only what's in the file. If a column is missing (exports differ by the columns chosen in Studio), say which question that leaves unanswered.
- Click-through rate and average view duration depend on traffic source and video length, so compare videos of a similar type.
- Judge Shorts and long videos separately. Most Shorts views come from the Shorts feed, where people swipe rather than click a thumbnail, so a Short's thumbnail click-through rate says little. Use the duration column (and "#shorts" in titles) to split them.
- For retention work, the export needs the "Average view duration" column. If it's missing, ask the creator to add it in Advanced mode before exporting, or use `yt-retention` with a screenshot.
- Don't compare the channel with outside "average CTR" figures. Compare it with itself.
