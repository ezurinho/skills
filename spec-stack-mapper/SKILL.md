---
name: spec-stack-mapper
description: >
  Activates after a spec has been finalized and evaluated, to map it to the technical surfaces
  that need definition documents next. Triggers on: the spec-evaluator "ready for spec-stack-mapper"
  signal, or phrases like "what do I need to define next", "what stacks does this touch",
  "what should I document after the spec", "map the tech surfaces", "what areas need design docs".
  Use this skill to help the developer understand which technical domains (backend, data layer,
  infra, observability, etc.) require further definition work — and which ones don't apply.
  Always justify omissions. Never output a generic checklist; derive surfaces from the spec content.
---

# Spec Stack Mapper

Reads a finalized spec and produces a prioritized map of technical surfaces that need their
own definition documents. Each surface either gets a reason why it applies, or a reason why
it was excluded. Nothing is silently skipped.

---

## Technical Surface Taxonomy

The full list of possible surfaces. Each one is only included in the output if the spec
contains signals that justify it.

| Surface ID | Surface Name | What it covers |
|---|---|---|
| S1 | Backend service | Business logic, handlers, workers, APIs, job runners |
| S2 | Data layer | DB schema, indexes, partition strategies, migration plan |
| S3 | Infrastructure | Cloud resources, networking, IAM, storage, queues |
| S4 | Frontend / UI | Web or mobile interface, component tree, state model |
| S5 | API contract | REST/GraphQL/gRPC endpoints, request/response schemas, versioning |
| S6 | Observability | Logging strategy, metrics, alerts, tracing |
| S7 | CI/CD pipeline | Build, test, deploy, promotion stages |
| S8 | Security | Auth, authz, secrets management, data classification |
| S9 | Data pipeline | ETL/ELT, feature engineering, batch/stream processing |
| S10 | ML/model layer | Model serving, versioning, evaluation, drift detection |

---

## Signal-to-Surface Mapping Rules

Scan the spec for signals. Each signal pattern implies one or more surfaces.

| Signal pattern | Implies |
|---|---|
| S3 path, file storage, blob store | S3 (infra) + S9 (data pipeline) |
| DynamoDB / PostgreSQL / Redis / any DB mentioned | S2 (data layer) + S3 (infra) |
| Lambda / ECS / Kubernetes / container | S1 (backend) + S3 (infra) + S7 (CI/CD) |
| Queue / DLQ / Kafka / SQS / pub-sub | S1 (backend) + S3 (infra) + S6 (observability) |
| Auth / token / API key / IAM role | S8 (security) |
| REST / HTTP endpoint / GraphQL / gRPC | S5 (API contract) |
| User-facing / UI / frontend / form / dashboard | S4 (frontend) |
| Log / metric / alert / monitor / trace | S6 (observability) |
| Deploy / release / pipeline / container image | S7 (CI/CD) |
| Feature store / model / inference / embedding | S10 (ML/model layer) |
| ETL / batch job / ingestion / transform | S9 (data pipeline) |
| Retry / backoff / rate limit / throttle | S1 (backend) + S6 (observability) |
| Atomic / concurrency / locking | S2 (data layer) |
| Secret / credential / encryption | S8 (security) |
| Log and alert on failure (any invariant) | S6 (observability) |

Apply all matching rules. A surface is included if it matches at least one signal.

---

## Exclusion Rules

A surface is excluded only when:
1. No spec signal implies it, AND
2. The exclusion is explicitly justified.

Never silently omit a surface. If S4 (frontend) is excluded, say:
> "S4 — Frontend: excluded. Spec describes a backend ingestion pipeline with no
> user-facing interface mentioned."

This prevents the developer from wondering "wait, did it forget about the frontend?"

---

## Output Format

### Header

```
## Technical Surface Map

Based on spec: <spec name>
Surfaces identified: <count> active | <count> excluded
```

### Active Surfaces Table

```
| Priority | Surface | Why it applies | Suggested definition doc |
|---|---|---|---|
| 1 | <name> | <signal from spec> | <doc type> |
...
```

**Priority rules:**
- Priority 1: surfaces that are required for the system to exist at all (backend, data layer)
- Priority 2: surfaces that the system cannot safely run without (infra, security, observability)
- Priority 3: surfaces that support operations and evolution (CI/CD, API contract)
- Priority 4: surfaces that are important but can be deferred short-term (frontend, ML layer)

**Suggested definition doc types** (use these labels):
- `API contract doc` — endpoint definitions, request/response schemas
- `DB schema doc` — table/collection definitions, indexes, constraints
- `Infrastructure diagram + IaC spec` — cloud resources, networking, IAM
- `Service design doc` — handler logic, retry strategy, concurrency model
- `Observability runbook` — what to log, what to alert on, dashboards
- `Security design doc` — threat model, auth flows, secrets strategy
- `CI/CD pipeline spec` — stages, environments, deployment strategy
- `Data pipeline design` — sources, transforms, sinks, scheduling
- `ML system design doc` — model serving, versioning, evaluation plan
- `UI/component spec` — component tree, state model, UX flows

### Excluded Surfaces Table

```
| Surface | Reason excluded |
|---|---|
| <name> | <one sentence justification> |
```

### Suggested Next Step

End with a concrete action:

```
## Suggested order of work

Define these next, in priority order:
1. <Surface name> — <doc type> — blocks everything else
2. <Surface name> — <doc type>
...

Run spec-interrogator on each surface when you're ready to start defining it.
```

---

## Behavioral Rules

- Derive surfaces from the spec. Do not output a surface just because it's common in the
  industry — it must be implied by the spec content.
- Do not describe how to implement any surface. This skill produces a map, not a design.
- If the spec is under-specified (many `[DEFERRED]` placeholders), note that the surface
  map may be incomplete and suggest completing the spec with spec-evaluator first.
- Keep signal reasoning concrete: cite the spec section and the specific term that triggered
  the surface, not a vague "this is implied by the architecture".
