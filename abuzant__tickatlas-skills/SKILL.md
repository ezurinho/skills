---
name: abuzant__tickatlas-skills
description: Call the TickAtlas market-data API to answer questions about forex, crypto, indices, metals, and commodities. Use for real-time bid/ask quotes and spreads, OHLC candles, 30+ technical indicators (RSI, MACD, ADX, Bollinger Bands, Stochastic, ATR, MFI, Ichimoku, moving averages), a one-call market-bias summary (bullish/bearish/neutral with confidence and key support/resistance), a currency-strength heatmap (strongest vs weakest of the 8 majors), an indicator screener (e.g. find pairs with RSI below 30), spread analytics by trading session, market session clock, and the economic calendar (high/medium/low-impact events). Trigger whenever the user asks for live prices, quotes, charts, indicators, oversold/overbought conditions, currency strength, what the market is doing, trading-cost/spread comparisons, or upcoming economic events for any tradable instrument. Requires a TickAtlas API key in the TICKATLAS_API_KEY environment variable.
---

# TickAtlas market data

This skill lets you call the **TickAtlas** API (`https://tickatlas.com/v1`) to get
live and historical market data for forex, crypto, indices, metals, and
commodities, plus technical analytics. Use it whenever a user asks about prices,
indicators, currency strength, market bias, spreads, or the economic calendar.

## Authentication

Every request needs an API key sent as the `X-API-Key` header. **The key is
always read from the `TICKATLAS_API_KEY` environment variable** — never hardcode
it, never print it, never write it to a file.

- Get a key at <https://tickatlas.com> (account → API keys). Keys look like
  `tk_...`.
- Set it once in the environment that runs the tools/CLI:
  `export TICKATLAS_API_KEY=tk_xxxxxxxx`.
- If a call fails with `MISSING_API_KEY` or `INVALID_API_KEY`, the key is unset or
  wrong. Tell the user to set `TICKATLAS_API_KEY`; do not ask them to paste the key
  into the chat.
- Optional: `TICKATLAS_BASE_URL` overrides the base URL (for staging/self-hosted).

You can confirm the key works by calling the **account** endpoint
(`get_account` / `account`), which returns the plan and remaining daily quota.

## How to call it

There are two interchangeable paths. Pick whichever your environment exposes.

### 1) MCP tools (Claude Desktop/Code, Cursor, any MCP client)

When the TickAtlas MCP server is configured, the endpoints appear as tools named
`get_quote`, `get_quotes`, `get_ohlc`, `get_ticks`, `get_indicator`,
`get_indicators`, `list_indicators`, `get_indicator_history`, `get_multi`,
`screen`, `get_summary`, `get_spread`, `compare_spread`, `get_sessions`,
`get_heatmap`, `get_calendar`, `get_symbols`, `get_symbol`, `get_account`,
`get_layout`, `get_health`. Call them directly with typed arguments, e.g. `get_indicator(symbol="EURUSD", indicator="RSI_14", timeframe="H1")`.

### 2) The zero-dependency CLI (any shell-capable agent)

`scripts/tickatlas_cli.py` needs only the Python standard library and prints JSON
to stdout (non-zero exit + clean message on error). It reads `TICKATLAS_API_KEY`
from the environment. Examples:

```bash
python scripts/tickatlas_cli.py quote EURUSD
python scripts/tickatlas_cli.py summary EURUSD H1
python scripts/tickatlas_cli.py indicator EURUSD RSI_14 H1
python scripts/tickatlas_cli.py screener RSI_14 --max-val 30 --timeframe H1
python scripts/tickatlas_cli.py heatmap --type strength --timeframe H4
python scripts/tickatlas_cli.py calendar --next-hours 24 --impact high
python scripts/tickatlas_cli.py --help          # works without a key
```

Both paths hit the same API and return the same `data` (the success envelope
`{"success": true, "data": ...}` is unwrapped for you).

## Endpoint catalogue (21 endpoints)

All paths are relative to `https://tickatlas.com/v1`. The MCP tool name and CLI
subcommand are shown for each.

### Symbols & metadata

| What | Endpoint | MCP tool | CLI |
|------|----------|----------|-----|
| List/search instruments (paginated) | `GET /symbols` | `get_symbols` | `symbols` |
| One symbol's contract spec | `GET /symbols/{symbol}` | `get_symbol` | `symbol` |

Use these to discover instruments or resolve a name to a symbol before other
calls. Categories: `forex`, `metals`, `commodities`, `indices`, `crypto`,
`stocks`.

### Quotes

| What | Endpoint | MCP tool | CLI |
|------|----------|----------|-----|
| One real-time quote | `GET /quote` | `get_quote` | `quote` |
| Batch quotes (1..100) | `POST /quotes` | `get_quotes` | `quotes` |

Use `get_quote` for "current price/spread of X"; `get_quotes` for a basket. A
quote has `bid`, `ask`, `spread` (points), `spread_pips`, `timestamp`.

### OHLC & ticks

| What | Endpoint | MCP tool | CLI |
|------|----------|----------|-----|
| OHLC candles | `GET /ohlc` | `get_ohlc` | `ohlc` |
| Raw ticks (pro/enterprise; window <= 1h) | `GET /ticks` | `get_ticks` | `ticks` |

Use OHLC for charting/trend; ticks for microstructure (requires from/to within
one hour).

### Indicators

| What | Endpoint | MCP tool | CLI |
|------|----------|----------|-----|
| One indicator value | `GET /indicator` | `get_indicator` | `indicator` |
| All indicators for a symbol | `GET /indicators` | `get_indicators` | `indicators` |
| The 42-indicator catalogue | `GET /indicators/list` | `list_indicators` | `list-indicators` |
| One indicator's history (starter+) | `GET /indicator/history` | `get_indicator_history` | `indicator-history` |
| Many indicators x many symbols | `GET /multi` | `get_multi` | `multi` |
| Screen symbols by an indicator | `GET /screener` | `screen` | `screener` |

Indicator ids are **case-sensitive** (see catalogue below). Use `get_indicator`
for one value, `get_indicators` for a full snapshot, `get_multi` for a
cross-section, and `screen` to find symbols matching a threshold.

### Analytics

| What | Endpoint | MCP tool | CLI |
|------|----------|----------|-----|
| Market-bias summary | `GET /summary` | `get_summary` | `summary` |
| Spread statistics | `GET /spread` | `get_spread` | `spread` |
| Compare spreads across symbols | `GET /spread/compare` | `compare_spread` | `compare-spread` |
| Market session clock | `GET /sessions` | `get_sessions` | `sessions` |
| Currency-strength / correlation heatmap | `GET /heatmap` | `get_heatmap` | `heatmap` |
| Economic calendar | `GET /calendar` | `get_calendar` | `calendar` |

`get_summary` is the fastest "what's the read on X?". `get_heatmap` answers
"which currencies are strong/weak?". `get_calendar` answers "what's coming this
week / next 24h?".

### Account (read-only)

| What | Endpoint | MCP tool | CLI |
|------|----------|----------|-----|
| Account identity & quota | `GET /monitor/account` | `get_account` | `account` |
| Saved dashboard layout (read) | `GET /monitor/layout` | `get_layout` | `layout` |
| Infra health probe | `GET /health` | `get_health` | `health` |

> The API's only **write** endpoint, `PUT /monitor/layout`, is intentionally
> **not** exposed by this skill or the MCP server (read-only by design).
>
> `GET /health` is an infra probe served at the host **origin** (e.g.
> `https://tickatlas.com/health`), **not** under `/v1`, needs **no key**, and is
> **not** wrapped in the `{success, data}` envelope — the body is returned
> verbatim. (`/status` and `/ready` are sibling probes.)

## Enums & constants

- **Timeframes** (indicator/indicators/summary/ohlc/multi/history/screener):
  `M1, M5, M15, M30, H1, H4, D1` — default `H1`.
- **Heatmap timeframes**: `H1, H4, D1, W1` — default `H4`.
- **Spread periods**: `1h, 24h, 7d, 30d` — default `24h`.
- **Calendar impact**: `high, medium, low`.
- **Heatmap type**: `strength` (default), `correlation`.
- **Summary bias**: `bullish, bearish, neutral`; **bias_strength**: `normal, strong`.

### Indicator catalogue (42, case-sensitive)

- **Trend (23):** `SMA_10` `SMA_20` `SMA_50` `SMA_100` `SMA_200` `EMA_10`
  `EMA_20` `EMA_50` `MACD_main` `MACD_signal` `MACD_hist` `ADX` `ADX_plusDI`
  `ADX_minusDI` `Ichimoku_tenkan` `Ichimoku_kijun` `Ichimoku_senkou_a`
  `Alligator_jaw` `Alligator_teeth` `Alligator_lips` `SAR` `TEMA_20` `DEMA_20`
- **Oscillator (8):** `RSI_14` `Stochastic_K` `Stochastic_D` `CCI_14` `CCI_20`
  `WilliamsR_14` `Momentum_14` `DeMarker_14`
- **Volatility (7):** `BB_upper` `BB_middle` `BB_lower` `BB_width` `ATR_14`
  `ATR_7` `StdDev_20`
- **Volume (4):** `OBV` `MFI_14` `AD` `Volumes`

Gotchas: it is `SAR` (not `Parabolic_SAR`), `Volumes` (not `Tick_Volume`),
`WilliamsR_14` (no underscore before `R`), `ADX_plusDI`/`ADX_minusDI`. There is no
`RSI_9` or `EMA_200`; `EMA` stops at `EMA_50`, `SMA` goes to `SMA_200`. When
unsure, call `list_indicators` first.

## Interpreting responses

- **Market-bias summary (`get_summary`)** — read `bias`
  (`bullish`/`bearish`/`neutral`) together with `confidence` (0..1) and
  `bias_strength` (`normal`/`strong`). High confidence + `strong` = strong
  conviction; low confidence or `neutral` = sit on your hands. Use `key_levels`
  (`support`/`resistance`) for entries/exits and `bullish_signals` /
  `bearish_signals` to explain *why*. The `summary` field is a ready-made sentence
  and `recommendations` are suggested actions.
- **RSI (`RSI_14`)** — **< 30 = oversold** (possible bounce/buy interest),
  **> 70 = overbought** (possible pullback). ~50 is neutral. Always state the
  timeframe; D1 RSI is far more meaningful than M1.
- **MACD** — `MACD_hist` > 0 and rising favours bulls; < 0 and falling favours
  bears. A sign flip is a momentum shift.
- **ADX** — > 25 means a trending market (trend-following is viable); < 20 means
  range-bound (mean-reversion / fade the extremes).
- **Bollinger Bands** — price near `BB_upper` = stretched up, near `BB_lower` =
  stretched down; widening `BB_width` = rising volatility.
- **Currency-strength heatmap (`get_heatmap`)** — each of the 8 majors gets a
  `strength` 0..10. `strongest` and `weakest` are pre-computed. A classic setup is
  to **buy the strongest vs sell the weakest** (e.g. strongest=USD, weakest=JPY →
  look at USDJPY long). `range` is the spread between strongest and weakest.
- **Spread analytics (`get_spread`)** — compare `current.spread_pips` to
  `statistics.avg_spread`; spreads above average mean worse execution. `by_session`
  shows which session (asian/london/new_york) is cheapest to trade.
- **Economic calendar (`get_calendar`)** — `impact` is `high`/`medium`/`low`;
  high-impact events (NFP, CPI, rate decisions) move markets most. Timestamps are
  **naive UTC** (no `Z`/offset) — treat them as UTC. Compare `actual` vs
  `forecast` for the surprise.
- **Screener (`screen`)** — `results` is the matching list; each item has
  `symbol`, `value`, `bid`. `total_matches` is the count. For oversold scans set
  `max_val=30` on `RSI_14`; for strong trends set `min_val=25` on `ADX`.

## Errors & limits

- Responses are `{"success": true, "data": ...}` on success (already unwrapped by
  the tools/CLI) and `{"success": false, "error": {"code", "message", ...}}` on
  failure. Branch on `error.code`, e.g. `SYMBOL_NOT_FOUND`, `INVALID_TIMEFRAME`,
  `INDICATOR_NOT_FOUND`, `PLAN_UPGRADE_REQUIRED`, `RATE_LIMIT_EXCEEDED`.
- `PLAN_UPGRADE_REQUIRED` / `403` on `ticks`, `indicator-history`, or historical
  `multi` means the account's plan is too low — tell the user, don't retry.
- On `429` (rate limit), back off and retry; the tools/CLI already retry 429/5xx
  with jittered backoff. If you see `QUOTA_EXCEEDED`, the daily quota is spent
  (check `get_account`).
- Pick the right timeframe for the question (intraday → `M5`/`M15`/`H1`; swing →
  `H4`/`D1`). When uncertain, default to `H1`.
