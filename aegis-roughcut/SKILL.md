---
name: aegis-roughcut
description: "Use when rough-cutting a raw talking-head or screen recording: remove dead air/silence with ffmpeg silencedetect and remove flubs/retakes/restarts from transcript-reviewed ranges, producing an EDL JSON plan and a rendered preview/final video. Triggers: rough cut, cut silences, remove dead air, remove flubs, remove retakes, trim recording, kaba kesim, sessizlik kesme, ffmpeg roughcut."
version: 1.0.0
author: aegis
triggers:
  - "rough cut"
  - "roughcut"
  - "cut silences"
  - "remove dead air"
  - "remove flubs"
  - "remove retakes"
  - "trim recording"
  - "kaba kesim"
  - "sessizlik kesme"
---

# aegis-roughcut

Transcript-driven rough cut: **silence** (dead air, mechanical) + **flubs/retakes** (restarted sentences, self-corrections, semantic judgment). Local-first, cross-platform, ffmpeg/ffprobe only (Python 3.11+, stdlib).

Read the project's media rules (e.g. `~/.agents/MEDIA-PRODUCTION.md` if installed) before producing video. The human/director approves semantic flub cuts **before** cutting; never cut content the director has not seen.

## Pipeline

Use a local job directory (`$STUDIO_JOBS/<job>` or any local non-cloud-synced folder):
`raw/` source media, `transcript/` timed segments, `cut/` EDL + rendered cuts, `outputs/` final. Heavy media never in a cloud-synced folder.

### 1. Transcribe (local)

Use the machine's local transcription tooling (e.g. Whisper from the media stack) or any accurate transcript; do not upload private recordings to a cloud API by default. Produce timed segments (`start`, `end`, `text`) or just read the current local whisper transcript. Many LLM proxies have no speech endpoint; if remote is unavoidable, use an explicit speech API with user approval.

### 2. Detect silence + propose flub ranges

```bash
python "<skill-dir>/scripts/roughcut.py" plan "<raw/input.mp4>" \
  --noise-db -35 --min-silence 0.7 --margin 0.15 --out "<cut/plan.json>"
```

- `silencedetect` thresholds: `--noise-db` (default `-35`), `--min-silence` seconds (default `0.7`), `--margin` keep-padding around each cut (default `0.15`; protects clipped consonants).
- Review transcript for flubs: repeated sentence starts, cut-off restarts, self-corrections ("we need X" → "instead of X…"), hanging fillers before a gap. Present the flub list as a `mm:ss` + text table to the director for approval.
- Save approved flubs as JSON (source timeline seconds):
  `[{"start": 12.4, "end": 14.9, "reason": "retake"}, ...]` or `[[12.4, 14.9], ...]` (also accepts `{"cuts":[...]}`).
- Run `plan` again with `--flubs "<cut/flubs.json>"`. `plan` merges silence + flubs in **source coordinates**, so there is no timeline-shift bug. `--no-silence` makes a flub-only plan.

Outputs EDL JSON with `cut_ranges` (reason), `keep_ranges`, stats, settings; human summary on stdout when `--out` is given.

### 3. Preview render → director notes

```bash
python "<skill-dir>/scripts/roughcut.py" cut "<raw/input.mp4>" \
  --edl "<cut/plan.json>" --output "<cut/preview.mp4>" --preview
```

- `--preview`: veryfast/crf 28/aac 128k draft. Send for notes; adjust thresholds or flub ranges and re-plan.
- **Never ship a final without making a preview and getting sign-off.**
- Final render (after approval): drop `--preview` (medium/crf 20/aac 192k, H.264 + AAC, yuv420p, `+faststart`); override `--preset`, `--crf`, `--audio-bitrate` as needed.
- `cut` handles inputs with or without audio, uses `trim/atrim` + `concat` (frame-accurate), detects the ffmpeg filtergraph-file option for the installed build, and verifies output duration with `ffprobe` (warns on mismatch > max(0.75s, 3%)). `--json` prints `{output, expected_duration, actual_duration, bytes, audio, warnings}`.

### 4. Verify

- `ffprobe -v error -show_entries format=duration:stream=codec_name,width,height -of json "<output>"` — duration must match plan within tolerance.
- Grab at least one frame (`ffmpeg -ss <t> -i out.mp4 -frames:v 1 frame.png`) and look at it before calling the cut done.
- For final audio loudness/subtitles use the media pipeline tools (e.g. loudness normalization, SRT burn-in).

## EDL JSON (schema 1)

```json
{
  "schema_version": 1,
  "input": "C:/path/raw/input.mp4",
  "duration": 5.5,
  "settings": {"noise_db": -35, "min_silence": 0.7, "margin": 0.15, "min_keep": 0.05,
               "silence_enabled": true},
  "cut_ranges": [{"start": 1.6, "end": 3.9, "reason": "silence"}],
  "keep_ranges": [{"start": 0.0, "end": 1.6}, {"start": 3.9, "end": 5.5}],
  "stats": {"input_duration": 5.5, "output_duration": 3.2, "removed_duration": 2.3,
            "percent_removed": 41.8, "cut_count": 1, "keep_count": 2}
}
```

- `--min-keep` (default 0.05s) drops micro-fragments.
- Overlapping/adjacent cut ranges merge; reasons combine with `+`.
- `cut` rejects overlapping/unsorted keep ranges and empty plans.
- Flub JSON validation rejects non-numeric, reversed, or non-finite ranges.

## Common mistakes

- Cutting flubs on the already-silence-cut timeline: plan coordinates are always the **raw source**.
- Cutting too aggressively (margin 0, high noise threshold, tiny min-silence) clips speech edges and natural pauses; start with defaults and preview.
- Treating `--preview` output as final; always final-render after director approval.
- Leaving temporary filter scripts in the project: the tool cleans them up itself.
- Processing media in a cloud-synced folder (sync thrash/corruption). Use local disk.

## Verification

```bash
python "<skill-dir>/scripts/roughcut.py" --help
python "<skill-dir>/scripts/roughcut.py" plan "<input>" --no-silence --flubs flubs.json --out plan.json
python "<skill-dir>/scripts/roughcut.py" cut "<input>" --edl plan.json --output preview.mp4 --preview --json
```
