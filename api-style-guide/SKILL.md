---
name: api-style-guide
description: Design and review REST API endpoints using our API style guide - resource naming, status codes, pagination, errors, versioning. Use when adding or changing HTTP endpoints, writing OpenAPI specs, or reviewing API pull requests.
---

# API style guide

Apply these core rules to every endpoint. Load a reference file only when the task needs that topic.

## Core rules
1. Resources are plural nouns: `/orders`, `/orders/{orderId}/items`. No verbs in paths, except for actions that are not CRUD (`POST /orders/{id}:cancel`).
2. JSON fields are `camelCase`; timestamps are RFC 3339 strings in UTC.
3. Every list endpoint is paginated (see references/pagination.md).
4. Errors use one shape everywhere (see references/errors.md).
5. Breaking changes require a new version (see references/versioning.md).

## Which reference to read
| Task | Read |
| --- | --- |
| Adding a list endpoint or changing page size | [references/pagination.md](references/pagination.md) |
| Returning or documenting errors | [references/errors.md](references/errors.md) |
| Removing/renaming fields, changing types or behavior | [references/versioning.md](references/versioning.md) |

## Review checklist
- [ ] Path and method follow the core rules
- [ ] Request and response schemas documented in the OpenAPI file
- [ ] Error responses listed with status codes
- [ ] Auth requirement stated
