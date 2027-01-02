---
name: samsung-tv-lan-control
description: Control Samsung TVs directly on the LAN (WebSocket remote).
version: 1.3
author: Kryssi, Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [samsung, tv, lan, websocket, remote-control, smartTV]
    related_skills: [samsung-smart-tv]
---

# Samsung TV - Direct LAN Control

Use this when the user wants to control a Samsung TV **directly on the local network** (no SmartThings cloud, no OAuth). Covers keys AND app launching over LAN (REST). For cloud/OAuth control or off-LAN access, use the `samsung-smart-tv` skill instead.

## When to use which route
- **LAN direct (this skill):** TV and controller share a LAN; user wants a lightweight remote with no cloud setup. Talks to the TV's built-in device-info HTTP API (port 8001) and remote-control WebSocket (port 8002).
- **SmartThings cloud (`samsung-smart-tv`):** user wants OAuth-managed control, app launching, or is off-LAN.

## Procedure

### 1. Discover the TV and confirm remote support
Query the device-info API (plain HTTP, port 8001):

    http://<TV_IP>:8001/api/v2/

Read the JSON and confirm:
- `remote_available` is `true` and `remote` is `"1.0"` (or higher) -> the remote-control channel exists.
- `TokenAuthSupport` is `true` -> token-based approval applies (step 3).
- Note `wifiMac` (for wake-on-LAN), `PowerState`, `modelName`.

**Pitfall:** private/LAN IPs are usually blocked by URL-fetch tools. Query them with `terminal` (curl or a small Python script), not the web-extract tool.

### 2. Connect to the remote channel (WebSocket, port 8002)
- URL: `wss://<IP>:8002/api/v2/channels/samsung.remote.control?name=<base64_app_name>`
- The app name goes in `name=`, base64-encoded, then URL-encoded (base64 can contain `+`, `/`, `=`).
- The TV uses a **self-signed certificate** -> disable cert/hostname verification (e.g. `ssl.CERT_NONE`).

**Just connect and listen.** The TV reacts to the connection itself. Do NOT send a client-side handshake/registration message - an unrecognized client method is rejected (`unrecognized method value : ...`) and adds nothing.

### 3. Handle the one-time approval popup (human in the loop)
This is the slowest part - design for it:
- On the **first** connection from an unknown app name, the TV shows a popup ("Gerät erlauben?" / "Allow device?") and **waits for the user to approve with the TV remote**. The TV answers **only after** approval.
- Approval latency is human-bound and can be long (tens of seconds). Wait **>= 60 s** by default and **remind the user periodically** ("Is the popup on the TV confirmed?") so they can approve at their pace. Do NOT treat a slow or silent TV as an error during this window.
- After approval the TV returns a **token**. Persist it to a file **outside the source/repo** (it is a secret) and **reuse it** on later connections - with a valid token the popup does not reappear and the TV answers immediately.
- **Keep the app name stable.** A different app name is treated as a new device and re-triggers the popup.
- To suppress the popup entirely, set it on the TV: Einstellungen -> Allgemein & Datenschutz -> Externe Geräteverwaltung -> Geräteverbindungsmanager -> Zugriffsbenachrichtigung -> "Immer erlauben".

### 4. Send keys
- Payload shape and full details in `references/protocol.md`.
- Pause **>= 200-300 ms between keys** or the TV drops commands.
- Key-code rules: on 2016+ models use `KEY_POWER` (not `KEY_POWEROFF`); never use `KEY_POWERON`.
- **For testing, use state-neutral combos** (e.g. `KEY_VOLUP` then `KEY_VOLDOWN` = net zero) so you don't change the TV's real state.

### 5. Persist the workflow (so it is not re-discovered next session)
Once the LAN path works end-to-end, persist the knowledge so future sessions start with it loaded:
- Keep the procedure as this **skill** so a future session starts with it loaded.
- Write a Markdown document in the user's language in the project's docs folder covering all the important information - ports 8001/8002, the approval popup, token persistence, key codes, and key timing - **with small runnable Python snippets** (working code examples, not just prose).
- Write a **usage README** next to the test tool: how to invoke it, all CLI options, typical commands, popup handling, and troubleshooting.
- Point both the tool's `--key` help and the docs at the bundled `references/Key_codes.md` as the single source of key codes.

### 6. If the user wants a GUI instead of a CLI
Build a small config-driven Tkinter app: `ButtonConfig.xml` defines sections (div-like) and buttons, one connect button carries a status LED (green/red, orange blinking while waiting for TV approval), the rest are key buttons. If the user wants a menu too, add `MenuConfig.xml` (hamburger ☰ top right, same extensibility philosophy). Full recipe incl. threading model, menu pattern and smoke test: `references/gui-app.md`.

**GUI icons:** every button is an **original `tk.Button`**: shadow (`relief='raised'`, `bd=1`) and centering (`anchor='center'`) are tk.Button defaults; multiple color emoji + `\r\n` lines render natively inside the button text **when the GUI runs on the system Python** (`/usr/bin/python3`, Tk 8.6 - measured: color emoji render natively even with the default font). A project venv with a newer Tk (9.x) may render white tofu instead, so check which interpreter the GUI runs on and pick the one that renders color. **Every tk.Button parameter is optionally per-button in `ButtonConfig.xml`**: `config.py button_kwargs()` auto-deserializes bg/fg/activebackground/activeforeground/relief/anchor/justify/cursor/bd/width/height/padx/pady/wraplength/state plus `font="Blobmoji, 16"` (comma form); `color` is a legacy alias for `bg`; unknown attributes are ignored (no crash). A `<section font="Blobmoji, 16">` attribute sets the default font for **all buttons of that section** (precedence: button's own `font` > section `font` > `TkDefaultFont` 11; config.py parses it via `parse_font`, gui.py `_make_button(..., sec_font=...)`). tkinter already provides everything natively - do not reimplement it with an icon compositor. Before adopting a new glyph, pixel-probe it in the real GUI font - some BMP symbols stay monochrome even inside color-emoji fonts (⎋ U+230B under Blobmoji); recipe + verified nav glyph set in `references/gui-app.md`. Optional `font=` parameter choices for color-emoji styles: Noto Color Emoji (system) → Blobmoji (~/.local/share/fonts/Blobmoji.ttf) → Twemoji COLRv0.

### 7. Launch apps over LAN (REST, port 8001) - verified on 2020+ models
- **Check the project's docs folder FIRST** for a locally verified app-ID list before probing - IDs verified on that TV are recorded there; re-probing known IDs wastes time.
- **Working path:** `GET http://<IP>:8001/api/v2/applications/<id>` (200 = TV knows the ID; JSON has `name`, `running`, `version`) detects the app, then `POST http://<IP>:8001/api/v2/applications/<id>` with `Content-Length: 0` and no body launches it (200 + `true`). **No token needed** on this endpoint.
- **No app-list endpoint exists** (`GET /api/v2/applications/` -> 404): probe a catalog of known app IDs one by one with GET, match the `name` field, then POST (same approach as `samsung-tv-mcp`). On some TVs the Apps area is blocked by a persistent store error, so `sdb`/Developer-Mode enumeration is not a reliable route - the ID-catalog probe is.
- **Verify success by state, never by send-ACK:** poll the GET until `running=true`, or read DIAL `<state>` from `:8001/ws/apps/<Name>`.
- **`running` vs `visible`:** `running` is a **superset** of foreground - a background app reports `running:true, visible:false`; POST returns a bare `true` (launch, not status). The `visible` flag lags or is unreliable on some apps (Disney+ stayed `visible:false` while on screen; YouTube lags seconds after opening) - use `running=true` as launch proof and `visible` only as a foreground hint.
- IDs are **not universal**: Netflix `3201907018807` works on a 2020 TU69xx; the older `11101200001` returns 404 there. YouTube `111299001912` also recognized.
- The TV may show an "allow?" popup once on the first launch - warn the user before launching.

## Pitfalls (always apply)
- Enforce wait deadlines over a **reader-thread queue**, not `recv()` timeouts - the TV emits ping frames between messages that the WS library swallows, so `recv()` can block deceptively long.
- **After splitting a working app into modules, re-verify every cross-module import** (`py_compile` all files) and run the connect flow headlessly before GUI testing - a `NameError` in a daemon worker thread dies silently and never surfaces in the GUI; the symptom mimics "TV approved the popup but nothing happens".
- **Connect and listen; do not send a handshake** - the TV drives the approval flow and rejects unrecognized client methods.
- **Store the approval token outside the repo and reuse it** - it is a secret, and a valid token skips the popup.
- **A saved but stale/revoked token re-triggers the popup on every connect** - if the popup shows despite `token.txt` existing, the token is stale: re-approve on the TV and save the new token the TV returns.
- **Keep the app name stable** across runs - a new name is a new device and re-triggers the popup.
- **Pause >= 200-300 ms between keys** - the TV drops commands sent faster.
- **Unknown key codes are silently ignored** (the TV sends NO `ms.error` for them) - the bundled `references/Key_codes.md` is the authoritative source; read it before sending any key. Example: `KEY_VOLUP`/`KEY_VOLDOWN`, never `KEY_VOLUMEUP`/`KEY_VOLUMEDOWN`.
- **Query LAN IPs via terminal/curl**, not URL-fetch tools - private addresses are blocked.
- **`ed.apps.launch` / `ed.installedApp.get` over the WS channel are silently ignored on newer firmware** (2020+ models; the direct-method form even answers `ms.error: unrecognized method`) - use the REST path (step 7) for app launching. DIAL `POST /ws/apps/<Name>` and `/run` are dead ends there too (401/404; the WS token is not accepted on either).

## See also
- `references/protocol.md` - message shapes, key payload, device-info fields, timing, wake-on-LAN.
- `references/gui-app.md` - config-driven Tkinter GUI remote app: ButtonConfig.xml schema, LED status, worker-thread + `root.after()` marshalling, start.sh, smoke test, emoji-glyph pixel probe + verified glyph set.
- `references/Key_codes.md` - bundled copy of the project's key-code table; single source of truth for KEY_* names (2016+ rule: use `KEY_POWER`, not `KEY_POWEROFF`).
- `samsung-smart-tv` skill - the cloud/SmartThings route.
