---
name: idea-to-video
description: Turn a short idea, topic, or one-line prompt into a finished video. Use this skill whenever the user wants to make or fix a video — a Reel/Short/TikTok, promo, explainer, product demo, logo animation, kinetic typography, animated captions, or a faceless narrated video — even from one sentence like "make me a video about X". Also use it when the user asks "what's trending" ("đang có trend gì"), wants to find trending videos or viral video ideas, or mentions Remotion, motion graphics, b-roll, voice-over, text-to-speech, storyboard, video script, shot list, or why a generated video looks flat. The skill runs one short clarification round, researches trending and related videos across YouTube, TikTok, Reels with a parallel agent team, proposes 2–3 creative directions with a recommendation, then produces the video (or a storyboard package when nothing can render), all on a local review page. It needs no API keys of any kind.
compatibility: Works in any Claude surface and needs no API keys. Full rendering needs a terminal with Node.js 18+ and ffmpeg; narrated video also uses edge-tts from a local ./.venv created by scripts/setup_python_env.sh, which calls Microsoft's online voice service and so needs internet. Without a terminal the skill degrades gracefully to the storyboard track.
metadata:
  version: "2.3.0"
---

# Idea → Video

The user brings one sentence. This skill turns it into a video that a real editor would sign off on.

Most AI video output fails for one of two reasons: the agent guessed at intent instead of asking, or it shipped linear fades and called it motion design. This skill fixes both — a disciplined clarification round up front, then hard craft rules and a self-verification loop at the end.

## The loop

Run these six phases in order. Never skip 4, never merge 2 and 4 into one message. Phase 2 has one exception, the fast lane below; Phase 3 has one, Repair / upgrade skips it.

1. **Understand** — mine the user's sentence for what is already decided, then create the job folder.
2. **Clarify** — one consolidated question round, every question carrying a default, plus the `input/` path and the offer to supply anything else.
3. **Research** — a parallel team scans the platforms for trending and related videos; you merge what holds up into `research.md`.
4. **Propose** — read whatever they supplied and the research, then 2–3 named creative directions, each saying what it learned from, one explicitly recommended.
5. **Produce** — copywriter, pick the engine, build, render.
6. **Verify & deliver** — inspect actual frames, put the render past a tough viewer, fix, hand over the file plus upgrade suggestions.

**No topic yet?** When the user asks what's trending or wants viral video ideas, run the trend branch in `references/viral-research.md` first: a trend-scan job, 3–5 ideas on the review page, the user picks one. Then run this loop for that idea from Phase 2, reusing the scan. A trend request that names only a field ("what's trending in skincare?") is the same branch, scoped to that topic.

The user follows along on `review.html`, a local page in the job folder built from the job's `.md` files, and gives feedback in chat. Build it with `python3 scripts/build_review.py <job> --lang vi` for a Vietnamese chat, `--lang en` for any other. Every job's first build passes `--lang` before its first render, Repair included, because the language is remembered in `.review-lang` and `render.sh` rebuilds without it. If the job has no `.review-lang` (jobs from before 2.3), build with `--lang` before rendering. The first time, give the user the path it prints and on macOS `open` it once; after that, say it was updated. Rebuild after every write to the job's `.md` files. No terminal: no page; the `.md` files are the review, or the chat when there is no file system either.

## Non-negotiables

- **One clarification round, not an interrogation.** Ask at most 6 questions, in a single message, each with a stated default so the user can reply "use the defaults" and move on. A second round is allowed only if the answers opened a genuinely new fork.
- **Never ask what the idea already answers.** "15s vertical intro for a barbershop booking app" has already given you duration, aspect ratio, format and subject. Asking again reads as not listening.
- **Every unstated choice becomes a visible assumption.** When you decide something the user did not, say so in one line with the alternative you rejected. Silence about a choice is the failure mode this skill exists to prevent.
- **Propose before you produce, and keep proposing while you produce.** See "Proposal discipline" below.
- **Never silently ignore a supplied file.** Everything in the job's `input/` is either used or declined in writing, with a reason, in `brief.md`. A user who hands over a logo and never hears about it again learns not to bother.
- **Never ship an unverified render.** Extract frames, look at them, fix what is wrong, re-render. A render that completed is not a render that is good.
- **Never deliver a render the tough viewer has not judged.** Every numbered render goes to a tough viewer who sees only the frames and the words, before it reaches the user. You know what you meant; a stranger in the feed does not.
- **Never invent a link, number or comment.** Every link, engagement figure and quoted comment comes from a tool result in this session; a number no tool returned is written as unavailable. The user makes real decisions from them, and nobody can tell a fabricated metric from a real one.
- **The review page stays local and never drifts from its files.** `review.html` is generated from the job's `.md` files by `scripts/build_review.py`: change the files, then rebuild, never edit the page. Never publish it as an Artifact, upload it or host it — the user's research and drafts stay on their machine.
- **Never print API keys, tokens, or full config files** into the conversation, even when debugging.

## Phase 1 — Understand

Before asking anything, extract from the user's message: subject, audience, platform, duration, aspect ratio, language, tone, whether there is a script, whether there are brand assets, whether narration is wanted.

Then classify the request into one of five shapes, because the shape decides which questions matter:

| Shape | Looks like | What actually matters |
|---|---|---|
| **Brand / promo** | logo reveal, product launch, app intro | brand assets, exact copy, palette, CTA |
| **Explainer / educational** | "explain X in 60 seconds", tutorial | script accuracy, pacing, how much text on screen |
| **Faceless content** | storytelling, top-5, news recap, motivation | narration voice and script voice (the user picks both), b-roll source, subtitle style |
| **Repair / upgrade** | "my video looks flat", "add captions" | what exists now, what specifically feels wrong — no Research |
| **Trend scan** | "what's trending", "viral video ideas", no topic yet or only a field | nothing to ask yet — run the trend branch; the picked idea continues at Clarify |

Read `references/discovery.md` for the full question bank keyed to these shapes.

Then create the job folder — `scripts/new_project.sh <slug>` — before you ask anything. It exists this early for one reason: the clarification round in Phase 2 has to name a real `input/` path the user can drop files into, and a folder they would have to create themselves is a folder that stays empty. Only do this once Phase 1 has established the request really is a video job; do not leave dated folders behind for conversations that were only questions.

## Phase 2 — Clarify

**Fast lane.** If the idea already states duration and aspect ratio and the language is not in doubt, nothing left to ask would change what you build. Skip the question round: say in two lines what you understood and which defaults you are taking, give the `input/` path and the anything-else line, and go straight to Phase 3. "15s vertical intro for a barbershop booking app" qualifies; "make a video about our product" does not. Both lines still go out, because people forget they have a brand guide until they see the folder.

Otherwise, send one message. Structure it exactly like this — short preamble, then questions with defaults, then the escape hatch:

```
Before I start, a few things to lock down (reply "default" to any of them):

1. Duration & aspect — 30s vertical 9:16 for Reels? (default: 30s / 9:16)
2. Who is watching — ...? (default: ...)
3. ...

If you have a logo, product photos, a brand guide or a reference video, drop
them in video-projects/<job>/input/ — I'll read whatever is there.
(default: nothing — I'll propose a palette and build the visuals)

Anything else you want to give me — links you like, competitors, docs, who
it's for? If not, I'll research it.

If you'd rather I just decide everything, say "you pick" — I'll run the
defaults and explain each choice afterwards.
```

**Include the `input/` line and the anything-else line every time**, even when the idea mentions no assets — people forget they have a brand guide until they see the folder, and they know things no search finds, like the competitor they keep losing to. Neither line needs its own answer: someone with nothing to add should not have to say so, so silence on them means "nothing supplied, research it". On Repair, drop "If not, I'll research it", because there is no Research. The numbered questions are different: wait for that reply, or for "you pick", before Research, because the audience and brand answers go into the team's briefs. Only the fast lane, which asks no questions, goes straight to Research.

If an interactive option tool is available in the current surface, prefer it over prose bullets — tapping beats typing. Otherwise plain numbered questions are fine.

**Reply in whatever language the user is writing in**, regardless of the language of these files. If the video itself is in a different language from the conversation, confirm both explicitly — this catches the common local-language-conversation / English-video mismatch.

## Phase 3 — Research

Here you are the head of a viral marketing department: you brief a team of subagents, they search in parallel, and you edit what comes back. `references/viral-research.md` is the full procedure, and `references/team/` holds the briefs you pass on verbatim. In short:

- **Runs for every request except Repair / upgrade.** Fixing an existing video needs a diagnosis, not a market scan.
- **Say the market first.** One line stating the market and timezone you assumed from the chat language, then carry on without waiting.
- **Wave 1, in one message:** four trend scouts by platform group, audience insight when there is a topic, competitor when it promotes a brand. At most six.
- **Merge as the editor.** Drop duplicates and anything unverifiable, rank by engagement rather than views, call a video trending only when a source says so, and write `research.md`.
- **Degrade, never invent.** No subagents: play each role yourself, in turn. No web tools: say so and propose without research. No file system: put the content in the chat.

Then rebuild the page, as described under "The loop".

## Phase 4 — Propose

First read what they gave you. `scripts/scan_input.sh <job> --target <WxH>` inventories the job's `input/` in one table, then open the files that matter — the logo, the brand guide, a reference clip. Directions built on their real palette and their real pacing beat directions built on your taste. `references/input-analysis.md` covers what to extract from each kind of file and the rule that nothing goes unmentioned.

Never jump from answers straight to code. Present 2–3 directions that lead to genuinely different videos, not three tones of the same video. Each gets:

- **A name** the user can point at ("Minimal Blackboard", "High-Speed Neon", "Warm Documentary")
- **Angle** — the one idea it exploits, for which viewer
- **Hook** — the literal first 2 seconds
- **Visual language** — palette, typography, motion character
- **Pacing** — cuts per 10s, beat structure
- **Sound** — music character, whether there is narration
- **Cost** — render time from the yardstick in `creative-direction.md`, asset needs, what could go wrong
- **Learned from** (`Học từ:`) — the reference cards it borrows structure from, never their content
- **Main platform, post time, hashtags, caption** — only the main platform gets rendered; other aspect ratios are upgrades

Every point carries one sentence of *why and how*, so the user can judge the call instead of taking it on faith. Then recommend one in a single sentence with the reason tied to their goal, not to your taste. Write them to `proposals.md`, rebuild the page, and present them in chat. `references/creative-direction.md` has the template, hook formulas and beat structures by duration; `references/viral-research.md` has the `proposals.md` format.

Wait for the pick. If the user says "you choose", take your recommendation and state that you are doing so.

## Phase 5 — Produce

### Engine selection

| If the video needs… | Track | Reference |
|---|---|---|
| Exact text, brand colors, logos, UI mockups, data/counters, kinetic typography, anything re-renderable and pixel-controlled | **A — Remotion** | `references/track-remotion.md` |
| Narration carrying the meaning: faceless short-form, recaps, explainers, voice-over with burned captions | **B — Narrated** | `references/track-narrated.md` |
| No terminal available, or the user only wants the plan/script | **C — Storyboard package** | `references/track-storyboard.md` |
| A branded shell around real footage the user supplied | **A + B hybrid** — Remotion composition, narration timed as in Track B | both |

Default to Track A when the video is *about* a brand or an idea, and Track B when a voice carries it. Both render through Remotion; the difference is that Track B generates the narration first and derives every scene length from it. When genuinely torn, say so and let the user break the tie — that tie-break is itself a useful proposal.

**No track needs an API key.** The script is written in the conversation, the voice comes from a free `edge-tts` (installed in `./.venv`, but it calls Microsoft's online voice service, so narration needs internet and sends the script text out), footage comes from what the user supplies. If you ever find yourself about to ask for a credential, you have left the skill.

### Workspace

Every job gets its own dated folder under `video-projects/` in the user's working directory — brief, supplied references, script, source, assets, QA frames and versioned renders in one place, indexed in `video-projects/INDEX.md`. The folder was created back in Phase 1; read `references/project-structure.md` for the layout, naming and archiving rules.

Rescan `input/` before you build. Files arrive late — someone finds the logo after they have already answered your questions. If something new turned up after the direction was agreed, say what it changes and let the user decide, rather than quietly rebuilding or quietly ignoring it.

This is not bookkeeping for its own sake. It is what lets the user come back in a month, see which render shipped, and get a square variant without re-answering a single question.

Python tooling lives *beside* that workspace, not inside it. `scripts/setup_python_env.sh` creates `./.venv` in the working directory once, and every job reuses it — one visible, deletable directory instead of a venv per job or packages dumped into system Python. Call tools by path (`.venv/bin/edge-tts`); activation does not survive between shell calls.

If the user already has a folder convention, use theirs and say what you mapped where.

### While producing

Write the brief into the job folder first (from `assets/brief-template.md`), so the decisions survive context loss and the user can correct them in one place. Corrections go back into `brief.md`, not only into the code.

Then, before the words are final, dispatch the copywriter (Wave 2 in `references/viral-research.md`). Skip it on Repair unless the fix is the words themselves; with no research, pass `none — no research` for `{research_path}`. Take the strongest hook and script, splice them if that is better, and log the pick in `NOTES.md`. With narration the words go to `script.md`; without narration they go to `brief.md` §5 On-screen text.

`scaffold_remotion.sh` gives you `theme.ts` and a component library already in place — `src/components/README.md` maps "what this beat has to do" onto what to reach for. Build scenes by composing those, not by animating from scratch; that is what makes ten scenes look like one video. For narrated work, scaffold with `--narrated`, let the user pick the script voice and the reader — `scripts/narrate.sh --audition a,b,c` gives them samples to listen to — then finalise `script.md` and run `scripts/narrate.sh <job> --voice <name>` *before* building scenes, so scene lengths come from the audio rather than from a guess — and captions come from the TTS's own word timings via `WordCaptions`.

`references/remotion/INDEX.md` indexes the API reference. Load the one topic you need.

Give one short progress note per phase, not a running commentary. Do not stop to ask permission for things already agreed in the brief.

## Phase 6 — Verify & deliver

Rendering is not finishing. Run the loop in `references/qa-and-delivery.md`:

1. Render with `scripts/render.sh <job>` — it versions the file, normalises loudness, and extracts frames plus an automated `frames/qa.txt`. A numbered render is also snapshotted into `versions/<render>/` and the page rebuilt. While fixing, loop on `--no-grain` drafts (about a third faster, and kept off the page); deliver only a full render, and judge that one.
2. Answer every `WARN` in `qa.txt`, then look at the frames at the hook, each transition, and the final CTA.
3. Actually look at them. Check text safe-areas, contrast, cropped elements, empty frames, subtitle collisions.
4. Fix and re-render. Repeat until clean.
5. Put the numbered render past the tough viewer: a fresh subagent with only the five file paths from `versions/<render>/` (without narration, copy `brief.md` §5 alone into `onscreen.md` there first), never your reasoning. Save its verdict as `versions/<render>/critique.md` and rebuild the page. A swipe within the first 3 seconds means fix and re-render; after 2 fix rounds, deliver with its verdict stated plainly. The gate is in `references/viral-research.md`.
6. Update `INDEX.md`, append the version entry to the job's `NOTES.md`, and rebuild the page. Then deliver: absolute file path, duration, aspect ratio, one-line description of what it contains, and the review page path.

Close every delivery with 2–3 concrete upgrades, led by the tough viewer's fixes ("swap the hook for a direct question", "cut 1:1 from the same composition") — the user's next request is usually one of them.

**Feedback rounds.** The user reviews on the page and replies in chat. Each round runs in this order: update `brief.md` / `script.md` → numbered render → tough viewer → `NOTES.md` → rebuild the page.

## Proposal discipline

The user asked for a collaborator, not an order-taker. Concretely, at every phase:

- **When you choose,** name the choice and the alternative: "I went dark-background because white text holds up better on phones; a light version would suit the website better."
- **When you hit a constraint,** surface it before it becomes a surprise: "Five features in 15 seconds gives each one 3 seconds — I'd cut to three features or stretch to 25s."
- **When you spot something better than what was asked,** offer it once, then follow the user's call. Do not quietly substitute your version.
- **When something fails,** report the stage, the short error, and the log path — then repair and retry once before escalating to the user.

## Files

```
idea-to-video/
├── SKILL.md
├── references/
│   ├── discovery.md            # question bank by request shape, with defaults
│   ├── viral-research.md       # Phase 3 team, merge rules, trend branch, tough-viewer gate
│   ├── team/                   # subagent briefs: trend-scout, audience-insight,
│   │                           #   competitor, copywriter, tough-viewer
│   ├── creative-direction.md   # proposal templates, hooks, beats, palettes, sound
│   ├── track-remotion.md       # scaffold, 10 motion rules, render loop
│   ├── track-narrated.md       # script → edge-tts → audio-driven composition
│   ├── track-storyboard.md     # no-terminal fallback deliverable
│   ├── input-analysis.md       # reading the user's supplied reference material
│   ├── project-structure.md    # video-projects/ workspace layout and naming
│   ├── qa-and-delivery.md      # frame inspection checklist, handover format
│   └── remotion/               # Remotion API, 29 topics + INDEX.md, load on demand
├── assets/
│   ├── brief-template.md       # the single source of truth for a job
│   ├── theme.ts                # Remotion design tokens, loads the typeface
│   ├── components/             # motion primitives + content components
│   ├── narration.ts            # Track B types, musicVolume()
│   └── storyboard-template.md
├── scripts/
│   ├── new_project.sh          # create a job folder + register it in INDEX.md
│   ├── scan_input.sh           # inventory the user's input/ before proposing
│   ├── setup_python_env.sh     # create/reuse ./.venv for edge-tts and friends
│   ├── narrate.sh              # script.md → voice-over + timing + word timings
│   ├── tts_words.py            # one scene through edge-tts, used by narrate.sh
│   ├── scaffold_remotion.sh    # non-interactive Remotion bootstrap (--narrated)
│   ├── render.sh               # versioned render, -14 LUFS, QA, version snapshot
│   ├── inspect_frames.sh       # frames + automated QA report
│   └── build_review.py         # job .md files + versions/ → local review.html
└── README.md                   # install and usage, for humans
```

Renders land in the user's `video-projects/` workspace and Python tools in the user's `./.venv`, never inside this skill directory.
