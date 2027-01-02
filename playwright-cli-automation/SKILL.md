---
name: playwright-cli-automation
description: >
  Automates browsers using playwright-cli, a token-efficient CLI wrapper around Playwright designed for agentic workflows.
  Full command reference sourced from the cloned official Microsoft repo at playwright-cli/skills/playwright-cli/.
  TRIGGER when: user wants to automate a browser, scrape a page, fill a form, test a UI, or take screenshots;
  user mentions playwright-cli, browser automation, web scraping, or end-to-end testing;
  agent needs to click, type, navigate, or extract data from a website programmatically.
  SKIP when: exploratory/autonomous workflows where rich page introspection matters more than token cost — use Playwright MCP instead.
allowed-tools: Bash(playwright-cli:*) Bash(npx:*) Bash(npm:*)
version: 1.0.0
source: playwright-cli/skills/playwright-cli/SKILL.md (cloned from https://github.com/microsoft/playwright-cli)
---

# Browser Automation with playwright-cli

> Full source of truth: `playwright-cli/skills/playwright-cli/SKILL.md`
> Detailed task guides: `playwright-cli/skills/playwright-cli/references/`

---

## Installation

```bash
# check if installed
playwright-cli --version

# install globally
npm install -g @playwright/cli@latest

# install local reference skill guides (used by coding agents)
playwright-cli install --skills

# use local version if global not available
npx --no-install playwright-cli --version
```

---

## Core Interaction Loop (snapshot → ref → action)

```bash
playwright-cli open https://example.com   # open browser and navigate
playwright-cli snapshot                   # get accessibility tree with ephemeral refs (e1, e2…)
playwright-cli click e15                  # act using ref from snapshot
playwright-cli snapshot                   # always re-snapshot after page changes
playwright-cli close
```

Refs are ephemeral — re-snapshot after any navigation or dynamic update before interacting again.

---

## Element Targeting

```bash
# ref from snapshot (preferred)
playwright-cli click e15

# CSS selector
playwright-cli click "#main > button.submit"

# Role locator
playwright-cli click "getByRole('button', { name: 'Submit' })"

# Test ID
playwright-cli click "getByTestId('submit-button')"

# Inspect attributes not visible in snapshot
playwright-cli eval "el => el.getAttribute('data-testid')" e5
playwright-cli eval "el => el.id" e5
```

---

## Commands

### Core
```bash
playwright-cli open [url]
playwright-cli goto <url>
playwright-cli close
playwright-cli type <text>
playwright-cli click <ref> [button]
playwright-cli dblclick <ref> [button]
playwright-cli fill <ref> <text>
playwright-cli fill <ref> <text> --submit      # fill + press Enter
playwright-cli drag <startRef> <endRef>
playwright-cli hover <ref>
playwright-cli select <ref> <val>
playwright-cli upload <file>
playwright-cli check <ref>
playwright-cli uncheck <ref>
playwright-cli snapshot
playwright-cli snapshot --filename=after-click.yaml
playwright-cli snapshot <ref>                  # snapshot a specific element
playwright-cli snapshot --depth=4              # limit depth for efficiency
playwright-cli eval <func> [ref]
playwright-cli dialog-accept [prompt]
playwright-cli dialog-dismiss
playwright-cli resize <w> <h>
```

### Navigation
```bash
playwright-cli go-back
playwright-cli go-forward
playwright-cli reload
```

### Keyboard
```bash
playwright-cli press <key>       # e.g. Enter, ArrowDown, Tab
playwright-cli keydown <key>
playwright-cli keyup <key>
```

### Mouse
```bash
playwright-cli mousemove <x> <y>
playwright-cli mousedown [button]
playwright-cli mouseup [button]
playwright-cli mousewheel <dx> <dy>
```

### Save As
```bash
playwright-cli screenshot [ref]
playwright-cli screenshot --filename=page.png
playwright-cli pdf --filename=page.pdf
```

### Tabs
```bash
playwright-cli tab-list
playwright-cli tab-new [url]
playwright-cli tab-close [index]
playwright-cli tab-select <index>
```

### Storage
```bash
playwright-cli state-save [filename]
playwright-cli state-load <filename>

# Cookies
playwright-cli cookie-list [--domain]
playwright-cli cookie-get <name>
playwright-cli cookie-set <name> <val>
playwright-cli cookie-delete <name>
playwright-cli cookie-clear

# LocalStorage
playwright-cli localstorage-list
playwright-cli localstorage-get <key>
playwright-cli localstorage-set <k> <v>
playwright-cli localstorage-delete <k>
playwright-cli localstorage-clear

# SessionStorage
playwright-cli sessionstorage-list
playwright-cli sessionstorage-get <k>
playwright-cli sessionstorage-set <k> <v>
playwright-cli sessionstorage-delete <k>
playwright-cli sessionstorage-clear
```

### Network
```bash
playwright-cli route <pattern> [opts]
playwright-cli route "**/*.jpg" --status=404
playwright-cli route "https://api.example.com/**" --body='{"mock": true}'
playwright-cli route-list
playwright-cli unroute [pattern]
```

### DevTools
```bash
playwright-cli console [min-level]
playwright-cli network
playwright-cli run-code <code>
playwright-cli run-code --filename=script.js
playwright-cli tracing-start
playwright-cli tracing-stop
playwright-cli video-start [filename]
playwright-cli video-chapter <title>
playwright-cli video-stop
```

### Open Parameters
```bash
playwright-cli open --browser=chrome       # or firefox, webkit, msedge
playwright-cli open --headed               # visible browser
playwright-cli open --persistent           # save profile to disk
playwright-cli open --profile=/path/to/profile
playwright-cli open --config=my-config.json
playwright-cli attach --extension          # connect via browser extension
playwright-cli attach --cdp=chrome         # attach to running Chrome/Edge
playwright-cli attach --cdp=http://localhost:9222   # attach via CDP endpoint
playwright-cli delete-data
```

### Raw Output (pipe-friendly)
```bash
playwright-cli --raw eval "JSON.stringify(performance.timing)" | jq '.loadEventEnd - .navigationStart'
playwright-cli --raw snapshot > before.yml
playwright-cli --raw cookie-get session_id
playwright-cli --raw localstorage-get theme
```

---

## Session Management

```bash
playwright-cli -s=name open example.com --persistent   # named persistent session
playwright-cli -s=name click e6
playwright-cli -s=name close
playwright-cli -s=name delete-data

playwright-cli list          # list all sessions
playwright-cli close-all     # close all browsers
playwright-cli kill-all      # force-kill all browser processes

# environment variable alternative
PLAYWRIGHT_CLI_SESSION=myapp claude .
```

---

## Monitoring Dashboard

```bash
playwright-cli show    # opens visual dashboard with live screencast of all sessions
```

---

## Configuration File

Auto-loaded from `.playwright/cli.config.json` or specify with `--config`:

```bash
playwright-cli --config path/to/config.json open example.com
```

Key options: `browser.browserName`, `browser.isolated`, `browser.userDataDir`, `browser.launchOptions`, `browser.cdpEndpoint`, `outputDir`, `outputMode`, `network.allowedOrigins`, `network.blockedOrigins`, `timeouts.action`, `timeouts.navigation`

---

## Common Task Recipes

### Form Submission
```bash
playwright-cli open https://example.com/form
playwright-cli snapshot
playwright-cli fill e1 "user@example.com"
playwright-cli fill e2 "password123"
playwright-cli click e3
playwright-cli snapshot
playwright-cli close
```

### Scrape Page Data
```bash
playwright-cli open https://example.com
playwright-cli snapshot
playwright-cli --raw eval "JSON.stringify([...document.querySelectorAll('a')].map(a => a.href))" > links.json
playwright-cli close
```

### Multi-tab Workflow
```bash
playwright-cli open https://example.com
playwright-cli tab-new https://example.com/other
playwright-cli tab-list
playwright-cli tab-select 0
playwright-cli snapshot
playwright-cli close
```

### Debugging with DevTools
```bash
playwright-cli open https://example.com
playwright-cli tracing-start
playwright-cli click e4
playwright-cli fill e7 "test"
playwright-cli console
playwright-cli network
playwright-cli tracing-stop
playwright-cli close
```

---

## When to Use playwright-cli vs Playwright MCP

| Scenario | Use |
|----------|-----|
| Coding agent, token-efficiency matters | **playwright-cli** |
| Known page structure, structured automation | **playwright-cli** |
| Exploratory, rich page introspection needed | **Playwright MCP** |
| Long-running autonomous workflow with persistent state | **Playwright MCP** |

---

## Detailed Reference Guides

All guides are in the cloned repo at `playwright-cli/skills/playwright-cli/references/`:

- [Running and Debugging Playwright Tests](playwright-cli/skills/playwright-cli/references/playwright-tests.md)
- [Request Mocking](playwright-cli/skills/playwright-cli/references/request-mocking.md)
- [Running Playwright Code](playwright-cli/skills/playwright-cli/references/running-code.md)
- [Browser Session Management](playwright-cli/skills/playwright-cli/references/session-management.md)
- [Storage State (cookies, localStorage)](playwright-cli/skills/playwright-cli/references/storage-state.md)
- [Test Generation](playwright-cli/skills/playwright-cli/references/test-generation.md)
- [Tracing](playwright-cli/skills/playwright-cli/references/tracing.md)
- [Video Recording](playwright-cli/skills/playwright-cli/references/video-recording.md)
- [Inspecting Element Attributes](playwright-cli/skills/playwright-cli/references/element-attributes.md)
