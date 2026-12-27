---
name: risk-management
description: Position sizing, drawdown control, and correlation management for crypto trading. Use when designing trade execution, sizing logic, portfolio allocation, or risk gates.
---

# Risk Management

## Position sizing

- **Risk per trade** — fixed fraction of equity at risk (e.g. 0.5–2%), defined by stop distance: `size = (equity * risk%) / (entry - stop)`.
- **Volatility scaling** — size inversely to ATR / realized vol so each position contributes similar risk.
- **Never** size by gut or fixed notional in a volatile market.

## Drawdown gates

- Hard max-drawdown limit → halt new entries when breached (e.g. -20% peak-to-trough).
- Daily loss limit → stop trading for the day after N% loss.
- Reduce size after consecutive losses; restore gradually.

## Correlation

- Crypto alts are highly correlated to BTC. Treat correlated positions as one aggregate exposure.
- Cap total directional exposure across correlated pairs, not per-symbol.
- Watch funding/liquidation cascades — correlations spike to 1 in crashes.

## Leverage

- Futures: account for liquidation price, funding cost, and that liquidation ≠ stop (slippage + fees).
- Lower leverage in high-vol regimes.

Use alongside [[backtesting-discipline]] (drawdown metrics) and [[market-microstructure]] (liquidation/funding signals).
