---
name: opentelemetry-tracing
description: Use when instrumenting services with OpenTelemetry — spans, context, sampling, conventions
---

# OpenTelemetry Tracing

## When to Use
- Debugging latency or errors that cross service boundaries
- Replacing vendor-specific APM SDKs with a portable standard
- Building distributed systems where logs and metrics alone cannot explain behaviour
- Correlating traces with logs and metrics for full-context investigations
- Instrumenting LLM and agent workflows for per-step visibility
- Meeting observability requirements for SRE or compliance

## When NOT to Use
- Single-process toy apps where a stack trace and log line explain everything
- Highly sensitive pipelines where any additional data egress is forbidden — unless you self-host collectors
- Environments without collector infrastructure and no appetite to run one

## Core Principles
1. **Context propagation is sacred:** a trace that breaks across a boundary is almost useless.
2. **Semantic conventions first:** use standard attribute names so tools can understand your data.
3. **Sample intentionally:** head-based for cost, tail-based for completeness; never sample away errors.
4. **Instrument once at boundaries:** HTTP, DB, queue, gRPC — let libraries handle the rest.
5. **Spans describe work, not events:** logs for events, metrics for trends, spans for operations.
6. **Collector, not direct exporters:** apps talk to the OTel Collector, which handles routing.
7. **Cardinality control:** high-cardinality attributes (user ids) belong in logs, not span attributes.

## Step-by-Step Execution
1. Deploy an OpenTelemetry Collector (agent on each host or node, and a central gateway).
2. Install the OpenTelemetry SDK for each language; configure resource attributes (service name, version, env).
3. Enable auto-instrumentation for HTTP, DB clients, queue clients, and gRPC.
4. Set the OTLP exporter pointing at the collector; use gRPC or HTTP with compression.
5. Configure context propagation: W3C Trace Context on HTTP, and equivalent in message headers for queues.
6. Add custom spans for domain operations (`charge.payment`, `extract.invoice`) with a small set of attributes.
7. Apply semantic conventions for HTTP, DB, messaging, FaaS, and GenAI attributes.
8. Choose sampling: head-based parent-based sampler with a fixed ratio, or tail-based at the collector for error-preserving sampling.
9. Wire trace IDs into structured logs for cross-linking.
10. Validate end-to-end: a synthetic request should produce one connected trace across every hop.

## Key Patterns / Examples

```typescript
// Node SDK bootstrap
import { NodeSDK } from "@opentelemetry/sdk-node";
import { OTLPTraceExporter } from "@opentelemetry/exporter-trace-otlp-grpc";
import { getNodeAutoInstrumentations } from "@opentelemetry/auto-instrumentations-node";
import { Resource } from "@opentelemetry/resources";
import { SemanticResourceAttributes as SRA } from "@opentelemetry/semantic-conventions";

new NodeSDK({
  resource: new Resource({
    [SRA.SERVICE_NAME]: "payments-api",
    [SRA.SERVICE_VERSION]: process.env.GIT_SHA,
    [SRA.DEPLOYMENT_ENVIRONMENT]: process.env.NODE_ENV,
  }),
  traceExporter: new OTLPTraceExporter({ url: "http://otel-collector:4317" }),
  instrumentations: [getNodeAutoInstrumentations()],
}).start();

// Custom span in a service method
import { trace, SpanStatusCode } from "@opentelemetry/api";
const tracer = trace.getTracer("payments");

async function charge(input: ChargeInput) {
  return tracer.startActiveSpan("payments.charge", async span => {
    span.setAttribute("payment.currency", input.currency);
    span.setAttribute("payment.amount_cents", input.amount);
    try {
      const result = await gateway.charge(input);
      span.setAttribute("payment.gateway.id", result.id);
      return result;
    } catch (err) {
      span.recordException(err as Error);
      span.setStatus({ code: SpanStatusCode.ERROR, message: (err as Error).message });
      throw err;
    } finally {
      span.end();
    }
  });
}
```

```yaml
# Collector pipeline (snippet)
receivers:
  otlp:
    protocols: { grpc: {}, http: {} }
processors:
  batch: {}
  tail_sampling:
    decision_wait: 5s
    policies:
      - name: errors
        type: status_code
        status_code: { status_codes: [ERROR] }
      - name: slow
        type: latency
        latency: { threshold_ms: 500 }
      - name: probabilistic
        type: probabilistic
        probabilistic: { sampling_percentage: 10 }
exporters:
  otlp/tempo: { endpoint: tempo:4317 }
service:
  pipelines:
    traces: { receivers: [otlp], processors: [batch, tail_sampling], exporters: [otlp/tempo] }
```

## Anti-Patterns

**Bad:**
```typescript
span.setAttribute("user.id", user.id);  // high cardinality, billions of series
```

**Good:**
```typescript
span.setAttribute("user.tier", user.tier);
log.info("request.start", { traceId, userId: user.id });
```

**Bad:** Each service uses its own span and trace ID; traces fragment at every boundary.
**Good:** W3C Trace Context header propagated everywhere; one trace ID across all hops.

## Checklist
- [ ] OTel Collector deployed and reachable
- [ ] Service name, version, environment set as resource attributes
- [ ] Auto-instrumentation enabled for HTTP, DB, queue, gRPC
- [ ] OTLP exporter to collector configured
- [ ] W3C Trace Context propagation across all boundaries
- [ ] Custom spans for key business operations
- [ ] Semantic conventions applied for HTTP/DB/messaging
- [ ] Sampling strategy (head or tail) documented
- [ ] Trace ID injected into structured logs
- [ ] High-cardinality attributes kept out of spans
- [ ] Error spans always sampled
- [ ] End-to-end synthetic trace verified

## Common Pitfalls
- **Broken context across async boundaries** — manual instrumentation without context propagation.
- **Sampling errors away** — head-based sampling drops the slow or failing trace you needed.
- **Attribute cardinality explosion** — user id, request id, SQL with literals cause storage blowup.
- **Instrumentation version skew** — SDK versions differ across services, causing incompatible spans.
- **Direct exporters** — bypassing the collector makes scaling and routing harder.
- **Untraced queues** — traces end at the enqueue and restart at the consumer; propagate via headers.

## Further Reading
- OpenTelemetry specification and documentation — authoritative source
- Semantic Conventions repository — attribute names for HTTP, DB, messaging, GenAI
- "Distributed Tracing in Practice" (Parker et al.) — concepts and patterns
- Honeycomb "Observability Engineering" book — practical tracing-first investigation
- Grafana Tempo, Jaeger, and Honeycomb documentation — backend-specific reference
