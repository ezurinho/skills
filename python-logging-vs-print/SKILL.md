---
name: python-logging-vs-print
description: 'Separate diagnostic logging from user-facing output in Python. Use print() (stdout) for the program''s primary output and any report the user reads or copies; use the logging module for non-interactive progress, debug, and error diagnostics (stderr). print() belongs only in the entry-point module — imported logic returns data (or logs), never prints. Configure logging once at the entry point with force=True.'
argument-hint: 'Describe the CLI/script output you want to review'
user-invocable: true
reusable: true
---

# Python Logging vs Print

Use this skill when deciding how a Python program emits text: `print()` for talking to the user, the `logging` module for diagnostics.

Companion skills: [python-init-files](../python-init-files/SKILL.md) for package layout and `getLogger(__name__)` naming; [test-writing](../test-writing/SKILL.md) for asserting on returned data instead of captured stdout.

## When To Use

- Writing or reviewing a CLI, script, or tool that produces terminal output
- Deciding whether a given line should be `print()` or `logger.info()`
- A user reports that expected output "isn't showing up"
- Emitting a report, result, or field value the user must read or copy
- Adding progress/debug tracing to a long-running operation

## Out Of Scope

- Choosing a log aggregation/shipping stack or a structured-logging (JSON) formatter.
- The `warnings` module (developer-facing API deprecation notices), which is a separate channel from `logging`.
- Rich terminal UIs (full-screen TUIs, tables); this skill covers only the print-vs-log routing decision, not rendering.

## Core Distinction

Ask one question of every line of output:

- **"Is this the answer the user asked for?"** → `print()` (user-facing communication).
- **"Is this about how the program is running?"** → `logging` (diagnostics).

Primary output, results, and reports are a contract with the user. Progress, debug detail, and internal warnings are diagnostics for an operator or a log file. They are different audiences and belong on different streams — do not conflate them.

## User-Facing Output → `print()`

- Use `print()` for the program's primary output: results, reports, computed values, and anything the user reads or copies into a config/command.
- It goes to **stdout** and is always visible regardless of log configuration.
- Emit it bare — no `INFO modulename:` prefix — so it is clean to read, pipe, and copy.
- Never gate primary output behind a log level. A report that vanishes when logging is unconfigured (or set above `INFO`) is a bug.
- Interactive prompts (`input()`, `getpass`) are user-facing too; they are not logging.

## Entry Point Prints; Imported Modules Log

- `print()` may appear **only in the entry-point module** — the one run as the program (`if __name__ == "__main__"`, the `console_scripts` target, the top-level `main`). That module owns all user I/O: argument parsing, prompts, `print()`, and logging setup.
- **Any module imported by other code never calls `print()`** — this is not just about published "libraries" but all reusable logic: helpers, services, data layers, a package's own submodules. The dividing line is "is this module the entry point?", not "is this a third-party package?".
- An imported module **may** emit diagnostics via `logger = logging.getLogger(__name__)` — logging is fine because the application controls whether and where it appears. It **must not** `print()`, must not configure logging (no `basicConfig`, no handlers), and must not read stdin.
- Imported logic communicates by **returning values** (or yielding, or raising) — the entry point decides how to present them. When a deep function "needs to tell the user something," return that up to the entry point (structured data, or a typed exception if the stack is long); do not print from the depths.
- Why: imported logic gets reused from tests, other CLIs, servers, and notebooks, where writing to stdout is wrong, noisy, or untestable. Hardcoding `print()` couples logic to one presentation and makes the result impossible to assert on without capturing stdout.

## Diagnostics → `logging`

- Use `logging` for non-interactive information: progress, timing, retries, and problems.
- Level guide:
  - `DEBUG` — detailed tracing for debugging.
  - `INFO` — high-level progress ("Fetching X", "Wrote N rows").
  - `WARNING` — recoverable problems / degraded behavior.
  - `ERROR` / `CRITICAL` — failures.
- The default `StreamHandler` writes to **stderr**, which keeps diagnostics out of the stdout data stream — a caller can pipe real output without log noise mixed in.
- Route genuine problems through `logger.warning`/`logger.error`, even in an otherwise `print()`-based report, so they stay off stdout and remain visible at default levels.
- Pass log arguments lazily — `logger.info("Wrote %s rows", n)`, not an f-string — so the message is only formatted when the level is enabled.
- In an `except` block, use `logger.exception("...")` (or `logger.error("...", exc_info=True)`) to capture the traceback with the message.

## Streams

- **stdout** = the data / the answer. Keep it parseable and pipe-friendly.
- **stderr** = diagnostics, progress, warnings, errors.
- A rule of thumb: if redirecting stdout to a file should capture it, it is `print()` output; if it belongs in a log, it is `logging`.
- Transient interactive UI (progress bars, spinners) is a third case: user-facing but not the answer. Write it to **stderr** directly — as `tqdm`/`rich` do by default — not through `logging` and not to stdout, so it neither pollutes piped data nor depends on log level.

## Entry-Point Configuration

- Configure logging **once**, at the program entry point (e.g. `main()`), never in library modules.
- `logging.basicConfig()` is a **silent no-op if the root logger already has a handler** — and an imported dependency may install one at import time, leaving your config unapplied. Pass `force=True` (Python 3.8+) so it takes.
- Prefer **quiet by default, verbose for us**: keep the root at `WARNING` and raise only your own loggers to `INFO`. A blanket `basicConfig(level=INFO)` also turns on every chatty dependency (`httpx`, `urllib3`, browser/render libs), burying your output in noise.

  ```python
  APP_LOGGERS = ("myapp", "myapp.fetch", "mylib")  # your packages' logger names

  logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s",
                      force=True)
  for name in APP_LOGGERS:
      logging.getLogger(name).setLevel(logging.INFO)
  ```
  A child logger's `INFO` records still reach the root handler (whose level is `NOTSET`/0), while sibling library loggers inherit the root `WARNING` and stay silent. Name loggers with `getLogger(__name__)` so a package prefix promotes all its modules at once.
- Reach for per-logger demotion (`getLogger("noisy_dep").setLevel(WARNING)`) only for a stray library that logs `INFO` under its own explicit level — not as the primary strategy.
- Map verbosity flags to levels (`-v` → `DEBUG`, `-q` → `WARNING`); do not use them to hide user-facing `print()` output.

## Example

```python
# logic.py — imported module: returns data, logs diagnostics, never prints
logger = logging.getLogger(__name__)

def discover_fields(tickets):
    logger.info("Scanning %s tickets", len(tickets))   # diagnostics -> stderr, OK to log
    return [(t.id, t.name) for t in tickets if t.candidate]   # result flows back to caller

# cli.py — entry point: owns all user I/O (argument parsing, logging setup, print)
def main():
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s",
                        force=True)
    logging.getLogger("logic").setLevel(logging.INFO)  # promote just our own loggers
    report = discover_fields(load_tickets())
    for field_id, name in report:                      # only the entry point prints
        print(f"  {field_id} ({name})")
    if not report:
        logger.warning("No candidate fields found")    # problem -> stderr
```

## Checklist

- [ ] Is every line classified: user-facing (`print`) vs diagnostic (`logging`)?
- [ ] Does `print()` appear **only** in the entry-point module, never in imported logic?
- [ ] Do imported modules return/yield/raise (or log) instead of printing?
- [ ] Does the primary output/report use `print()` so it is visible regardless of log level?
- [ ] Are progress and problems on `logging` (stderr), not stdout?
- [ ] Is logging configured once at the entry point with `force=True`?
- [ ] Do log calls pass args lazily (`%s`) and use `logger.exception` for tracebacks?
- [ ] Do imported modules only `getLogger(__name__)` — no `print`, no `basicConfig`?
- [ ] Do verbosity flags change log level without hiding user-facing output?
