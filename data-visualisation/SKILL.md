# Data Visualisation

> **Version:** 1.0.0 | **Updated:** 2026-04-02 | **Category:** Frontend Data

## When to Activate

- Building charts, graphs, or data visualisations of any kind
- Creating dashboards, analytics views, or KPI displays
- Implementing filterable/sortable data tables
- Displaying real-time or streaming data
- Working with D3.js, Recharts, Chart.js, or TanStack Table
- Building margin contribution views, funnel charts, or financial data displays
- Working on SKOUTEX, ExtraNinety, SuperNinety, DIAN, or SerenaTech

## Core Rules (always enforce)

1. **Right chart for the data.** Bar = comparison. Line = trend over time. Pie = parts of whole (max 5 slices). Scatter = correlation. Table = lookup. KPI card = single headline metric. Never force data into the wrong shape.
2. **Label everything.** Every axis, every legend, every tooltip. No chart should require guessing what values represent. Include units (%, $, ms).
3. **Accessible colours.** Never rely on colour alone to convey meaning. Use pattern fills, direct labels, or shape variation alongside colour. All colour pairs must pass 3:1 contrast against adjacent colours (WCAG 1.4.11).
4. **Responsive charts.** Always wrap in `ResponsiveContainer` (Recharts) or use viewBox (D3/SVG). Charts must work from 375px to 1440px+ without horizontal scroll.
5. **Loading states.** Show skeleton placeholders shaped like the chart while data loads. Never show an empty chart container.
6. **Empty states.** When data is genuinely empty, show a clear message + illustration -- not a blank chart.
7. **Tooltips on hover/tap.** Every data point must be inspectable. Tooltips show: label, value, unit, and optional comparison (vs. previous period).
8. **Consistent colour palette.** Use a fixed categorical palette (max 8 colours). Same colour = same category across all charts on a page.
9. **Number formatting.** Use `Intl.NumberFormat` for locale-aware formatting. Abbreviate large numbers (1.2M not 1,200,000). Show 0-2 decimal places max.
10. **Real-time data: buffer and batch.** Never re-render on every WebSocket message. Buffer incoming data and flush to chart at 30-60fps max using `requestAnimationFrame`.

## Library Decision Matrix

| Use Case | Library | Why |
|---|---|---|
| Standard React dashboards | **Recharts** | Composable, declarative, built on React + SVG |
| Complex custom viz, maps, force graphs | **D3.js** | Full control, data joins, any SVG/Canvas shape |
| Lightweight non-React charts | **Chart.js v4** | Canvas-based, small bundle, good perf for large datasets |
| High-frequency streaming (>10 updates/sec) | **Canvas/WebGL** (ECharts, uPlot) | SVG re-renders too slow at high frequency |
| Filterable/sortable data tables | **TanStack Table v8** | Headless, server-side pagination, virtual scroll |
| KPI cards, metric tiles | **Custom React components** | Simple enough to not need a library |

## Dashboard Layout Rules

### Grid structure
```
Row 1: KPI cards (3-6 across, auto-fill grid)
Row 2: Primary charts (2-column grid, largest/most important data)
Row 3: Secondary charts or data table (full-width or 2-column)
```

### CSS pattern
```css
.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 20rem), 1fr));
  gap: var(--space-fluid-md);
}
.chart-card { grid-column: span 1; }
.chart-card-wide { grid-column: span 2; }
.chart-card-full { grid-column: 1 / -1; }
```

### F-pattern placement
Users scan top-left to right, then down-left. Place the most critical metric in top-left, secondary metrics across the top row, primary chart below-left.

## Anti-Patterns (never do)

- Pie chart with >5 slices -- use horizontal bar instead
- 3D charts -- they distort perception. Always 2D
- Dual Y-axes without clear visual separation -- confuses readers
- Colour-only encoding -- must have secondary signal (pattern, label, shape)
- Animating data changes in tables -- update values in place, highlight delta
- Re-rendering entire chart on every WebSocket message -- buffer + batch
- Truncated Y-axis starting above zero on bar charts -- misrepresents proportions
- Missing axis labels or units
- Hardcoded chart dimensions -- always responsive

## File Map

| What | File | Use for |
|---|---|---|
| D3.js patterns | `templates/d3-patterns.tsx` | Data joins, scales, axes, transitions, React integration |
| Recharts patterns | `templates/recharts-patterns.tsx` | Composable charts, custom tooltips, responsive, theming |
| Chart.js patterns | `templates/chartjs-patterns.tsx` | Canvas charts, plugins, animation, performance |
| Dashboard layouts | `templates/dashboard-layouts.tsx` | KPI cards, grid patterns, chart containers |
| Real-time updates | `templates/realtime-charts.tsx` | WebSocket buffer, streaming, requestAnimationFrame |
| Data tables | `templates/data-tables.tsx` | TanStack Table, filter, sort, paginate, virtual scroll |
| Sources | `references/sources.md` | Official docs and browser support |
| Full example | `examples/analytics-dashboard.tsx` | Complete dashboard with KPIs, charts, table |

## Quality Gate

Before shipping any data visualisation:

- [ ] Correct chart type for the data relationship
- [ ] All axes labelled with units
- [ ] Tooltips on every data point
- [ ] Accessible colours (3:1 contrast, not colour-only)
- [ ] Responsive (works 375px to 1440px+)
- [ ] Loading skeleton shown during fetch
- [ ] Empty state handled with message
- [ ] Numbers formatted with `Intl.NumberFormat`
- [ ] Consistent categorical palette across page
- [ ] Real-time data buffered (not per-message re-render)
- [ ] Table has filter, sort, and pagination
- [ ] Dark mode renders correctly

## Authoritative Sources

| Topic | Source |
|---|---|
| D3.js API (scales, axes, joins, transitions) | [d3js.org](https://d3js.org/) |
| D3 examples & notebooks | [observablehq.com/@d3](https://observablehq.com/@d3) |
| Recharts API & examples | [recharts.org](https://recharts.org/) |
| Chart.js v4 docs (perf, plugins, animation) | [chartjs.org/docs](https://www.chartjs.org/docs/latest/) |
| TanStack Table v8 (filter, sort, paginate) | [tanstack.com/table/v8](https://tanstack.com/table/v8) |
| WCAG 1.4.11 Non-text Contrast | [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/#non-text-contrast) |
| Intl.NumberFormat | [MDN](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/NumberFormat) |
| Dashboard layout patterns (PatternFly) | [patternfly.org/patterns/dashboard](https://www.patternfly.org/patterns/dashboard/design-guidelines/) |

See `references/sources.md` for expanded notes.
