---
name: green-screen-matte
description: Cut a person out of a video on a Mac with no real green screen. Writes a green-screen version and a black/white matte next to the input, keeps the audio, and runs on the Neural Engine at about 18 fps for 1080p using under 300 MB of RAM. Use when asked to remove or replace a video background, make a mask, matte, alpha or rotoscope of a person, key someone out, or add a green screen to footage. macOS on Apple Silicon only.
---

# Green Screen Matte

Two models run on every frame:

- Robust Video Matting (ResNet50, converted to CoreML) draws the soft edge and the hair.
- Apple Vision's subject mask fills what RVM drops, such as a phone held in front of the body or blown-out highlights.

A connected-component check on the CPU decides which of Vision's extra regions to keep. Without it, Vision's blunt edge pastes wall into the hair.

## Run

```bash
~/.agents/skills/green-screen-matte/scripts/green-screen.sh "/path/to/video.mp4"
```

The script writes these next to the input, with the source audio copied:

- `<name> - Green Screen.mp4`: H.264 40 Mbps, BT.709, green RGB 0,177,64 (#00B140).
- `<name> - Matte.mp4`: white is the person, black is the background. Use it as a luma matte in an editor.

It finishes by printing the frame counts of the source and both outputs. They must match. For a quick check before a long render, pass a frame limit: `green-screen.sh video.mp4 600`. With a limit, only the two outputs have to match.

The first run sets up `~/.cache/green-screen-matte` (about 570 MB: RVM source and weights, a Python venv with torch 2.5.1 and coremltools 9.0, the compiled Swift binary). Each new resolution needs a one-time model conversion that adds about 110 MB, takes about a minute and peaks around 1.8 GB of RAM. Later runs skip both steps.

Run it in the background for full videos and follow the progress lines (`300 frames, 18.1 fps, 244 MB`). A 3.5-minute 1080p60 clip takes 11 to 15 minutes, depending on what else the Mac is doing.

## Options

These go in environment variables:

| Variable | Default | Effect |
|---|---|---|
| `BG` | `0,177,64` | Background colour as `r,g,b` from 0 to 255. Use `0,71,187` for blue screen. |
| `MBPS` | `40` | Output bitrate in Mbps. |
| `START` | none | Start at this many seconds into the video. Use it for spot checks only; the audio is not trimmed to match. |
| `GUARD_MB` | `3072` | Kill the render if its memory goes past this. Conversion uses 6144. |
| `UNITS` | Neural Engine | `gpu` runs RVM on the GPU instead. It is slower, because Vision already uses the GPU. |
| `EVERY` | `300` | How often to log progress, in frames. |
| `DEBUG_HOLES` | off | `1` prints every region Vision and RVM disagree on, with its area, position, mean RVM alpha and the keep decision. |

## Memory

Every step runs through `scripts/guard.sh`, at `nice 10` with a footprint cap, so the user can keep working. Measured peaks:

- Render: 1080p about 270 MB, 720p about 165 MB.
- Model conversion: about 1.8 GB at 1080p.

Don't swap in the PyTorch version of RVM to go faster. It took 1.6 GB on its own, and the full Python pipeline took 3.4 GB at 11.5 fps.

## Inputs

- Any resolution works. The model is converted to the exact frame size, and the RVM downsample ratio is chosen from it: 0.25 for 1080p, 0.125 above 2560 px, 0.4 for 720p and below.
- Phone clips with a rotation tag are re-encoded upright first, so the models see a standing person.
- It finds one main subject. With several people, Vision may return them all, but RVM was trained on one person in front of the camera.

## Checking the result

Pull stills with the colour conversion spelled out, or the green will look wrong:

```bash
ffmpeg -ss 12 -i "<name> - Green Screen.mp4" -frames:v 1 -vf "scale=960:-2:in_color_matrix=bt709:in_range=tv,format=rgb24" check.png
```

Look at frames with hair against a bright background, hands or objects held away from the body, and fast head turns.

## Known limits and tuning

- Spiky backlit hair against a bright wall can show a small notch or a hard-edged tuft for a few frames. Retuning only swaps one for the other. The real fix is at the source: a darker background or more light on the front.
- The rules live in `classifyHoles()` in `scripts/matte.swift`. The values were tuned on 1080p and scale with the width:
  - `tinyMax 150` / `bigMin 2500`: enclosed regions below the first or above the second are filled. These are RVM dropouts and held objects. Regions in between are real gaps, such as the space between a headband and the head.
  - `heldMin 5000`: a region touching the background, at least this big and in the lower two thirds of the frame, is a hand or phone, so it is filled.
  - `partialPha 0.13`: a region touching the background where RVM's mean alpha is at least this high is a dropout inside bright hair, so it is filled. Wall blobs measured 0.05 to 0.10.
  - Use `DEBUG_HOLES=1` with `START` and a frame limit to see the numbers for a problem frame before changing anything.
- `setup.sh` rebuilds the binary automatically when `matte.swift` is newer than it.

## Files

- `scripts/green-screen.sh`: the one command. It handles setup, rotation, model conversion, the render, the audio mux and the frame check.
- `scripts/matte.swift`: the pipeline. AVAssetReader decodes, CoreML and Vision run in parallel, CoreImage composites at half resolution, AVAssetWriter encodes. Compositing for frame n overlaps the models working on frame n+1.
- `scripts/convert.py`: RVM ResNet50 to a CoreML fp16 package at a given size.
- `scripts/setup.sh`: one-time setup. `GSM_HOME` moves the cache.
- `scripts/guard.sh`: low priority plus a memory cap for any command.
