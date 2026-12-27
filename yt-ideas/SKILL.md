---
name: yt-ideas
description: Finds YouTube video ideas that can get views. It measures what people search for on YouTube, checks how well each search is already answered, and surfaces trending topics and questions nobody has answered well yet, then turns the best gaps into ready-to-make video ideas. Use when someone asks what video to make next, how to get more views, for trending topics or content gaps in their niche, or "what questions aren't answered yet".
---

# yt-ideas

Views come from making a video people already want, that isn't already done well. This skill measures both sides:
- **Demand:** what people type into YouTube search (autocomplete), and what they ask in comments.
- **Supply:** what YouTube already shows for each search, how many views those videos get, how old they are, and whether they answer the specific question.

The best ideas have proven demand and weak or missing direct answers.

## Inputs

- The creator's niche in two to five seed phrases ("claude video editing", "budget meal prep").
- Their channel, and what they can show that others can't: their own results, tools, location, experience. Ask if you don't know.
- Region and language for search (default UK, English).

## Step 1: demand from YouTube search

```bash
python scripts/ideas.py suggest "seed one" "seed two" --out ideas
```

It expands each seed with question words (how to, why, can, what, is, does, best) and common endings (for beginners, free, vs, on mobile, tutorial), collects YouTube's autocomplete for each, and ranks suggestions by how high and how often they appear. Higher in autocomplete usually means more searched, but it's a ranking, not a search volume. If the creator has a keyword tool (Semrush, Ahrefs, vidIQ), add real volumes for the top ideas.

If the creator has YouTube Studio, also ask them to open its Research tab (where available). It shows what their viewers and YouTube users search for, and can flag searches where viewers aren't finding what they want. Add those searches to the list.

If this environment can't reach YouTube, the script prints the URLs. Open them in a browser (Claude in Chrome can), save each result as a `.txt` file in a folder, and run `suggest --from-dir folder`.

## Step 2: supply from YouTube results

```bash
python scripts/ideas.py supply --out ideas --top 25
```

It searches YouTube for each of the top ideas and records every result's title, views and age. Offline: save each results page's text as `<search with underscores>.txt` and run `supply --from-dir folder`. Read at least 10 results per search, or the score won't run.

## Step 3: score

```bash
python scripts/ideas.py score --out ideas
```

For each search it finds the **specific words** (the words most results leave out, such as "mobile" or "davinci"), counts **direct answers** (results that contain those words), and compares the best direct answer with the top result overall:

| Verdict | Meaning | What to do |
|---|---|---|
| Proven demand, weak direct answers | The topic gets big views, but the best video aimed at this exact search gets under 10% of that | Make it. This is the strongest opportunity |
| Proven demand, few direct answers | Big views, only one or two videos target it | Make it, and make it clearly better |
| Open question | Little made for it | Check demand is real (keyword tool, comments) before committing |
| Proven, crowded | Many strong videos already | Only with a different angle: the creator's own test, a format no one used, a sharper audience |
| Covered, low views | Plenty of videos, few views | Skip, unless the creator's audience asks for it |

## Step 4: unanswered questions in comments

Comments on the top videos show what viewers still don't understand. For the top 3 to 5 videos on each promising search:

```bash
yt-dlp --skip-download --write-info-json --write-comments --extractor-args "youtube:max_comments=300" -o "c/%(id)s" "<video link>"
python scripts/ideas.py questions c/<id>.info.json --out ideas
```

The script pulls out questions and requests ("how do I...", "can you make...", "does this work on...") and the words that repeat across them. A question asked many times under a popular video, and not answered in it, is a video idea. Offline: paste comments into a text file, one per line.

## Step 5: what's rising

Use the age of results to spot trends:
- Several direct answers under 30 days old with high views: the topic is rising now. Move fast.
- Top videos all over a year old, and new ones getting views: demand is ongoing and the old answers may be out of date. An updated version can win.
- For news-driven niches, check Google Trends (trends.google.com, set to YouTube Search) for the last 90 days.

## Step 6: turn gaps into ideas

Pick 5 to 10 searches with the best verdicts. For each, write:
1. **The search and the evidence:** verdict, top views, best direct answer's views, age of results, repeated comment questions.
2. **The creator's angle:** what they can show that the existing videos don't (their own test, their results, their setup, their audience).
3. **Format:** Short, long video, or both. Shorts suit single tips and "can X do Y" answers. Long videos suit setups and tutorials.
4. **Working title and thumbnail idea:** run `yt-package` on it, with the search as the target keyword.
5. **The first 15 seconds:** what the hook proves (see `yt-script`).

Rank by: strength of the gap, fit with the creator's channel and proof, and effort.

If the creator has their own data, check it first: `yt-studio-export` shows which of their topics already work, and `yt-search-console` shows searches where they nearly rank. Ideas that build on what already works for them come first.

## Rules

- Never present autocomplete rank as a search volume, or views as a guarantee. Say what the evidence is.
- Read the top results' titles yourself. The script's matching is a first pass; a video can answer a question without the words in its title.
- Don't copy another creator's title, thumbnail or script. Find the gap, then make it the creator's own.
- Note the date the data was collected. Search and views change daily.
