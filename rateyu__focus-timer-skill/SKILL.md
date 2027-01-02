---
name: rateyu__focus-timer-skill
description: Starts a cross-platform Pomodoro-style focus timer that counts down a work session and can put the computer to sleep afterward to force a break. Use when the user asks to start a focus/pomodoro session, set a work timer, or wants the machine to sleep automatically after a period of focused work.
---

# Focus Timer

A simple Pomodoro-style focus timer. It counts down a work session in the
terminal, then reminds you to get up and move, and (by default) puts the
computer to sleep so you're forced to take a real break.

## When to use this skill

Use this when the user wants to:
- Start a focused work / Pomodoro session for N minutes
- Get periodic reminders of time remaining during a work session
- Have their computer automatically sleep after a work session ends, to
  enforce a break

## How to use it

Run the bundled script with Python 3:

```bash
python3 scripts/pomodoro.py start --work 50
```

Options:
- `--work <minutes>`: length of the focus session in minutes (default: 50)
- `--no-sleep`: don't put the computer to sleep when the session ends

The script prints the remaining time roughly once per minute and, when the
countdown reaches zero, prints a break reminder. Unless `--no-sleep` is
passed, it then sleeps/suspends the computer:
- macOS: `pmset sleepnow`
- Windows: `rundll32.exe powrprof.dll,SetSuspendState 0,1,0`
- Linux: `systemctl suspend` (falls back to `loginctl suspend`)
- WSL (Windows Subsystem for Linux): detected automatically — WSL has no
  real systemd/logind session, so `systemctl`/`loginctl suspend` fail with
  "Interactive authentication required". Instead the script calls the
  Windows-side `rundll32.exe powrprof.dll,SetSuspendState 0,1,0` through
  WSL interop (with a fallback to the explicit `/mnt/c/...` path and to
  `powershell.exe`).

The countdown runs in the foreground and blocks until the session ends or
the user cancels it with Ctrl+C.

## Notes

- No third-party dependencies — pure Python 3 standard library.
- Ask the user for the desired duration if they don't specify one; otherwise
  the default is 50 minutes.
- If the user is on a shared or headless machine, confirm before letting the
  session sleep the computer (`--no-sleep` avoids this entirely).
