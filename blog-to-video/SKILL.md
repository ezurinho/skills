---
name: blog-to-video
description: Turns a blog post or article into a YouTube video plan and script that sounds spoken, not read, with visuals marked and the post's sources kept. Use when someone wants to turn a blog post, article, newsletter or guide into a YouTube video or Short.
---

# blog-to-video

A good post doesn't read well aloud. This skill keeps the substance and rewrites it for watching.

## Inputs

The post (link or text) and the creator's `voice.md` if it exists. Ask whether they want a long video, a Short, or both.

## Steps

1. **Find the one idea.** Write the video's promise in one sentence. If the post covers several ideas, suggest which become separate videos or Shorts.
2. **Keep what only the creator has:** their data, tests, screenshots, opinions and stories. These lead the video. General background gets shortened or cut.
3. **Plan the visuals.** For each section, note what's on screen: `[SHOW: the creator's screen]`, `[SHOW: chart from the post]`, `[TEXT: key number]`, or the creator to camera.
4. **Write the script** using `yt-script`'s structure and hook scoring, in spoken language: shorter sentences, no "as mentioned above", numbers said the way people say them.
5. **Keep sources.** Every fact from the post that came from a source stays attributed in the script ("according to Google's help pages...") and goes in the description with the link.
6. **Link both ways.** Plan a line in the video pointing to the post for detail, and suggest embedding the video in the post.

## Output

The video promise, the script with visual notes, a suggested title and thumbnail (via `yt-package`), and a short list of Shorts the post could also become.
