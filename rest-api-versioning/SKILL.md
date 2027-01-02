---
name: rest-api-versioning
description: Version REST APIs with URI, header, or media-type strategies and manage deprecation, sunsetting, and backward compatibility.
---

# REST API Versioning

## When to Use
- A public or partner API with external consumers you cannot upgrade synchronously
- Multiple client applications (web, mobile, third-party) consuming the same backend
- You anticipate breaking changes you cannot avoid with additive evolution alone
- You need a deprecation and sunsetting policy to retire old versions gracefully
- Backward-compatibility requirements for long-lived integrations (partners, enterprise)
- Compliance or regulatory environments where predictability is mandatory

## When NOT to Use
- Internal-only APIs consumed by services you control and can redeploy together
- GraphQL APIs (use schema deprecation instead of versioning)
- Very early-stage products where churn is expected and you can break clients freely
- Thin CRUD over a DB where schema changes are rare

## Core Principles
1. **Prefer Additive Evolution:** Most changes can ship without a new version. Add fields, accept new params, never remove without notice.
2. **Version Only for Breaking Changes:** A version bump signals incompatibility, not improvement.
3. **One Strategy, Consistently:** URI, header, or media-type versioning — pick one and apply it everywhere.
4. **Deprecation Is a Contract:** Announce, set a sunset date, emit response headers, and communicate with consumers before removing.
5. **Parallel Versions Must Share a Backend:** The domain layer is one; versions differ in serialisation and mapping, not business rules.
6. **Document Compatibility Rules:** What counts as breaking? Field removal, type change, status code change, validation tightening, default change.
7. **Observability Per Version:** Know which versions are still in use and by whom before you can retire them.

## Step-by-Step Execution
1. **Define what "breaking" means** in a written policy: removed fields, changed types, renamed properties, narrower validation, different status codes.
2. **Pick a versioning strategy:** URI (`/v1/orders`), header (`API-Version: 2024-01-01`), or media type (`application/vnd.acme.v1+json`).
3. **Version at the resource boundary, not per endpoint.** Consumers find versioned APIs easier to reason about.
4. **Keep business logic unversioned.** Controllers and DTO mappers differ per version; services and domain do not.
5. **Add a Deprecation header** (RFC 8594) and a `Sunset` header with a date once a version is deprecated.
6. **Emit metrics per version** (request count, error rate, latency). Know adoption before you retire.
7. **Communicate sunset timelines** in docs, release notes, developer emails, and changelog.
8. **Route at the edge** (gateway or controller layer) to the correct version-specific handler.
9. **Write contract tests per version** using OpenAPI schemas and stored example payloads.
10. **Retire with a grace period.** Return `410 Gone` or `301` to the new version after the sunset date.

## Key Patterns / Examples

```text
Strategy comparison:
                         pros                         cons
  URI  /v1/orders        explicit, easy to discover   clutters URLs, implies versioning the resource
  Header API-Version     clean URLs, aligns with HTTP clients must set headers; caching needs Vary
  Media-type .v1+json    most RESTful                 awkward for curl, hard to test in browsers
  Date-based 2024-01-01  granular, stable             many live versions, harder to reason about
```

```typescript
// Route-level versioning with shared service layer
// src/presentation/http/v1/orders.controller.ts
export const getOrderV1 = (svc: OrderService) => async (req, res) => {
  const order = await svc.findById(req.params.id);
  if (!order) return res.status(404).json({ error: "not_found" });
  res.json(OrderMapperV1.toJson(order));                 // maps to v1 shape
  res.setHeader("API-Version", "1");
};

// src/presentation/http/v2/orders.controller.ts
export const getOrderV2 = (svc: OrderService) => async (req, res) => {
  const order = await svc.findById(req.params.id);
  if (!order) return res.status(404).json({ type: "not_found", message: "Order not found" });
  res.json(OrderMapperV2.toJson(order));                 // new error shape, new fields
  res.setHeader("API-Version", "2");
};

// Gateway/router selects the version
router.get("/v1/orders/:id", getOrderV1(svc));
router.get("/v2/orders/:id", getOrderV2(svc));

// Deprecation headers for v1
app.use("/v1", (_req, res, next) => {
  res.setHeader("Deprecation", "true");
  res.setHeader("Sunset", "Mon, 01 Dec 2025 00:00:00 GMT");
  res.setHeader("Link", '</docs/migration-v2>; rel="deprecation"');
  next();
});
```

```yaml
# OpenAPI per version, contract tests run in CI against recorded fixtures
info:
  title: Orders API
  version: "2.0.0"
paths:
  /v2/orders/{id}:
    get:
      responses:
        "200": { content: { application/json: { schema: { $ref: '#/components/schemas/OrderV2' } } } }
```

## Anti-Patterns

**Bad:**
```
// Silent breaking change in v1: type changes from string to number
{ "total": "19.99" }   ->   { "total": 19.99 }
```
**Good:**
```
// Ship under v2, mark v1 deprecated, migrate clients
GET /v2/orders/123  -> { "totalMinor": 1999, "currency": "GBP" }
```

**Bad:**
```
// Versioning per endpoint causes spaghetti
GET /orders/v1/{id}
GET /orders/v3/{id}  // v2 forgotten
GET /customers/v2/{id}
```
**Good:**
```
// Version at the API boundary consistently
GET /v1/orders/{id}, /v1/customers/{id}
GET /v2/orders/{id}, /v2/customers/{id}
```

## Checklist
- [ ] Written policy defining what counts as a breaking change
- [ ] One versioning strategy used consistently across all endpoints
- [ ] Domain and service layer unversioned; only mappers/controllers differ
- [ ] Deprecation and Sunset headers emitted for deprecated versions
- [ ] Per-version metrics (traffic, errors, latency) available
- [ ] Migration guide published alongside each new version
- [ ] Contract tests per version running in CI
- [ ] Grace period agreed with consumers before sunsetting
- [ ] Gateway or routing layer clearly dispatches by version
- [ ] 410 Gone returned after sunset date with a link to docs
- [ ] OpenAPI specs versioned and published
- [ ] Changelog and release notes updated per version

## Common Pitfalls
- **Unnoticed breaking changes** — tightening validation is a breaking change; add tests for response shape and validation rules.
- **Infinite version accumulation** — without sunset dates, old versions pile up; commit to a retirement calendar.
- **Leaking version concerns into services** — branching business logic per version turns into unmaintainable tangle.
- **Header versioning without caching fix** — add `Vary: API-Version` to prevent cache pollution.
- **No metrics per version** — you can't retire what you can't see; instrument from day one.
- **Ignoring deprecation headers** — clients don't see them unless you also email and update docs.

## Further Reading
- RFC 8594 — the Sunset HTTP Header Field, the modern standard for deprecation signalling.
- RFC 7234 — HTTP caching; relevant when header versioning interacts with caches.
- Stripe, GitHub, and Twilio public API versioning docs — concrete examples of date-based and URI strategies at scale.
- Microsoft REST API Guidelines — widely adopted internal and public guidance on compatibility.
- Zalando RESTful API Guidelines — open-source, frequently updated rules for REST design and versioning.
