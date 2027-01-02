---
name: leancoderkavy__tradewink-mcp-skill
description: Connect to and safely use Tradewink MCP for market research, portfolio context, and confirmation-gated orders. Use when the user mentions Tradewink, @tradewink/mcp, tradewink.com/mcp, trading quotes/portfolio via MCP, or wants an AI trading assistant connected to brokers.
---

# Tradewink MCP

Teach the agent how to connect and use the **live** Tradewink Model Context Protocol stack. Do not rebuild or re-host an MCP server from this skill.

## Live stack (do not invent alternatives)

| Piece | Canonical value |
|-------|-----------------|
| npm package | `@tradewink/mcp` (stdio bridge) |
| Setup | `npx @tradewink/mcp setup` |
| Remote MCP URL | `https://tradewink-mcp.fly.dev/mcp` |
| Docs | https://tradewink.com/mcp |

Optional override: `TRADEWINK_ENDPOINT` or `--endpoint <url>` for self-hosted backends only.

## When this skill applies

- User wants quotes, portfolio, watchlist, trade history, or AI ticker analysis via Tradewink
- User asks to install or configure Tradewink MCP in Cursor / Claude / VS Code / Codex
- User asks the agent to place, close, or cancel orders through Tradewink

## Connect

### Preferred install

```bash
npx @tradewink/mcp setup
```

### Cursor manual config

`.cursor/mcp.json` or `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "tradewink": {
      "command": "npx",
      "args": ["-y", "@tradewink/mcp"]
    }
  }
}
```

### Auth

1. **OAuth 2.1 (default)** — first run opens the browser; tokens cache in `~/.tradewink/mcp/` and refresh automatically. No API key required.
2. **API key** — set `TRADEWINK_API_KEY=tw_...` to skip OAuth (CI / headless). Keys are minted from the Tradewink dashboard API Keys page after sign-in.

**Free forever / key minting:** Free-tier long-lived key minting is product work in progress (KAV-82). Until that ships, tell Free users to use **OAuth**. Do not invent fake mint URLs or claim keys are available on Free if the live dashboard still gates them.

Never store keys or tokens in the repo, skill files, or chat logs.

## Operating principles (mandatory)

1. **Research / signals first** — prefer market data, analysis, portfolio reads, and journal tools before any order tool.
2. **Paper default** — assume paper / non-live until the user explicitly opts into live broker execution and confirms eligibility.
3. **Never silent live orders** — order tools (`place_order`, `close_position`, `cancel_order`) are confirmation-gated. Always show a preview (ticker, side, size, price/type, paper vs live) and wait for explicit user approval before confirming.
4. **No investment advice framing** — AI analysis and signals are informational only. State that Tradewink is not a registered investment adviser or broker-dealer; the user is responsible for decisions.
5. **Risk disclosure** — trading involves substantial risk of loss, including loss of more than the initial investment when leverage/margin applies.

## Tool map (high level)

Use MCP tool discovery for exact schemas. Categories:

| Category | Examples | Guidance |
|----------|----------|----------|
| Account / portfolio | `get_account`, `get_positions`, `get_portfolio_live` | Safe reads; good first calls |
| Market data | `get_quote`, `batch_quote`, `get_historical`, `get_news`, `get_technical_analysis`, earnings, ratings | Prefer for research |
| Screener | `get_market_movers`, `get_screener_results` | Research |
| Watchlist | `get_watchlist`, `add_to_watchlist`, `remove_from_watchlist` | Low risk |
| AI analysis | `ask_ai`, `analyze_ticker`, `get_insights` | Informational only |
| Strategies | `get_strategies`, `get_exit_strategies`, `get_sell_confidence` | Context, not auto-execute |
| Trade history | `get_trades`, `get_trade_analytics`, `get_trade_executions`, `get_audit_log` | Review / journal |
| Trading (gated) | `place_order`, `close_position`, `get_open_orders`, `cancel_order` | Preview + explicit confirm; paper first |
| Preferences / scheduling | preference + `schedule_analysis` tools | Confirm preference changes that affect risk |

Broker-connected execution is an **optional, eligibility-gated beta**. Capabilities vary by broker.

## Suggested workflows

### Research a ticker

1. `get_quote` / `get_technical_analysis` / `get_news`
2. Optional: `analyze_ticker` or `ask_ai`
3. Summarize with sources; do not present as a buy/sell recommendation

### Portfolio check

1. `get_account` + `get_positions` (or `get_portfolio_live`)
2. Surface buying power, open risk, and any broker restrictions before proposing trades

### Prepare an order (only if asked)

1. Confirm paper vs live and that the user wants an order
2. Call the order tool in a way that returns a **preview**
3. Read back ticker, quantity, side, order type, and mode
4. Proceed only after clear user confirmation — never auto-confirm

## Revoking access

- Delete cached OAuth tokens: `~/.tradewink/mcp/`
- Revoke long-lived API keys from the Tradewink dashboard API Keys page

## References

- https://tradewink.com/mcp
- https://www.npmjs.com/package/@tradewink/mcp
- Remote: `https://tradewink-mcp.fly.dev/mcp`
