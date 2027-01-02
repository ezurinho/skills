---
name: add-dashboard-widget
description: Adds a new KPI metric card to the Granite overview dashboard and wires it through the mock metrics API. Use when extending Overview metrics, KPI cards, or dashboard widgets.
---

# Add dashboard widget

## Goal

Add one new overview metric end-to-end: JSON data → Express route field → Overview card.

## Steps

1. Read `server/data/metrics.json` and add fields:
   - `<metricName>` number value
   - `<metricName>Delta` percent change vs last week
2. Update the `Metrics` type in:
   - `server/src/routes/metrics.ts`
   - `client/src/lib/api.ts`
3. Add a `MetricCard` in `client/src/pages/OverviewPage.tsx`.
4. Choose label text that fits admin ops language.
5. Run `npm run build` from repo root and fix any type errors.

## Constraints

- Do not add chart libraries for a simple KPI.
- Reuse `MetricCard`; do not create a one-off card component unless necessary.
- Keep mock values realistic for a SaaS admin dashboard.
