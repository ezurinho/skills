---
name: hooks-author
description: Write or fix .devin/hooks.v1.json hook files. Use when creating Devin CLI hooks (tool-call guards, lifecycle events, commit hooks) or debugging why a hook isn't firing.
argument-hint: "<event and what the hook should do>"
allowed-tools:
  - read
  - grep
  - glob
  - exec
  - edit
---

Help the user author a Devin CLI hook in `.devin/hooks.v1.json` (project) or
`~/.config/devin/hooks.v1.json` (global).

1. **Understand intent.** What event should trigger the hook, what command
   should run, and what should happen on failure (block, warn, log)?

2. **Check the docs.** Consult the Devin CLI docs for hooks (`devin-cli`
   skill / docs.devin.ai → extensibility → hooks) for the exact event names,
   matcher syntax, exit-code semantics, and payload passed to the hook
   command. Do not guess field names — hook schemas are versioned
   (`hooks.v1.json`).

3. **Write the config.** Add the hook to `hooks.v1.json` using the smallest
   matcher that covers the intent. Keep hook commands short — extract long
   scripts to a file under `.devin/` and call it from the hook.

4. **Verify.** Validate the JSON parses (`python3 -m json.tool`), confirm
   the matcher actually matches the intended tool/event, and if possible
   dry-run the hook command with a sample payload.

5. **Report.** Show the final block added and explain the failure
   semantics (which exit code blocks vs. warns).
