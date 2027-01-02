---
name: codebase-to-spec
description: Systematically audit any codebase for external side effects, service integrations, testing patterns, and code conventions, then collaborate with the user to produce an architectural specification markdown file. Use when onboarding to a project, exploring or auditing an unfamiliar repository, discovering external side effects or dependencies, or generating a system specification.
---

# Codebase to Specification (`codebase-to-spec`)

Systematically audit any repository—regardless of programming language or framework—across four critical architectural pillars, and collaborate with the user to generate a clean, authoritative system specification in Markdown.

## The Four Pillars

Every codebase exploration executed by this skill investigates:
1. **External Side Effects:** Network I/O, event streaming/queues, file system and cloud storage mutations, notifications, and automated database triggers/lifecycle hooks.
2. **Service Integrations:** Third-party APIs, hyperscalers, identity providers (IAM), API gateways, and internal microservice dependencies.
3. **Testing Patterns:** Test runners, test topologies, network isolation, mocking strategies, and database state management.
4. **Code Conventions & Standards:** Project layout, typing rigor, linters, structured logging, distributed tracing, and error handling protocols.

---

## Workflow Decision Tree

Follow these sequential phases:

```
[Phase 0: Stack Detection]
       │
       ▼
[Phase 1: Four-Pillar Audit] ───► (Consult references/audit-heuristics.md)
       │
       ▼
[Phase 2: Synthesis]
       │
       ▼
[Phase 3: Collaborative Checkpoint] ───► (Agree on doc path & focus areas)
       │
       ▼
[Phase 4: Specification Generation] ───► (Populate references/spec-template.md)
```

---

## Phase 0: Stack & Ecosystem Detection

Do not assume any language or framework. First determine the project's foundation:

1. **Scan Root Directory:** Look for package manifests, lockfiles, and configuration files:
   - Node / TS: `package.json`, `pnpm-lock.yaml`, `tsconfig.json`
   - Python: `pyproject.toml`, `setup.py`, `Pipfile`, `requirements.txt`
   - Go: `go.mod`, `go.sum`
   - Rust: `Cargo.toml`, `Cargo.lock`
   - JVM: `pom.xml`, `build.gradle`, `build.gradle.kts`
   - .NET / C#: `*.csproj`, `*.sln`, `Directory.Build.props`
   - Ruby: `Gemfile`, `Gemfile.lock`
   - PHP: `composer.json`, `composer.lock`
2. **Scan Build & CI Pipeline:** Inspect `Makefile`, `Dockerfile`, `docker-compose.yml`, `.github/workflows/`, or CI scripts to identify build steps, test targets, and supporting infrastructure.
3. **Record Ecosystem Baseline:** Note the primary language(s), major framework(s), runtime version, and package manager.

---

## Phase 1: Four-Pillar Investigation

Perform targeted, context-efficient searches using `grep_search` and `glob`. Consult [`references/audit-heuristics.md`](references/audit-heuristics.md) for ecosystem-specific regexes and queries.

### 1. External Side Effects
- **Outbound Network Calls:** Locate HTTP, gRPC, and RPC clients. Trace where outbound payloads are constructed and dispatched.
- **Message Queues & Event Streaming:** Identify message brokers (Kafka, RabbitMQ, GCP Pub/Sub, SQS, Redis, NATS). Find both event publishers and background consumers/subscribers.
- **Storage & Disk Mutations:** Check for object storage SDKs (S3, GCS, Azure Blob), local scratch directories, file upload pipelines, and cleanup guarantees (`unlink`/`remove`).
- **Outbound Notifications:** Find email dispatchers (SendGrid, SES, Mailgun), push notifications (FCM, APNs), and webhooks.
- **Database Interceptors & Lifecycle Hooks:** Find ORM/ODM hooks (e.g., `before save`, `post_save`, `beforeDestroy`), soft-delete mechanics (`deleted_at`), cascading deletions, and transparent field encryption.

### 2. External Service Integrations
- **Environment & Configuration:** Search config files, `.env.example`, and constant declarations for external hostnames, endpoints, and credentials (`URL`, `BASE_URL`, `API_KEY`, `CLIENT_SECRET`).
- **Identity & Gateways:** Find authentication providers (Auth0, Okta, Keycloak, Cognito), token verification logic (JWKS, JWT decoders), and API gateways (Tyk, Kong, Apigee).
- **Vendor APIs & Domain Platforms:** Identify integrations with payment providers, CRMs, hardware controllers, or external partner services.

### 3. Testing Patterns
- **Test Taxonomy:** Determine where tests live (co-located `*.test.*` files vs dedicated `tests/` directories).
- **Network Isolation:** Check whether external HTTP/network connections are globally blocked during test runs (e.g., `nock.disableNetConnect()`, `responses`, `WireMock`).
- **Mocking & Fakes:** Identify mocking frameworks (Sinon, unittest.mock, gomock, mockito) and HTTP stubbing tools.
- **Database Lifecycle in Tests:** Check how test databases are initialized, migrated, seeded, and wiped (e.g., transaction rollbacks, table truncations, Docker testcontainers).
- **Test Execution:** Note the exact commands to run the entire suite and individual tests.

### 4. Code Conventions & Architectural Standards
- **Quality Tooling:** Inspect linter rules, formatters, and typecheck configurations. Note strict rules enforced in CI (e.g., forbidden `.only` test flags, type escape hatches).
- **Architecture & Layering:** Map directory conventions (e.g., routes/controllers -> domain services -> repositories/models).
- **Logging Standards:** Identify the logging library, format (structured JSON vs plaintext), log level conventions, and sensitive data sanitization rules.
- **Distributed Tracing:** Look for correlation or transaction ID propagation (`x-request-id`, `x-transaction-id`, `traceparent`).
- **Error Handling:** Check global exception middleware, custom error classes, and HTTP/gRPC status mappings.

---

## Phase 2: Synthesis & Diagnostic Presentation

Present a clear, high-signal summary of findings across the four pillars.
- Group related services and patterns logically.
- Avoid dumping raw file matches; provide architectural meaning (purpose, library, trigger, fallback).
- Highlight key risks or unique behaviors (e.g., strict network blocking in tests, multi-database synchronization, direct DB hooks).

---

## Phase 3: Collaborative Checkpoint

Engage with the user to calibrate before writing the document:
1. **Target File Path:** Ask where the specification should live. Default suggestion: `docs/SPEC.md` or `SYSTEM_SPEC.md`.
2. **Missing or Hidden Services:** Inquire if there are internal systems, uncommitted environment configs, or upcoming architectural changes not evident in code.
3. **Depth & Emphasis:** Ask if any pillar requires extra detail (e.g., sequence diagrams, deep entity modeling, or migration roadmaps).

---

## Phase 4: Specification Generation

1. Use [`references/spec-template.md`](references/spec-template.md) as the authoritative layout.
2. Replace all placeholders with concrete, factual data gathered during the investigation and collaborative checkpoint.
3. Ensure all operational commands (build, lint, test, migrate) reflect the actual ecosystem commands discovered in Phase 0.
4. Save the document at the agreed location.
5. Provide a concise summary to the user outlining the generated specification and key takeaways.

---

## Bundled References

- [`references/audit-heuristics.md`](references/audit-heuristics.md): Search patterns and queries for Node/TS, Python, Go, Rust, Java, C#, Ruby, PHP, and Elixir.
- [`references/spec-template.md`](references/spec-template.md): The standardized Markdown specification template.
