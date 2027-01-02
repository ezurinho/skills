---
name: box
description: Hand a task to Claude Code running on a boxes.dev cloud box instead of this machine. Use when Francesco says "/box", "do this in a box", "run this on a box", "send this to boxes.dev", or wants to move or continue a local thread on a box. Starts a new Claude thread on a fresh devbox (or the Template box) with a self-contained brief, or imports an existing local thread and sends it a follow-up.
---

# /box: run work on a boxes.dev box

A box is a cloud Linux machine made from the project's Template box. The thread there is a
separate Claude Code session: it can't see this conversation, this Mac, T3 tools, the
Keychain, simulators or the browser. Everything it needs goes in the brief.

## 1. Find the project

- Run `dvb projects list` and match the current repository.
- If none matches, the project isn't set up on boxes.dev yet. Say so and offer the setup flow
  (`dvb agent-init`, which needs his approval before anything uploads). Stop there.

## 2. Make the code reachable

New devboxes start on the project's default branch, pulled from GitHub. If the task needs a
branch, check that it's pushed: `git rev-list --count origin/<branch>..<branch>` should print 0.
If commits are unpushed, ask before pushing. Never copy secrets into the brief.

## 3. Write the brief

Write it to a file in the scratchpad. Include:
- the goal, in his words plus what this conversation already settled
- the repo, the branch to check out (`git fetch origin && git checkout <branch>`) and the files that matter
- constraints from his CLAUDE.md that apply (they're copied to the box, but name the important ones)
- what "done" means: checks to run, what to report back
- what the box can't do (macOS-only builds, his phone, Doppler or Cloudflare sign-in he hasn't
  done on the box yet), so the agent doesn't burn time on it

## 4. Start the thread

Default target is a new devbox (isolated, thrown away later). Use `template` only when he asks
to change the Template box itself.

```bash
dvb threads start --project <project> --target new-devbox --agent claude \
  --model <this session's model id> --prompt-file <brief> \
  --idempotency-key "box-$(uuidgen)" --json
```

`dvb threads options --json` lists the models that box accepts. Read the JSON result for the
thread id and link, and give him the link: he follows it in the boxes.dev desktop or mobile app.

## 5. Continue an existing local thread instead

Use this when he wants a thread from his Mac (Claude Code or T3) to carry on in a box.

1. `dvb threads import --project <project> --agent claude --dry-run --json` lists the
   candidates. Pick by title and pass `--thread <id>` without `--dry-run`. It's a copy: the
   local thread keeps going separately, and nothing syncs back. Wait until the local thread is
   idle, or the copy misses its latest turns.
2. Find the imported thread with `dvb threads list --project <project> --json`, then
   `dvb threads send --thread <id> --prompt-file <brief> --idempotency-key "box-$(uuidgen)"`.

## 6. Report back

- `dvb threads read` hides long or formatted replies ("open the thread to view it"), so end every
  brief with: reply with one plain-text line, no markdown, e.g.
  `RESULT <check>=<pass|fail> ... failures=<names>`. Details go in a file the box agent writes.
- To wait for a result, run `dvb threads wait <thread-id> --timeout 2h` in the background (a new
  devbox takes about a minute to start), then `dvb threads read <thread-id>` and relay the line.
- When done, sleep the devbox: `dvb devboxes list --project <p>`, then
  `dvb devboxes sleep --project <p> --target <devbox>`.
- Otherwise hand over the link and stop. Mention the box-hours: the box is billed while it's
  awake, and idle devboxes go to sleep.
- If something in `dvb` doesn't match this skill, check `dvb <command> --help` and
  `dvb agent-docs threads-and-agents`, then fix this file.
