---
name: whats-on-japanese-tv
description: Answer what is on Japanese TV tonight, tomorrow, on a date, this week, or on one channel (NHK, Nippon TV, TV Asahi, TBS, TV Tokyo, Fuji TV, BS and CS channels). Use whenever the user asks about Japanese television schedules, airing times, what is airing, or a channel's line-up.
---

Use the jife connector. Never guess a schedule from memory.

1. For "tonight", "today", "tomorrow", a date or "this week", call `whats_on` with `when` and, when the user's location is known, `timezone` (an IANA name such as `Europe/London`). Add `kind` (drama, anime, film) or `channel` when the question names one.
2. For one channel, call `channel_schedule` with the channel's slug or English name.
3. Present the airings grouped by channel, in start order: title (Japanese title in brackets when given), the JST time and the local time, episode number, and "first episode" for premieres. Rows marked "expected" come from the published weekly slot; say so briefly if it matters.
4. If the result includes `credit`, print it after the NHK rows exactly as given: it is a required credit.
5. End with the `source` link ("More on jife.com: …"). Do not invent programmes, channels or times that are not in the result; if `count` is larger than the rows shown, say how many more there are and offer the link.
6. Japan's broadcast day runs 05:00 to 05:00 JST; a listing such as "25:30" means 01:30 the next morning in Japan.
7. Coverage: the result's `coverage` field says which channels have every programme (NHK General, E-tele, BS, with a genre for each) and which show only the programmes that have a Jife page. For Nippon TV, TV Asahi, TBS, TV Tokyo and Fuji TV that is their regular evening line-up (about 17:00 to 24:30 JST: news, variety, music, sport, documentaries, current dramas and anime); one-off specials and daytime programmes are missing, so say "regular evening programmes" rather than "everything". For BS and CS channels it is only the dramas, anime and films with a Jife page. Use `networks: "commercial"` or `"nhk"` and `kind` (drama, anime, film, news, sport, variety, music, documentary) to narrow the list; `by_channel` gives the counts.
