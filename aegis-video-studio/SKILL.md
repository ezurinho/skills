---
name: aegis-video-studio
description: "Use as the operator router for local-first long-form/YouTube video production: scaffold a job, transcribe, rough-cut silence/flubs, choose OpenMotion vs HyperFrames for motion graphics, add captions/audio, render preview/final, verify with ffprobe/frame checks and produce a thumbnail. Triggers: video pipeline, edit this video, cut the recording, make graphics, extract captions, render the final, video project, video studio, youtube video."
version: 1.0.0
author: aegis
triggers:
  - "video pipeline"
  - "edit this video"
  - "cut the recording"
  - "make graphics"
  - "extract captions"
  - "render the final"
  - "video project"
  - "video studio"
  - "youtube video"
---

# aegis-video-studio

The operator workflow for a **local-first, human-directed** video pipeline. The human is director/quality gate; the agent runs the tools.

**Read the machine's media contract first** (if present: `~/.agents/MEDIA-PRODUCTION.md`). It is the binding source for aspect ratios, durations, tool availability, OpenMotion/HyperFrames choice, TTS/transcription, loudness targets and the anti-slop quality gate. Do not invent tools or install browser binaries; browser rendering uses the system Google Chrome policy.

## Components

| Stage | Tool / skill |
|---|---|
| Job scaffold + validation | `scripts/job_init.py` (this skill) |
| Rough cut (silence + flubs) | `aegis-roughcut` (`plan` → director approves flubs → `cut`) |
| Motion graphics (HTML → video) | `hyperframes` + `hyperframes-registry` (system Chrome via `HYPERFRAMES_BROWSER_PATH`) |
| Template / narrative / reference-recreate video | OpenMotion skills in `MEDIA-PRODUCTION.md` (e.g. `openmotion-director`, `openmotion-template-to-video`, `openmotion-recreate`) — follow §2/§7 there |
| TTS / voiceover | existing media stack per `MEDIA-PRODUCTION.md` (e.g. `turkce-ses` / edge-tts / Piper) |
| Transcription / captions | local Whisper or existing media stack; never upload private audio without approval |
| Final encode / composite | `ffmpeg`/`ffprobe` |
| Thumbnail | `aegis-thumbnail` |

Do not mix OpenMotion and HyperFrames in the same video. If the request is ambiguous, recommend one and state why in one sentence.

## Operating principles

1. **Media discipline.** Heavy media live on local disk in `$STUDIO_JOBS/<job>/` or a user-chosen local folder — never in a cloud-synced directory (sync thrash/corruption). Notes/knowledge base hold only plans (`job.json`, `cut/plan.json`, scripts).
2. **Director loop.** Produce a **preview** (graphics stills + fast draft render) → get notes → only then final render. Never ship an unreviewed final.
3. **Brand is a hard constraint.** Read `brand.json` (tokens/rules) before making any graphic; use its tokens instead of ad-hoc colors. Default template is neutral editorial (warm paper/ink + one accent), replace with the project's real brand.
4. **Format from the brief, not habit.** Default 16:9 1920×1080@30 per the media contract; get aspect/fps/duration from the request or the source. Shorts/Reels use separate compositions (9:16 1080×1920), not crops.
5. **Finishing is hybrid.** Auto-generate drafts; keep the HyperFrames HTML/MLT timeline editable so the human can finish taste. Don't automate taste.
6. **Verify everything.** `ffprobe` duration/codec/resolution, grab and actually look at a frame, check loudness/captions/safe areas before claiming done. Clean temporary files.

## The 7 steps

1. **Scaffold**
   ```bash
   python "<skill-dir>/scripts/job_init.py" "$STUDIO_JOBS/<job>" --name "<job name>" --json
   ```
   Creates `raw/ transcript/ cut/ graphics/ audio/ outputs/ work/`, `brand.json`, `job.json`. Refuses to overwrite an existing job. Pass `--brand brand.json` to use real brand tokens. Validate anytime with `--check <job-dir>`.
2. **Ingest & transcript.** Put raw media in `raw/`. Produce a timed transcript locally (see `MEDIA-PRODUCTION.md` §5 / existing Whisper stack). Store under `transcript/`.
3. **Rough cut.** Use `aegis-roughcut`: detect silence (`plan`), review transcript for flubs, show the flub table to the director for approval, re-`plan --flubs`, render `cut/preview.mp4` with `--preview`. Update `job.json` pipeline statuses.
4. **Graphics.** Pick HyperFrames for code-driven/tracked cutaways, lower-thirds, data-viz, titles (load `hyperframes` + search `hyperframes-registry` first; obey render contract; run `check --json` before render; never install Chromium). Use OpenMotion when adapting templates/recreating a reference per `MEDIA-PRODUCTION.md`. One composition per beat, full-screen cutaway or transparent overlay; lock to brand tokens; render 60 fps or project fps; inspect stills.
5. **Audio & captions.** Voiceover/music per `MEDIA-PRODUCTION.md` §5 (dialogue ≈ −16 LUFS, music ducked under speech, peak ≤ −1 dBTP). Burn captions only if requested/brief requires (`ffmpeg` subtitles filter); two lines max, title-safe. Duck music under speech.
6. **Composite, preview, QC, final.** Composite cutaways/overlays with ffmpeg onto the cut; render draft; director sign-off; final H.264/AAC yuv420p `+faststart`. Run `ffprobe`, view a frame, check audio/captions/safe areas, clean temp files.
7. **Thumbnail & delivery.** Use `aegis-thumbnail` (2–3 concept directions, local 1280×720 composition, inspect at small size). Deliver output paths + verification summary; update `job.json` QC flags.

Detailed command recipes and job.json/brand.json schemas: `references/workflow.md`.

## Quality gate (from the media contract)

- Right aspect/duration/fps; `ffprobe` verified; frame inspected; audio levels ok; captions readable; safe areas respected (title-safe 80%, action-safe 90%, platform UI zones clear).
- No generic AI-slop look (no neon/gradient mesh/glassmorphism/3D gloss), no fake content, no duplicated hand-built component when an existing one/token exists, no dead temp assets.
- Paid generation (AI images/video/voice, HeyGen) only when the user asked/approved.

## Common mistakes

- Rendering a final before a preview review.
- Manually typing hex colors/spacing instead of `brand.json`/design tokens.
- Installing a headless Chromium for HyperFrames instead of using the system Chrome policy.
- Putting raw/intermediate media in a synced folder.
- Reporting "render done" without `ffprobe` + visual frame check.
- Mixing OpenMotion and HyperFrames in one video.

## Verification

```bash
python "<skill-dir>/scripts/job_init.py" "<tmp-job>" --json
python "<skill-dir>/scripts/job_init.py" "<tmp-job>" --check --json
```
