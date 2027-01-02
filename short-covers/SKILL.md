---
name: short-covers
description: Make 9:16 covers (thumbnails) for Francesco's YouTube Shorts and Instagram Reels in the AI Addict pixel style. Each cover has a flat colour background with pixel-art blocks, a big pixel title, a mono subtitle, the app icon, and Francesco from the chest up in an outfit and expression picked for the video. It runs GPT Image 2.5 on OpenRouter for about $0.07 per image. Use when asked for a cover, thumbnail or cover image for a short, reel or vertical video.
---

# Short covers

The look comes from the AI Addict covers of 2026-10-15 (`assets/style-ref.jpg`). The image model copies the style and layout from that reference, takes Francesco's face from a frame of the recording, and takes the icon from an app icon file. You give it the title, the subtitle, the background colour, and the outfit and expression.

Examples are in `/Volumes/T6-7/YouTube/videos/`. See `2026-10-15-ai-addict/covers/` (white tee, looking up at the title) and the four `2026-10-26-*/covers/` (a new outfit and expression on each one).

## 1. Gather the inputs

- **Title.** The app or the hook, in caps, one line, about 11 characters at most ("NO SHORTS", "CLAUDE CODE", "OPUS'S PLAN"). Longer titles get squeezed or misspelled.
- **Subtitle.** Under 30 characters, plain words ("Inbox zero for every chat"). Write it with the unslop skill.
- **Icon.** 1024 px App Store artwork. Most projects already have it in `public/images/`, and `videos/2026-10-15-ai-addict/public/images/` has many more.
- **Face.** One frame from the recording, cropped square around the head. Pick a frame with his mouth closed, facing the camera, and no earbud in his ear, because the model copies whatever is in it. To find one, pull a few crops, look at them, then export the one you want at full size:

```bash
for t in 2 15 28 41 54; do ffmpeg -v error -y -ss $t -i take.mp4 -frames:v 1 -vf "crop=720:720:600:0,scale=320:320" face-$t.jpg; done
ffmpeg -v error -y -ss 28 -i take.mp4 -frames:v 1 -vf "crop=1000:1000:460:0" -q:v 2 me.jpg
```

- **Background.** One colour per cover, and don't reuse a colour from the same batch. The AI Addict covers used lime, royal blue, off-white, red and teal; the 2026-10-26 batch used yellow #FFD23F, violet #7C5CFF, near-black #141414 and hot pink #FF5C93. Put a dark title on light colours and a white title on saturated or dark ones.
- **Look.** The outfit and expression, written to fit the video. Change both on every batch unless Francesco asks for the same look. Two sentences are enough, for example "He wears an olive green overshirt, open, over a plain black t-shirt. Expression: relaxed and relieved, a big easy smile, leaning back slightly with both hands behind his head, looking into the camera."

## 2. Generate

```bash
export OPENROUTER_API_KEY=$(doppler secrets get OPENROUTER_API_KEY -p <doppler-project> -c dev --plain)
S=~/.agents/skills/short-covers/scripts
python3 $S/cover.py make --title "BEEPER" --line "Inbox zero for every chat" \
  --bg "bright violet #7C5CFF" --title-color white \
  --look "He wears an olive green overshirt ... looking into the camera." \
  --face me.jpg --icon public/images/beeper.png --out /tmp/covers/beeper --name beeper
```

This writes 2 variants (`--variants`), the prompt it used, and a contact sheet (`beeper-sheet.jpg`). Run the covers of a batch in parallel; each call takes 1 to 3 minutes. These are cloud calls, so they don't need the heavy-job gate. Check the balance first if you're making many images:

```bash
curl -s https://openrouter.ai/api/v1/credits -H "Authorization: Bearer $OPENROUTER_API_KEY"
```

On yellow or white backgrounds, pass `--line-color "in near-black #141414, no glow"`. The default glowing cyan subtitle can't be read on yellow.

## 3. Pick and check

Open the sheet, then crop the face and hands at full size. Throw a variant away if it has:

- a misspelled title. One Beeper variant came out as "BRRPRR". Read every letter.
- an object copied from the face frame, such as an earbud
- a face that doesn't look like him: a slimmer jaw, different glasses or a retouched look
- a hand with the wrong number of fingers, or a prop that merges into the hand
- a subtitle that's hard to read on the background

If a variant is right apart from one detail, fix only that detail. An edit keeps everything else the same and costs about $0.04, less than a new variant:

```bash
python3 $S/cover.py edit --from /tmp/covers/noshorts/noshorts-b.png \
  --change 'the small monospaced line "Claude patched them out" becomes near-black #141414 with no glow, same font, size and position.' \
  --out /tmp/covers/noshorts/noshorts-fix.png
```

## 4. Export

```bash
python3 $S/cover.py final /tmp/covers/beeper/beeper-a.png --out videos/<project>/covers/<slug>-cover.jpg
```

The model returns 864x1536. `final` scales it to 1080x1920 with lanczos and saves a JPEG at q 2. Copy the chosen PNG, its prompt and `me.jpg` into `videos/<project>/covers/source/` so the cover can be redone later. Then build one sheet of the whole batch with `cover.py sheet`, look at it, and send the covers to Francesco on Telegram with the buddytg skill (`buddytg file send me <file>`).

## Known limits

- Instagram's profile grid shows the middle 3:4 of the cover, which cuts about 240 px off the top and bottom. The app icon sits in the top part and gets cut off there; the title and face stay in view. Tell Francesco if a cover's main point is in the icon.
- Real brands show up as real logos. A "red Pringles can" comes back with the full Pringles logo. Ask before using that on a cover he'll publish.
- The model only gets him right from a clear frame of his face. A blurry or side-on frame gives a lookalike.
- Every cover so far used `openai/gpt-image-2.5-sunburst` (`MODEL` in `cover.py`). If you switch models, compare the face and title spelling side by side first.
