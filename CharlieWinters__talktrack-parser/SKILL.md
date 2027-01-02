---
name: CharlieWinters__talktrack-parser
description: "Use this skill whenever the user uploads a video file (.webm, .mp4, .mov) that is or appears to be a Miro Talktrack — a recording of someone narrating over a Miro board. Triggers include phrases like 'parse this talktrack', 'extract intent from this recording', 'here's the talktrack for my board', 'what does this video say I should do with this Miro board', or simply uploading a video alongside a Miro board URL. The skill uses ffmpeg to extract keyframes and audio from the recording, optionally pairs the result with the Miro board's structured content via the Miro MCP, and surfaces the user's intent. Do NOT use this skill if no video has been uploaded, or for general video processing unrelated to Miro / Talktrack."
---

This skill parses an uploaded Talktrack recording into something you can reason about: a small set of keyframes showing what was on screen, an extracted audio track for fallback transcription, and — when paired with a Miro board URL — the structured board data the recording was about. Your job is to turn the file plus any board URL plus any typed user message into a coherent answer about what the user wants done.

## Inputs

- An uploaded video file (typically `.webm`, Miro's Talktrack default; `.mp4` and `.mov` also work). Find it in your environment's uploads directory (referred to below as `<UPLOADS_DIR>`) — usually the most recent video file there.
- Optional: a Miro board URL the recording is about.
- Optional: a transcript the user pasted in chat (Miro generates these natively in the Talktrack panel — if the user has access to the board, the fastest path is to ask them to copy the transcript from Miro and paste it).

## Tools

- **`ffmpeg`** via the shell — for keyframe and audio extraction.
- **`ffprobe`** — to inspect the video before deciding on frame density.
- **`Read`** — to view extracted JPG frames as images (assumes your environment's Read tool handles images natively).
- **Miro MCP** — `context_explore`, `board_list_items`, etc. — when a board URL accompanies the recording.

## Workflow

### 1. Locate and inspect the video

```bash
# Find the most recent video upload (replace <UPLOADS_DIR> with your
# environment's actual uploads path):
ls -t <UPLOADS_DIR>/*.{webm,mp4,mov} 2>/dev/null | head -1

# Confirm format and get the duration in seconds:
ffprobe -v error -show_entries format=duration -of csv=p=0 /path/to/video
```

### 2. Choose a frame interval

Aim for **5–10 keyframes total** across the whole clip — enough to follow the narrator's navigation, not so many that the read step gets bloated. Rule of thumb: `interval_seconds ≈ duration_seconds / 8`. So:

| Duration | Interval | Frames |
|---|---|---|
| ~30s | `fps=1/4` | ~7 |
| ~60s | `fps=1/8` | ~7 |
| ~2min | `fps=1/15` | ~8 |
| ~5min | `fps=1/40` | ~7 |

If the narration is dense or uses heavy spatial reference ("this one here", "that sticky over there"), increase density — go to one frame every 3–5 seconds and accept more frames.

### 3. Extract frames and audio

```bash
# Replace <WORK_DIR> with a scratch/working directory in your environment.
mkdir -p <WORK_DIR>/frames
ffmpeg -y -i /path/to/video -vf "fps=1/8" \
  <WORK_DIR>/frames/frame_%02d.jpg

# Audio as mono 16kHz wav. Keep it around even though local STT isn't
# available — the user may want to send it elsewhere, and you can hand
# it back as a download link if useful:
ffmpeg -y -i /path/to/video -vn -ac 1 -ar 16000 \
  <WORK_DIR>/narration.wav
```

### 4. View the frames

Use the `Read` tool on each extracted frame. Frames are your primary intent source in this environment because local speech-to-text is not available (pypi is blocked, no whisper). Read them all, take notes on:

- What's on screen at each timestamp
- Where the user's mouse cursor or webcam circle is pointed
- Which board elements appear most often or are zoomed in on
- Any UI state (menus open, items selected) that hints at action

### 5. Handle the audio (no local STT)

Do not try to transcribe locally. Pip is blocked in the sandbox so whisper and similar can't be installed. Two paths:

- **Preferred**: If the recording is from a Miro Talktrack, ask the user to open the Talktrack in Miro and copy the transcript from the Transcript tab — Miro generates an accurate transcript automatically. Wait for them to paste it before continuing the synthesis step.
- **Fallback**: If no transcript is obtainable, rely on the frames plus the user's typed message. For canvas-recorded narration, the frames usually carry enough intent to make a reasonable first pass — but flag the missing transcript in your report.

### 6. Read the Miro board (if a URL was provided)

```
context_explore(miro_url=…)
board_list_items(miro_url=…, limit=200)
```

Group items by parent frame. Use the text widget inside each frame to identify it (not the frame's `title` metadata — they can mismatch).

### 7. Synthesize intent

Combine: typed user message + transcript (if any) + frame visuals + board structure (if any). Answer the same questions an orchestrator would:

- **Verb**: what does the user want done? (generate, summarize, extract, post, build, …)
- **Inputs**: which board elements matter? (often visible in the frames — narrator zooms in, hovers, etc.)
- **Output shape**: image, doc, deck, comments back on the board, …?
- **Unit of work**: whole board, one frame at a time, …?
- **Per-item instructions**: skip, redo, special handling?

When intent is ambiguous and you have no transcript, ask the user a focused question rather than guessing.

### 8. Report

Output:

- A short structural summary: "Recording was ~Ns long, narrator moved through frames showing X, Y, Z."
- Detected intent (verb + inputs + output shape + unit of work).
- Board data summary if a URL was provided.
- Any flagged ambiguities or missing signal (especially: "no transcript available, intent inferred from frames only").
- Suggested next step the user can confirm.

## Edge cases

- **No video found in uploads** — say so and stop. Don't try to invent input.
- **ffprobe can't read the file** — report the format and ask the user to re-upload as `.mp4` or `.webm`.
- **No audio track** — skip Step 3's audio extraction, continue with frames only.
- **Very long video (>10 min)** — use a sparse frame interval (`fps=1/60` or sparser), and surface the length to the user before going further. Ask whether they want the whole thing parsed or just a window.
- **Narration is purely spatial and frames are too sparse to resolve references** — re-run frame extraction at higher density (e.g. `fps=1/3`) and re-read before giving up.
- **No board URL and no clear intent from frames** — describe what's in the recording and ask the user what they want done with it.

## What this skill does NOT do

- Does not transcribe audio locally. Many sandboxed environments block pypi, so whisper and other STT tools cannot be installed there. Always rely on the user pasting the Miro transcript when available.
- Does not use Playwright. If Playwright MCP isn't available in your environment, treat browser automation as another skill's territory, not this one's.
- Does not execute the detected intent itself. This skill stops at "here's what the user wants, here's the data" — handoff to other skills, code, or follow-up messages happens after.
