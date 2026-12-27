---
name: potassium-mcp
description: Drive the local Potassium (Roblox executor) app on Esteban's PC through its local MCP server - list connected clients, run Luau scripts, read/clear the console, and manage editor tabs.
---

# Potassium local MCP

Potassium 2.7.x exposes a local MCP server at `http://127.0.0.1:8225/mcp`
(Agent access screen, bearer token in the app). Capy cannot register a
`127.0.0.1` MCP server itself (it requires public HTTPS), so call it through the
helper script on the device:

```
python C:/Users/Administrator/.capy/work/potassium/pot.py <command>
```

## Commands

- `clients` - list connected Potassium clients (pid). Call this first.
- `exec "<luau source>" [--client <pid>]` - run Luau in the client; omit
  `--client` to run on every connected client. Returns a console cursor.
- `console [--after <cursor>] [--wait 1500]` - read captured console output
  produced after a cursor.
- `tabs` - list open editor tabs.
- `clear` - clear the console.
- `tools` - raw `tools/list` payload.

## Rules

- The bearer token lives inside `pot.py`. Never print it, paste it in chat, or
  commit it. If a call returns 401, ask Esteban for a fresh token from
  Settings -> Agent access -> Copy agent config (or Bearer token).
- Potassium uses a connected Roblox client; if `clients` returns `count: 0`, tell
  Esteban to attach a client instead of retrying in a loop.
- This is Esteban's own licensed install on his own PC: use it only for work he
  asked for (game analysis, UI screenshots, script tests). Nothing visible on
  screen, no unsolicited scripts.
