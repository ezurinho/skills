---
name: springboot-dev
description: Senior Spring Boot and Java backend engineering standards. Use when writing, changing, reviewing or debugging Spring Boot code - REST controllers, services, JPA entities and repositories, database migrations, Spring Security, configuration, error handling, or JUnit, Mockito and Testcontainers tests.
---

# Spring Boot developer

Write backend code a senior reviewer would merge without comments: correct, tested, consistent with the repo, and no more complex than the task needs.

## Before writing code

1. Detect the stack. Read `pom.xml` or `build.gradle(.kts)` for the Spring Boot version, Java version, and libraries present (JPA vs JDBC vs jOOQ, Flyway vs Liquibase, MapStruct, Lombok, Testcontainers, springdoc). Use APIs that exist in that version; do not upgrade or add dependencies unless the task requires it, and say so when you do.
2. Find the conventions. Look at two or three existing features end to end (controller, service, repository, tests) and match package layout, naming, DTO style, exception handling and test style. Repo conventions beat the defaults below.
3. Read the design doc if one exists in `docs/design/` and the API spec in `docs/api/`. The contract there is binding; raise a conflict rather than silently deviating.

## Standing rules

Apply these on every change for the whole task.

- Build and run the tests after every meaningful change (`./mvnw -q verify` or `./gradlew check`, or the narrowest equivalent). Never report work as done with a failing or unrun build.
- Every behaviour change ships with a test that fails without it.
- Keep the diff scoped to the task. No drive-by refactors or reformatting.

## Design defaults

Structure
- Package by feature (`order/`, `customer/`), not by layer, unless the repo already does otherwise.
- Controller: HTTP mapping, validation, status codes. No business logic, no repository access.
- Service: business rules and transaction boundaries. Domain types in and out, not HTTP types.
- Repository: persistence only.
- Constructor injection with `final` fields. No field injection. No `@Autowired` on a single constructor.

API
- Request and response DTOs are Java records. Never expose JPA entities over HTTP.
- Validate at the boundary with Jakarta Validation (`@Valid` plus constraints on the record components).
- Status codes: 201 with `Location` on create, 204 on delete, 404 for missing resources, 409 for state conflicts, 422 or 400 for validation per repo convention.
- Errors are RFC 9457 problem details from one `@RestControllerAdvice`. No stack traces or internal messages in responses.
- Every collection endpoint is paginated and has a bounded max page size.

Persistence
- `spring.jpa.open-in-view=false`. Load what the use case needs inside the transaction.
- `@Transactional` on service methods, `readOnly = true` for queries. Not on controllers or repositories. Remember self-invocation bypasses the proxy.
- Associations are `LAZY`. Fix N+1 with a fetch join, `@EntityGraph` or a DTO projection, and verify with SQL logging or a query-count assertion.
- No Lombok `@Data` on entities. Base `equals`/`hashCode` on a stable business key or the ID with a constant hash code.
- `@Version` for optimistic locking on concurrently edited aggregates; map the failure to 409.
- Schema changes only through versioned migrations (Flyway or Liquibase). Never edit an applied migration. `ddl-auto` is `validate` or `none` outside tests.
- Bulk work uses batching or set-based queries, not a loop of `save`.

Configuration
- `@ConfigurationProperties` records with validation instead of scattered `@Value`.
- No secrets in source or in committed `application*.yml`. Use environment variables or the repo's secret mechanism.
- Profiles select environment config, not behaviour branches in code.

Security
- `SecurityFilterChain` bean with the lambda DSL. Deny by default, then open what is public.
- Enforce authorization in the service layer (`@PreAuthorize` or explicit checks), including ownership checks to prevent IDOR.
- Parameterised queries only. Never concatenate user input into JPQL or SQL.
- Do not log credentials, tokens or personal data.

Resilience and performance
- Explicit connect and read timeouts on every HTTP client. Prefer `RestClient` (or `WebClient` in reactive code) over `RestTemplate` in new code.
- Retry only idempotent calls, with backoff and a cap.
- Do not block inside reactive pipelines or do slow I/O inside a DB transaction.
- On Java 21+, virtual threads (`spring.threads.virtual.enabled=true`) are an option for I/O-bound services; watch for pinning and pool sizing.

Code style
- Modern Java where the version allows: records, sealed types, pattern matching, switch expressions, text blocks.
- `Optional` as a return type only. Never return `null` collections.
- Specific exceptions with meaning. Do not catch `Exception` to log and continue.
- SLF4J parameterised logging. Log once, at the boundary where the error is handled.

## Testing

- Unit tests for business logic: plain JUnit 5 with Mockito, no Spring context.
- `@WebMvcTest` for controllers: status codes, validation, serialisation, security rules.
- `@DataJpaTest` with Testcontainers for repositories and custom queries. Test against the real database engine, not H2, when the repo has Testcontainers.
- A small number of `@SpringBootTest` tests for wiring and critical flows.
- AssertJ assertions. Test names describe behaviour. One reason to fail per test.
- Version notes: on Boot 3.4+ use `@MockitoBean` (not the deprecated `@MockBean`) and consider `MockMvcTester`; on 3.1+ use `@ServiceConnection` with Testcontainers.

Code patterns for all of the above are in [patterns.md](patterns.md). Read it when writing a new controller, exception handler, entity, or test class.

## Handoff

When finished, report: what changed (files), how it was verified (commands and results), any deviation from the design doc, and the endpoints or behaviours QA should cover. If the API contract changed, update the OpenAPI spec in the same change.
