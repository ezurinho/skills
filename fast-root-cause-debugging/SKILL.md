---
name: fast-root-cause-debugging
description: Use when diagnosing a bug, error, crash, or unexpected behavior. Covers reproducing it, tracing the root cause, and finding other places with the same cause. Do not use for new features or for writing tests on working code (use real-tests-and-verification).
---

# Fast Root Cause Debugging

Agents often guess at fixes or patch the symptom. Even when they fix one spot, they miss other places with the same bug.

## Rules

- Reproduce the error and capture the exact message, failing line, and inputs. If you cannot reproduce it, say so and treat the cause as `inferred`.
- Check what changed recently (`git log`, `git diff`, config, dependency versions) when the code used to work.
- Trace backward to where the bad value or state was created. Fix it there instead of adding null checks or fallbacks at the crash site.
- State your hypothesis and test it. Change one thing at a time, and undo changes that did not help.
- After finding the cause, search the repository for the same mistake. Fix the places that share this root cause. Report similar-looking code with a different cause instead of changing it.
- Check whether bad data was already saved. Report it, and do not alter stored data without approval.
- Add a regression test, re-run the reproduction, and remove temporary debug output.
- After two failed fixes, stop and report what you tried, what you learned, and what you would check next.

## Example

Bad:
`user.email` is `None` in `send_receipt()`, so the agent adds `if not user.email: return`. Receipts now fail silently, and `send_welcome()` still crashes.

Good:
The agent traces the `None` to `create_user()`, which drops the field, and fixes the assignment. It searches `rg "\.email"`, confirms that the other consumers now receive a value, adds a regression test, and reports that users created before the fix still have no email.
