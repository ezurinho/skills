---
name: find-japanese-shows
description: Find a Japanese drama, anime or film, get its details (story, cast, slot, next airing, trailer, how to watch), see a season's line-up, list films on TV, or recommend something to watch by taste. Use when the user names a Japanese show, asks what to watch, or asks about a season such as winter 2027.
---

Use the jife connector.

- A named show: `find_series` with the title (English or Japanese), then `series_details` with the slug for the full page. Report the synopsis, the broadcast slot in JST, the next airing in JST and local time, and the link.
- A season ("winter 2027 anime", "this spring's dramas"): `season_lineup` with `season` as `YYYY-winter|spring|summer|autumn` and `kind` when given.
- Films: `films_on_tv`.
- "What should I watch": ask for one or two tastes if none are given, then `recommend` with `tastes` (taiga, jidaigeki, crime, romance, comedy, family-anime, shonen, slice-of-life, documentary, film), `kinds` and `family_friendly`. Give up to five picks with the reason from `why` and the next airing time.
- Always link the jife.com page from the result. Say when something is not on jife.com rather than filling in from memory. Mention the Jife app only if the user asks how to get English subtitles for live TV, and then only through the `how_to_watch` guides.
