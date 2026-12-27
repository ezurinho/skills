---
name: yt-watch
description: Lets Claude "watch" a YouTube video by pulling its transcript, chapters and details, then summarising it, answering questions about it or extracting quotes with timestamps. Use when someone shares a YouTube link and asks what it says, wants a summary, notes, key points, quotes, or asks "can you watch this video".
---

# yt-watch

Claude can't see or hear a video file on YouTube. It can read what the video says. This skill gets the transcript and details, then works from those, and is clear about what it could and couldn't read.

## Step 1: get the video

Run the fetch script with the link:

```bash
pip install yt-dlp --quiet
python scripts/yt_fetch.py "<youtube link>" --out ./video
```

It writes:
- `video/meta.json`: title, channel, upload date, length, views, description, chapters, tags
- `video/transcript.txt`: one line per caption, `[mm:ss] text`, duplicates removed
- `video/source.txt`: whether the captions were written by the creator or generated automatically

If the script can't reach YouTube (some Claude environments block it) or the video has no captions, say so in one line and ask the person to paste the transcript. On YouTube: open the video, click "...more" under it, then "Show transcript", and copy it. Save what they paste to `pasted.txt` and run:

```bash
python scripts/yt_fetch.py --from-file pasted.txt --out ./video
```

## Step 2: do what was asked

Default, when the person only shares a link: a short brief.
1. One sentence on what the video is and who it's for.
2. The main points, 3 to 7, each with the timestamp where it starts.
3. Anything concrete: numbers, tools, steps, names, with timestamps.
4. One line on what's worth watching yourself, with the timestamp.

For questions, answer from the transcript and give the timestamp for every claim, so the person can check it.

For quotes, copy them exactly from the transcript with timestamps. Never tidy a quote into something the speaker didn't say.

## Rules

- Only state what the transcript or details support. If something isn't in them (what's on screen, tone, a chart), say the transcript doesn't cover it.
- Automatic captions mishear names and numbers. When a number or name matters, flag that it came from automatic captions.
- Long videos: work through the transcript in sections rather than skimming the start.
- Don't download the video file itself. The transcript and details are enough, and downloading may breach YouTube's terms.

## Handing on

The transcript in `video/transcript.txt` is the input for the other skills in this pack: `yt-chapters`, `yt-shorts`, `yt-seo` and `video-to-blog`. Mention that if it fits what the person is doing.
