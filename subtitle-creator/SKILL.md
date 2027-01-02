---
name: subtitle-creator
description: Create, translate, or refine natural SRT or WebVTT subtitles from video, audio, or existing subtitle tracks.
---

# Subtitle Creator

Use the requested language, defaulting to the user's language. Save a separate subtitle file at the requested destination. If no path is specified, choose a descriptive filename that includes the target language. Unless the user specifies a format, keep the input subtitle format or use SRT for media alone.

Keep working files in `.codex-skills/subtitle-creator/{run_id}/` at the project root unless the user chooses another location. Use a unique ID for each new run. When creating the default workspace in a Git project, ensure `/.codex-skills/` is ignored unless the user intends to version that data. Preserve observations, decisions, completed passages, and recovery data. Remove only disposable intermediates created by this run.

## Media Access

- Video Understanding (`video_view`) — inspect video and audio together or audio alone.
- `audio()` — listen to audio from local files.
- FFmpeg — extract, trim, split, or convert media as needed.

If a video exceeds the upload size limit, split it locally with FFmpeg into clips that fit the limit before uploading.
If the requested duration exceeds the viewing limit, inspect shorter intervals.

Preserve the original media timeline across clips and intervals.

## Prepare Source Material

Read [Work data and helper commands](references/work-data.md) before preparing or editing a run.

- **Existing work** — Resume in the original directory. Use the saved observations and decisions to continue unfinished ranges or passages.
- **Existing subtitles** — Import the track. If media is available, verify the edition and establish how the timelines correspond. Keep the subtitle timeline if the correspondence is unclear.
- **Media alone** — Listen across the requested range and record the dialogue and its timing on the original media timeline. Save progress by range. Report inaccessible intervals and keep them pending. If no relevant dialogue is found, confirm this against the media before accepting an empty track.

## Compose Subtitles

- Preserve meaning, intent, relationships, and tone in natural target-language speech. Track names, terminology, and forms of address in the working notes. Revisit earlier choices when later context changes their meaning.
- Use context to identify and remove descriptions of sounds, music, and actions. Preserve any dialogue sharing the cue and use speaker information as context. Follow the requested scope for spoken and sung content.
- Reconstruct sentences across source cues. Use neighboring dialogue to distinguish rolling-caption duplication from intentional repetition.
- Split or merge cues around meaning, speech rhythm, speaker changes, and reading time. Keep phrases together and meet the requested delivery specifications.
- Revisit unclear passages in the available media to check wording, speakers, and timing. With subtitles alone, use the source cue times. Keep later observations separate from the initial source and leave unresolved decisions pending.

## Review and Export

Review the full text for continuity, terminology, tone, and meaning across cue boundaries. Check timing against the available source and use reading speeds and overlaps to locate passages needing attention. Account for every source cue through a composed group or an explicit omission.

Resolve pending decisions and confirm coverage of the requested range. Export when the review is complete and `export_ready` is true. Verify that the saved text and times match the reviewed work. Repeat export and verification after any revision.

Report the subtitle and run paths, coverage, types of annotations removed, and passages checked against the media. State when synchronization is unverified. Keep remaining uncertainties and explanations out of the subtitle text and include them in the report.
