---
name: obscura-browser
description: "Fast headless browser (Obscura 0.2.9, Rust) installed on this PC. Use it to read JS-heavy pages, take screenshots or PDFs, click/fill forms, or scrape many URLs without Chrome. CLI at C:\\Users\\Administrator\\.capy\\work\\tools\\obscura\\obscura.exe, or MCP tools obscura_browser_* when connected."
---

# Obscura browser (headless, fast)

Obscura is an open-source headless browser for AI agents (Rust, Apache-2.0). It runs JS with V8 and renders pages without Chrome. Installed and tested on this PC (v0.2.9, Windows x86_64).

- Folder: `C:\\Users\\Administrator\\.capy\\work\\tools\\obscura\\`
- Binaries: `obscura.exe` and `obscura-worker.exe` (keep both plus the two `vcruntime140*.dll` in the same folder)
- Run it from bash (no window opens). Never start it with a visible console.

## When to use it

- A page needs JavaScript to show its content (web_fetch returns little or nothing).
- You need a screenshot or PDF of a page (landing checks, store listings, UI QA).
- You need to click, fill a form, or run JS on a page.
- You need to read many URLs at once (scrape).

For plain static pages, web_fetch is still fine.

## CLI (tested)

```bash
OB="C:/Users/Administrator/.capy/work/tools/obscura/obscura.exe"

# page as markdown / text / links / html
"$OB" fetch https://example.com --dump markdown
"$OB" fetch https://example.com --dump text

# run JS on the page
"$OB" fetch https://example.com --eval "document.title"

# screenshot (PNG) and wait a bit for animations
"$OB" fetch https://example.com --wait 2 --screenshot "C:/Users/Administrator/.capy/work/shot.png"

# many URLs at once, JSON lines
"$OB" scrape https://a.com https://b.com --concurrency 10 --format json --quiet

# CDP server for Playwright / Puppeteer (ws://127.0.0.1:9222)
"$OB" serve --port 9222

# MCP server over stdio (what Capy runs)
"$OB" mcp --slim
```

Useful flags: `--timeout 30`, `--wait-until load`, `--selector "#main"`, `--stealth` (anti-detection), `--proxy URL`, `--user-agent "..."`.

Local pages: private addresses (localhost, 127.0.0.1, 192.168.x.x) are blocked by default. Add `--allow-private-network` (or set `OBSCURA_ALLOW_PRIVATE_NETWORK=1`) to test a local dev server.

## MCP tools (when the `obscura` server is connected in Capy)

The server keeps one live page. Navigate first, then read or act:

- `obscura_browser_navigate`, `obscura_browser_back`, `obscura_browser_reload`, `obscura_browser_close`
- `obscura_browser_snapshot` (URL, title, elements, text), `obscura_browser_markdown`, `obscura_browser_links`, `obscura_browser_extract`
- `obscura_browser_click`, `obscura_browser_fill`, `obscura_browser_type`, `obscura_browser_press_key`, `obscura_browser_scroll`
- `obscura_browser_wait_for`, `obscura_browser_wait_for_text`, `obscura_browser_evaluate`
- `obscura_browser_screenshot` (PNG), `obscura_browser_pdf`
- `obscura_browser_get_cookies`, `obscura_browser_network_requests`, `obscura_browser_console_messages`

If the `obscura_browser_*` tools are not in your tool list, use the CLI above instead.

## Limits

- It is not Chrome: long-tail CSS, some Web APIs, media playback and fonts can differ. For pixel-exact UI tests keep Playwright/Chromium.
- No WebGL in the standard Windows build.
- Do not use it to log into accounts or bypass paywalls.
