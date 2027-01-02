---
name: codex-live
description: Use when the user asks to hand a task to Codex, get a second opinion or independent check from Codex, or watch Codex work, and when a self-contained side task (fact-checking a finished document against its sources, a read-only code investigation, mechanical edits or data cleanup) could run in the OpenAI Codex CLI while you keep working. macOS only. Triggers include "ask Codex", "let Codex do it", "have Codex review this", "run it in Codex", "派给 Codex", "让 Codex 查一下", "用 Codex 复核".
summary: Hand a task from Claude Code to the Codex CLI in a visible Terminal window, so the user watches every step live while Claude keeps working, then read the result and verify it.
version: 1.0.0
tags: [codex, claude-code, delegation, multi-agent, second-opinion, macos]
---

# codex-live

Hand one self-contained task to the OpenAI Codex CLI. It runs in a new Terminal window, so
the user sees the prompt you sent and everything Codex does, as it happens. You get a run
directory back at once and keep working; when Codex stops, you read its result there.

**Needs:** macOS, and the Codex CLI installed and signed in (`codex --version` works).

**The scripts** are in the `scripts/` folder next to this file. The examples below write
`scripts/...`; if your shell does not stay in this skill's directory between commands, call
them by absolute path instead.

## What to hand over, and what to keep

| Hand to Codex | Keep yourself |
|---|---|
| An independent check of something you wrote: give it the document and the original sources, ask for every claim that doesn't match | Anything the user must decide, and the conversation with the user |
| A read-only question about a codebase ("how does X work today?") while you do something else | Anything that sends, posts, publishes or deletes outside the machine |
| Mechanical work with a clear finish line: bulk edits, data cleanup, a script from a spec | Work that needs a password, a login or the user's accounts |

Codex starts with none of your context. If the task can't be explained in a prompt file, it
isn't ready to hand over.

## Steps

1. **Tell the user** in one line what you are handing to Codex, and that Terminal windows
   will open (one for a quick check, one for the task).

2. **Check Codex can run** (once per session). A used-up quota or a sign-in problem looks
   like an instant finish with no answer, so find out with a ten-second task first:
   ```bash
   smoke=$(mktemp -t codex-smoke)
   echo "Reply with the single word: ok" > "$smoke"
   run=$(zsh scripts/codex-live.sh "$PWD" "$smoke" read-only --skip-git-repo-check)
   zsh scripts/codex-live-status.sh --wait "$run"
   ```
   Working looks like `status: finished, exit code 0` followed by `ok`. Anything else: read
   what the status script printed, tell the user, and stop here.

3. **Write the prompt file** (any path; a temp file is fine). Four parts, in this order:
   - **Goal** - one sentence.
   - **Read** - the exact files or folders to work from, as absolute paths.
   - **Output** - where the result goes and its shape. In `read-only` Codex cannot write
     files, so the output is its final message. In `workspace-write` it can be a file path.
   - **Done when** - the check that tells Codex it has finished.

4. **Launch.** The script prints the run directory and returns at once. Keep that path:
   ```bash
   run=$(zsh scripts/codex-live.sh <workdir> <prompt-file> read-only)
   ```
   - `<workdir>` is the folder Codex works in: the project or folder that holds the files
     the task is about.
   - The third argument is the sandbox: `read-only` (the default), or `workspace-write`
     when the task must change files in `<workdir>`.
   - Anything after the sandbox goes straight to `codex exec`. To pass extra arguments you
     must write the sandbox too. Common ones: `--skip-git-repo-check` when `<workdir>` is
     not a git repository, `-m <model>`, `-c model_reasoning_effort=high`.
   - Leave the model alone unless the user asks: without `-m`, Codex uses the model set in
     the user's own Codex configuration.

5. **Wait for that run.** Always pass the run directory, so you never read another run's
   result:
   ```bash
   zsh scripts/codex-live-status.sh --wait "$run"
   ```
   Run it in the background and carry on if your environment tells you when a background
   command ends; otherwise run it in the foreground. It prints the status and Codex's final
   message, and its exit code tells you what happened:

   | Exit code | Meaning | What to do |
   |---|---|---|
   | 0 | Codex finished cleanly | Go to step 6 |
   | 1 | Codex stopped with an error, or the window was closed | Read the printed end of `output.log`, tell the user |
   | 3 | Still running: Codex has printed nothing for 15 minutes, or 3 hours have passed | Tell the user; run `--wait` again to wait at least 15 more minutes, or ask them to look at the window |
   | 2 | No such run directory | Check the path you passed |

6. **Verify, then report.** The final message that `--wait` printed is also saved in
   `<run-dir>/last-message.md`. Check its claims against the files before you repeat them to
   the user. After a `workspace-write` run, look at what changed (`git diff` in a git
   repository) before you call it done. When Codex disagrees with something you concluded,
   assume you are the one who is wrong and re-check the source.

With Terminal's default settings the window stays open after Codex finishes, so the user can
scroll back and close it when they like.

## Run directory

`~/.local/share/codex-live/<YYYYMMDD-HHMMSS>/` (a second run in the same second gets `-2`).
Change the location with `CODEX_LIVE_HOME`.

| File | What it is |
|---|---|
| `prompt.md` | The prompt that was sent |
| `output.log` | Everything Codex printed, errors included |
| `last-message.md` | Codex's final message. Empty or missing when Codex never answered |
| `done` | How the run ended. The file appears only when the run is over, so it is the one reliable "finished" signal. Normally Codex's exit code; `129` when the run was cut short (window closed, interrupted, or Codex died without an exit code) |
| `run.command`, `exit-code` | Internal: the script the window runs, and Codex's raw exit code |

## When something goes wrong

| What you see | What it means, and what to do |
|---|---|
| Finished with no last message | Codex gave no answer. When it also finished within seconds, the usual causes are a used-up quota, a sign-in problem or an argument Codex doesn't accept. The status script prints the end of `output.log`; read it and tell the user |
| `Not inside a trusted directory` in `output.log` | `<workdir>` is not a git repository. Add `--skip-git-repo-check` after the sandbox |
| `sandbox must be read-only or workspace-write` | The third argument is not a sandbox name: a typo, or an extra argument put where the sandbox goes. Write the sandbox third, extra arguments after it |
| `finished, exit code 129` | The run was cut short: most likely the user closed the window or interrupted it. Ask before running it again |
| Error-looking lines in `output.log` after a clean finish | Codex prints warnings from its own setup (plugins, connectors). Judge the run by its exit code and final message, not by stray log lines |
| Several tasks to hand over | Launch them one after another, each with its own prompt file, and keep each run directory with its task. Don't point two `workspace-write` runs at the same files |
| You need `codex exec` without a window | Give it the prompt on stdin (`codex exec ... - < prompt.md`). A background `codex exec` with no stdin waits forever for input |

## Limits

- macOS only: the window is opened with `open -a Terminal`. Set `CODEX_LIVE_TERMINAL` to use
  another terminal app that can open `.command` files. Set `CODEX_BIN` to the full path of
  the Codex binary if it is not on `PATH`.
- One task per window. There is no back-and-forth with Codex inside a run; to follow up,
  write a new prompt that includes what the first run found.
