---
name: market-microstructure
description: Order flow, open interest, funding, liquidations, and CVD analysis for crypto markets. Use when working with order_flow_agent, smart-money signals, or microstructure-derived context.
---

# Market Microstructure

## Signals and meaning

- **Order flow / CVD** (cumulative volume delta) — net aggressive buying vs selling. Divergence between price and CVD flags absorption / exhaustion.
- **Open Interest (OI)** — rising OI + rising price = new longs (trend); rising OI + falling price = new shorts; falling OI = position closing. OI + price combos define conviction.
- **Funding rate** — perp funding: positive = longs pay shorts (crowded long). Extreme funding → squeeze risk.
- **Liquidations** — clusters mark forced flow; liquidation cascades cause sharp wicks and correlation spikes.
- **Liquidity / order book** — resting bids/asks, spoofing, thin books amplify slippage. See [[crypto-liquidity-flow]].

## Use in analysis

- Confirm directional bias with OI + CVD, not price alone.
- Flag squeeze setups when funding is extreme and OI is stacked one-sided.
- Size and stops must respect liquidity depth — see [[risk-management]].
