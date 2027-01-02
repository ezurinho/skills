---
name: production-readiness-checklist
description: Use before any service, API, or app goes to production to ensure monitoring, rollback, and incident readiness
---

# Production Readiness Checklist

## When to Use
- Launching a new service, API, or customer-facing application
- Migrating a prototype to a paying-customer environment
- Introducing a new critical dependency (DB, queue, third-party API)
- Any deploy that could wake you up at 3am if it fails

## When NOT to Use
- Internal tools with zero customer impact
- Throwaway scripts or spikes
- Staging-only environments (though a subset still applies)

## Core Principles
1. You cannot fix what you cannot see — observability before features.
2. Every production change must be reversible within 5 minutes.
3. Assume failure; design for graceful degradation, not perfection.
4. Runbooks exist so a tired engineer can recover a service at 3am.
5. The cost of downtime compounds — a 1-hour outage on launch day can kill a product.

## Step-by-Step Execution
1. **Observability**: Structured logs (JSON), metrics (RED: Rate/Errors/Duration), distributed traces.
2. **Error tracking**: Sentry/Rollbar/Bugsnag wired to both backend and frontend, with source maps.
3. **Alerting**: Page on symptoms (error rate > 1%, p99 latency > 2s), not causes. Route to on-call.
4. **Uptime monitoring**: External synthetic checks from at least 2 regions (UptimeRobot, Better Stack).
5. **Backups**: Automated daily DB backups, tested restore in last 30 days. Untested backups don't exist.
6. **Rollback plan**: Feature flags or blue/green deploy. Document the exact rollback command.
7. **Load test**: Run at 2x expected peak. Fix bottlenecks before launch, not during.
8. **Security scan**: Snyk/Dependabot, OWASP ZAP, TLS config (ssllabs.com grade A+), secrets scan.
9. **Smoke tests**: Post-deploy health checks that exercise critical paths (login, payment, core feature).
10. **Status page**: Public (statuspage.io, Instatus) with auto-incident creation from monitoring.
11. **Runbooks**: One per alert. Include: symptoms, likely cause, diagnosis commands, fix, escalation.
12. **On-call rotation**: PagerDuty/Opsgenie. Even a solo founder needs a documented escalation path.

## Anti-Patterns
- Deploying on Friday at 5pm without a rollback tested
- Logging to stdout only on an ephemeral container (logs lost on crash)
- Alerting on CPU rather than user-visible symptoms (alarm fatigue)
- "We'll add monitoring after launch" — you won't, and you'll regret it
- Treating backups as done once configured — without restore tests they're theatre

## Examples

### Structured logging (TypeScript with pino)
```ts
import pino from "pino";

export const logger = pino({
  level: process.env.LOG_LEVEL ?? "info",
  redact: ["req.headers.authorization", "*.password", "*.token"],
  formatters: { level: (label) => ({ level: label }) },
  timestamp: pino.stdTimeFunctions.isoTime,
});

// Usage — always include correlation IDs
logger.info({ userId, requestId, route: "/api/checkout" }, "checkout started");
```

### RED metrics middleware (Express + prom-client)
```ts
import client from "prom-client";
import type { Request, Response, NextFunction } from "express";

const httpDuration = new client.Histogram({
  name: "http_request_duration_seconds",
  help: "HTTP latency",
  labelNames: ["method", "route", "status"],
  buckets: [0.05, 0.1, 0.25, 0.5, 1, 2, 5],
});

export function metricsMiddleware(req: Request, res: Response, next: NextFunction) {
  const end = httpDuration.startTimer();
  res.on("finish", () => {
    end({ method: req.method, route: req.route?.path ?? "unknown", status: res.statusCode });
  });
  next();
}
```

### Smoke test (runs post-deploy, fails the deploy on error)
```ts
// scripts/smoke.ts
const BASE = process.env.SMOKE_BASE_URL!;
const checks = [
  { name: "health", url: `${BASE}/healthz`, expect: 200 },
  { name: "login page", url: `${BASE}/login`, expect: 200 },
  { name: "api ready", url: `${BASE}/api/ready`, expect: 200 },
];

for (const c of checks) {
  const res = await fetch(c.url);
  if (res.status !== c.expect) {
    console.error(`SMOKE FAIL: ${c.name} -> ${res.status}`);
    process.exit(1);
  }
}
console.log("smoke OK");
```

## Architecture Guidance
- **Liveness vs Readiness**: `/healthz` checks process is up; `/ready` checks dependencies (DB, Redis). Load balancer should use readiness.
- **Graceful shutdown**: Drain connections on SIGTERM, stop accepting new requests, finish in-flight, then exit. K8s and most PaaS expect this.
- **Feature flags**: LaunchDarkly, Unleash, or a simple DB table. Every risky change should be flag-gated.
- **Separate environments**: dev → staging → production. Staging must mirror prod configuration, not just code.

## Performance Considerations
- Establish a p99 latency budget per endpoint (e.g., 500ms for reads, 1s for writes).
- Alert when you burn 50% of your error budget in < 10% of the window.
- Cold-start latency matters for serverless — use provisioned concurrency if customer-facing.
- Load test with realistic data volume (not just 10 rows).

## Always Research Latest Information
Per Rule 17, before applying this skill verify current best practices, pricing, and APIs for:
- Observability tooling (Sentry, Datadog, Grafana Cloud, Better Stack) — pricing and free tiers change frequently.
- Cloud provider health-check semantics (AWS ALB, GCP LB, Fly.io, Railway).
- OWASP Top 10 — updated periodically.
- Latest PagerDuty/Opsgenie/Incident.io feature parity.

## References
- Google SRE Book — https://sre.google/books/
- Will Larson, "An Elegant Puzzle" — on-call and incident response chapters
- Related skills: `launch-readiness`, `developer-experience-dx`, `technical-debt-management`
