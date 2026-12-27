# Observability & Monitoring

> **Version:** 1.0.0 | **Updated:** 2026-04-06 | **Category:** Reliability Engineering

## When to Activate

- Adding or upgrading frontend or full-stack error tracking with Sentry
- Designing structured logging, redaction, context propagation, or release tagging
- Measuring real-user performance, Core Web Vitals, or route-level latency in production
- Wiring OpenTelemetry instrumentation, exporters, or collector-based telemetry pipelines
- Building alert rules for regressions, error spikes, or degraded user experience
- Creating frontend health dashboards for releases, routes, devices, and environments
- Working on SKOUTEX, ExtraNinety, SuperNinety, DIAN, SerenaTech, or Piscilimp

## Core Rules (always enforce)

1. **Treat observability as part of the feature, not a post-launch patch.** Ship error tracking, performance instrumentation, and ownership tags with the feature itself.
2. **Capture the right core signals.** Frontends need errors, traces/spans, field performance, and structured logs/breadcrumbs that can be correlated by release, route, and user journey.
3. **Sentry setup must be explicit.** Set `dsn`, `environment`, `release`, sampling, privacy filters, and trace propagation targets deliberately. Do not rely on default production behavior. ([Sentry Options](https://docs.sentry.io/platforms/javascript/configuration/environments/), [Sentry Data Collected](https://docs.sentry.io/platforms/javascript/guides/react/data-management/data-collected))
4. **Correlate frontend and backend telemetry.** Preserve trace context across API calls and align release/environment naming across services. ([Sentry Trace Propagation](https://docs.sentry.io/platforms/javascript/guides/nuxt/tracing/trace-propagation/))
5. **Logs must be structured and redacted.** Record event name, severity, route, release, trace/request IDs, and safe context. Never log raw secrets, tokens, passwords, or full user payloads.
6. **Measure real users in the field.** Use Core Web Vitals and page-level telemetry from production traffic, then evaluate p75 by route and device class. Lab-only results are not enough. ([web.dev Web Vitals](https://web.dev/articles/vitals?hl=en))
7. **Use low-friction browser transports.** Prefer `navigator.sendBeacon()` or `fetch(..., { keepalive: true })` for telemetry flushes during unload/visibility changes. ([MDN sendBeacon](https://developer.mozilla.org/en-US/docs/Web/API/Navigator/sendBeacon))
8. **Use OpenTelemetry as the neutral pipeline layer when you need portability.** Export through an OTel Collector in production. For browser apps, be selective because client instrumentation is still experimental. ([OpenTelemetry JS](https://opentelemetry.io/docs/languages/js/), [OpenTelemetry Browser](https://opentelemetry.io/docs/languages/js/getting-started/browser/), [OpenTelemetry Exporters](https://opentelemetry.io/docs/languages/js/exporters/))
9. **Alert on user impact, not raw noise.** Prioritize regressions, sustained error-rate spikes, broken release rollouts, and poor field performance over every individual exception. ([Sentry Alerts API](https://docs.sentry.io/api/alerts/))
10. **Dashboards must answer operational questions fast.** Show release health, top failing routes, p75 Web Vitals, top API failures, and error trends by environment/device. ([Sentry Dashboards API](https://docs.sentry.io/api/dashboards/))

## Signal Map

| Signal | Use for | Primary tooling |
|---|---|---|
| Errors | uncaught exceptions, handled failures, regression tracking | Sentry |
| Traces | page loads, navigations, API waterfalls, backend correlation | Sentry tracing, OpenTelemetry |
| Field performance | LCP, INP, CLS, TTFB, route latency | web-vitals, browser Performance APIs |
| Logs/breadcrumbs | local context, user steps, safe debugging details | structured logger, Sentry breadcrumbs |
| Alerts/dashboards | regressions, rollout health, team response | Sentry alerts, dashboards, internal BI/RUM |

## Anti-Patterns (never do)

- Shipping features with no release tag or environment tag
- Logging raw request bodies, auth tokens, or full user objects
- Capturing every trace, replay, and debug log at 100% in production
- Treating console spam as a logging strategy
- Using lab performance scores as a substitute for field telemetry
- Alerting on every single error without ownership or severity rules
- Building dashboards that cannot be sliced by release, route, device, or environment
- Sending browser telemetry to ad-blocked endpoints without a tunnel/fallback plan
- Turning on browser OpenTelemetry everywhere without considering CSP, CORS, or payload cost

## File Map

| What | File | Use for |
|---|---|---|
| Sentry bootstrap | `templates/sentry-bootstrap.ts` | Browser init, tracing, replay, scrubbing, release tags |
| Structured logging | `templates/structured-logging.ts` | Safe event logger, redaction, correlation, breadcrumbs |
| Web Vitals RUM | `templates/web-vitals-monitoring.ts` | LCP/INP/CLS collection, batching, field transport |
| OTel wiring | `templates/otel-instrumentation.ts` | Collector-first traces/metrics pipeline, browser caveats |
| Alerts and dashboards | `templates/alerts-and-dashboards.ts` | Alert taxonomy and frontend health dashboard definitions |
| Sources | `references/sources.md` | Official Sentry, OpenTelemetry, web.dev, and MDN references |
| Full example | `examples/frontend-observability-shell.tsx` | End-to-end route, errors, vitals, and dashboard-friendly telemetry |

## Quality Gate

Before shipping any observability change:

- [ ] Errors include `environment`, `release`, and ownership tags
- [ ] Sampling is deliberate for traces, replays, and noisy logs
- [ ] Sensitive data is scrubbed before export
- [ ] Frontend traces propagate to backend services where needed
- [ ] Field performance is collected for real users, not just lab tooling
- [ ] Telemetry flush paths use browser-safe delivery (`sendBeacon`/`keepalive`)
- [ ] Alerts target user-facing regressions and have clear responders
- [ ] Dashboards can slice by release, route, environment, and device
- [ ] Browser OTel use is justified and collector/export settings are secure
- [ ] Example output matches the instrumentation path teams are expected to copy

## Authoritative Sources

| Topic | Source |
|---|---|
| Sentry JavaScript options | [Sentry Options](https://docs.sentry.io/platforms/javascript/configuration/environments/) |
| Sentry data/privacy defaults | [Sentry Data Collected](https://docs.sentry.io/platforms/javascript/guides/react/data-management/data-collected) |
| Sentry trace propagation | [Sentry Trace Propagation](https://docs.sentry.io/platforms/javascript/guides/nuxt/tracing/trace-propagation/) |
| Sentry alerts | [Sentry Alerts API](https://docs.sentry.io/api/alerts/) |
| Sentry dashboards | [Sentry Dashboards API](https://docs.sentry.io/api/dashboards/) |
| Web Vitals guidance | [web.dev Web Vitals](https://web.dev/articles/vitals?hl=en) |
| Performance telemetry API | [MDN PerformanceObserver](https://developer.mozilla.org/en-US/docs/Web/API/PerformanceObserver) |
| Browser telemetry flush | [MDN Navigator.sendBeacon()](https://developer.mozilla.org/en-US/docs/Web/API/Navigator/sendBeacon) |
| OpenTelemetry JS | [OpenTelemetry JavaScript](https://opentelemetry.io/docs/languages/js/) |
| OpenTelemetry browser instrumentation | [OpenTelemetry Browser](https://opentelemetry.io/docs/languages/js/getting-started/browser/) |

See `references/sources.md` for expanded notes and rollout guidance.
