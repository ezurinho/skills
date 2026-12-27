---
name: yt-ai-visibility
description: Checks whether a creator's YouTube videos show up and get cited in AI answers (Google AI Overviews and AI Mode, ChatGPT, Perplexity, Gemini, Copilot, Claude) for the questions their videos answer, and logs the results so they can be tracked over time. Use when someone asks whether AI tools recommend their videos, how to get videos cited by AI, or wants an AI visibility check for a channel.
---

# yt-ai-visibility

AI assistants increasingly answer questions by citing videos. This skill checks whether the creator's videos are among them, using real questions and a repeatable log. It doesn't guess and it doesn't promise results.

## Inputs

- The channel name and 3 to 10 videos to check (links, or titles with transcripts from `yt-watch`)
- Which AI tools the person can use. Some checks need them to run the question themselves and paste or screenshot the answer.

## Steps

1. **Write the questions.** For each video, 3 questions a real person would ask that the video answers. Mix short questions and longer, specific ones. Use the creator's Search Console queries if they have them (`yt-search-console`).
2. **Run them.** For each question and tool, record:
   - date and tool
   - did the answer cite or link a video? Whose?
   - did it cite this creator's video, channel or website?
   - which sources it cited instead
   If Claude can search the web in this session, run the checks it can and say which. For the rest, give the person the exact questions to paste, and read their screenshots.
3. **Log it** in `ai-visibility-log.csv` with the columns above, so the next check can be compared.
4. **Report:** how often the creator was cited, which videos and which tools, who was cited instead, and what those sources have in common.
5. **Suggest fixes** that are within the creator's control:
   - say the answer clearly in the first minute of the video, with the question's own words
   - creator-written captions, so names and terms are right
   - chapters named after the questions (`yt-chapters`)
   - a description that answers the question in its first lines (`yt-seo`)
   - a page on the creator's site that embeds the video with a written summary (`video-to-blog`)
   - the channel connected to the creator's other profiles and website

## Rules

AI answers change from run to run and person to person. Treat one check as a snapshot, repeat it monthly, and never present one result as a ranking. Don't advise hidden text, prompt-style instructions in descriptions or mass-produced videos aimed at AI tools. Platforms treat these as manipulation.
