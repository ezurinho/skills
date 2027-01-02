---
name: grpc-protobuf
description: Design gRPC services with good proto schemas, backwards-compatible evolution, streaming, and a consistent error model.
---

# gRPC and Protocol Buffers

## When to Use
- Internal service-to-service communication where strong typing and low latency matter
- Polyglot environments — clients and servers generated from the same .proto
- Streaming use cases: long-lived subscriptions, chunked uploads, bidirectional channels
- High-throughput APIs where JSON serialisation is a bottleneck
- Mobile or embedded clients that benefit from compact binary payloads
- Contract-first API development with generated stubs in multiple languages

## When NOT to Use
- Public web APIs where browsers need direct access (use gRPC-Web or REST/GraphQL)
- Simple request/response where HTTP+JSON is easier for clients to consume
- Systems without a schema registry or contract-review workflow
- Teams not prepared to own proto-gen tooling across languages

## Core Principles
1. **Proto Is the Contract:** The .proto file is the single source of truth for requests, responses, and errors across all languages.
2. **Field Numbers Are Forever:** Once assigned, a field number cannot be reused or changed. Reserve removed numbers to prevent accidental reuse.
3. **Backwards-Compatible Evolution:** Add fields with new numbers, never rename or retype. Remove by `reserved` declarations.
4. **Explicit Nullability:** Use `optional`, wrapper types, or separate fields for three-state logic (unset/default/value).
5. **Streaming Is a First-Class Mode:** gRPC supports unary, server stream, client stream, and bidi — pick the one that matches the flow.
6. **Error Model Is Typed:** Use `google.rpc.Status` and error details messages to carry structured error info, not stringly-typed errors.
7. **Deadlines Are Mandatory:** Every client call sets a deadline; servers respect and propagate it.

## Step-by-Step Execution
1. **Write the .proto first.** Review it like an API contract before generating code.
2. **Organise packages** by domain (`billing.v1`, `orders.v1`). Version at the package level, not at field level.
3. **Define messages with reserved fields** for anything removed, to prevent future reuse.
4. **Pick method types per use case:** unary for CRUD, server stream for subscriptions, client stream for uploads, bidi for real-time channels.
5. **Use google.protobuf wrappers** (`StringValue`, `Int32Value`) or `optional` for nullable scalars.
6. **Standardise errors** via `google.rpc.Status` with `ErrorInfo`, `BadRequest`, `RetryInfo`, and domain-specific details.
7. **Add deadlines and cancellation** handling — servers should check context cancellation on every long operation.
8. **Generate code in CI** using buf or protoc. Fail the build on breaking changes with `buf breaking`.
9. **Use interceptors** for auth, logging, tracing, retries, and metrics — one place for cross-cutting concerns.
10. **Publish schemas to a registry** (Buf Schema Registry) so consumers pin versions and get generated clients.

## Key Patterns / Examples

```proto
syntax = "proto3";
package orders.v1;

import "google/protobuf/timestamp.proto";
import "google/protobuf/wrappers.proto";

service Orders {
  rpc GetOrder     (GetOrderRequest)     returns (Order);
  rpc ListOrders   (ListOrdersRequest)   returns (ListOrdersResponse);
  rpc PlaceOrder   (PlaceOrderRequest)   returns (PlaceOrderResponse);
  rpc StreamOrders (StreamOrdersRequest) returns (stream OrderEvent); // server stream
  rpc UploadItems  (stream ItemChunk)    returns (UploadSummary);     // client stream
  rpc Chat         (stream ClientMsg)    returns (stream ServerMsg);  // bidi
}

message Order {
  string id = 1;
  string customer_id = 2;
  repeated OrderLine lines = 3;
  Money total = 4;
  OrderStatus status = 5;
  google.protobuf.Timestamp created_at = 6;
  google.protobuf.StringValue cancel_reason = 7;  // nullable via wrapper
  // 8 reserved for removed field
  reserved 8;
  reserved "legacy_code";
}

enum OrderStatus {
  ORDER_STATUS_UNSPECIFIED = 0;
  ORDER_STATUS_PENDING = 1;
  ORDER_STATUS_CONFIRMED = 2;
  ORDER_STATUS_CANCELLED = 3;
}

message Money {
  int64 amount_minor = 1;
  string currency = 2; // ISO 4217
}
```

```go
// Error model — structured, not stringly-typed
import (
  "google.golang.org/grpc/codes"
  "google.golang.org/grpc/status"
  errdetails "google.golang.org/genproto/googleapis/rpc/errdetails"
)

func (s *OrdersServer) PlaceOrder(ctx context.Context, req *pb.PlaceOrderRequest) (*pb.PlaceOrderResponse, error) {
  if len(req.GetLines()) == 0 {
    st, _ := status.New(codes.InvalidArgument, "order must have at least one line").
      WithDetails(&errdetails.BadRequest{
        FieldViolations: []*errdetails.BadRequest_FieldViolation{
          {Field: "lines", Description: "required, non-empty"},
        },
      })
    return nil, st.Err()
  }
  // ... business logic with ctx-aware cancellation
}
```

```text
buf.yaml — contract hygiene in CI
  lint:   google default set + organisation-specific rules
  breaking: against: previous release tag; fails build on incompatible change
  generate: plugins for go, ts, python consumers
```

## Anti-Patterns

**Bad:**
```
# Renaming a field or reusing a removed number
message Order { string customer = 2; }  # was customer_id
```
**Good:**
```
# Reserve removed numbers and names; add new fields with new numbers
message Order {
  reserved 2;
  reserved "customer";
  string customer_id = 10;
}
```

**Bad:**
```
// Returning errors as strings buried in a success response
message Response { string error = 1; string data = 2; }
```
**Good:**
```
// Use status codes and typed error details
return nil, status.Errorf(codes.NotFound, "order %s not found", id)
```

## Checklist
- [ ] Proto files organised by package and versioned (`v1`, `v2`)
- [ ] Field numbers never reused; removed fields reserved
- [ ] Nullable scalars expressed via `optional` or wrapper types
- [ ] `buf lint` and `buf breaking` run in CI
- [ ] Generated code produced in CI for all consumer languages
- [ ] Errors returned via `status.Status` with typed details
- [ ] Deadlines set on every client call and respected by servers
- [ ] Interceptors handle auth, logging, tracing, metrics, retries
- [ ] Streaming methods chosen where appropriate, not forced into unary
- [ ] Schema published to a registry or shared repo with versioning
- [ ] TLS/mTLS configured for every deployment
- [ ] Rate limits and concurrency caps in place

## Common Pitfalls
- **Renaming fields in-place** — silent breakage for clients that expected the old name; always add new fields with new numbers.
- **Missing deadlines** — hung RPCs leak server goroutines and client threads; set per-call deadlines everywhere.
- **Using strings for errors** — loses typing and localisation; use status codes and error details.
- **Ignoring cancellation** — servers that don't check `ctx.Done()` continue running after the client gave up; leaks resources.
- **Over-using bidi streaming** — it's easy to build, hard to debug; prefer server or client streams when possible.
- **No schema registry** — copy-pasting .proto files across repos guarantees drift; publish once, consume many.

## Further Reading
- grpc.io official documentation — current language guides and concept pages.
- Protocol Buffers v3 language guide (developers.google.com/protocol-buffers) — the normative reference for .proto syntax and evolution rules.
- Buf docs (buf.build/docs) — linting, breaking-change detection, and schema registry tooling.
- Google API Design Guide — naming, error model, and pagination conventions widely adopted in gRPC APIs.
- CNCF gRPC blog and release notes — kept current with new features and performance improvements.
