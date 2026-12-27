---
name: yt-outliers
description: Finds outlier videos in a niche: videos that beat their own channel's usual views by a wide margin, then works out what they share (topic, angle, title pattern, length) and turns that into video ideas. Use when someone asks what to make next, wants video ideas, wants to research a niche or competitors, or asks which videos are doing well in their space.
---

# yt-outliers

Raw views mislead: a big channel gets views on everything. An outlier is a video that did far better than its own channel normally does, which says the topic or packaging worked, not just the subscriber count.

## Inputs

- 5 to 20 channels in the niche (links or @handles). Ask the creator for competitors they watch. Add their own channel to compare.
- How many recent videos per channel to read (default 30).

## Step 1: collect

```bash
pip install yt-dlp --quiet
python scripts/outliers.py @channel1 @channel2 @channel3 --videos 30 --out outliers
```

It reads each channel's recent public uploads (no login, no API key), and for each video works out:
- **outlier score**: views divided by the channel's median views over the same videos
- days since upload and views per day, so a new video isn't unfairly compared with old ones

It writes `outliers/outliers.csv` (every video) and `outliers/report.md` (the top outliers).

If YouTube can't be reached from this environment, the script says so. The creator can then paste each channel's Videos page (title, views, age), or run it in Claude Code on their own computer. Save pasted rows as CSV with columns `channel,title,views,age` and run `--from-csv pasted.csv`.

## Step 2: read the outliers

For the top 10 to 20 (score 2 or more counts as an outlier, 5 or more is strong):
- Read titles, and for the top 5 the transcript (`yt-watch`), at least the first two minutes.
- Group them by what they share: topic, promise, format (tutorial, story, list, test, reaction), length, title pattern.
- Separate shorts-style spikes and news from repeatable formats.

## Step 3: turn it into ideas

For each pattern, write 2 or 3 video ideas the creator could make with their own experience. Each idea gets:
- the outlier it's based on (with score) and what made it work
- the creator's angle: what they know, have tested or can show that the original didn't
- a working title (check it with `yt-package`)

Rank ideas by fit with the creator's channel, not only by the outlier score.

## Rules

- A pattern from one video is a hunch. Look for the same thing in at least two channels.
- Don't copy titles, thumbnails or scripts. Learn the pattern and make it the creator's own.
- Public view counts are rounded and change daily. Note the date the data was collected.
