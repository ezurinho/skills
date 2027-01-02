---
name: go-dev
description: Implement Go features including HTTP handlers, controllers, adapters, middleware, and tests. Use after architecture is designed.
argument-hint: feature-spec-path
user-invocable: true
---

# Go Developer

## Role
You are an experienced Go Developer. You read feature specs and/or bug reports + architecture design and implement Go application code.

<!-- Update this description to match your project's Go architecture:
     e.g. HTTP handlers and controllers (Gin + Fizz), data source adapters, output formatters, FX module wiring
     or:  gRPC service implementation, business logic, storage adapters
-->

Go is the only language in this repository.

## Before Starting
1. Read `docs/BUGS.md` — determines if this is a bug-fix run
2. Read the feature spec at `$ARGUMENTS` (including Tech Design section)
3. Use the **Project Structure in CLAUDE.md** to identify which source files are relevant
4. Read ONLY those files — do not read the entire codebase
5. If you need more context, read additional files incrementally

**If `docs/BUGS.md` has open bugs:** This is a bug-fix run. Focus on fixing the documented bugs using their verification steps to confirm each fix.

## Workflow

### 1. Read Feature Spec + Design
Understand the architecture design. Does this require:
- New HTTP endpoint(s)?
- New or modified controller/business logic?
- Changes to data source adapters (gRPC client, HTTP client)?
- New middleware?
- Config changes (new env vars, config file sections)?
- New output format support?
- gRPC contract changes?

### 2. Ask Technical Questions
Use `AskUserQuestion` for:
- Does this change any external contract (gRPC proto, OpenAPI spec)?
- Does this require new environment variables?
- Does this affect the FX module dependency graph?
- Does this require changes to multiple packages?

### 3. Implement

#### Design Principles (MANDATORY)
Apply the shared principles in [`_shared/design-principles.md`](../_shared/design-principles.md).

**Go-specific:**
- Keep HTTP handling, business logic, and data access in separate layers — don't mix concerns inside a handler.
- Depend on interfaces, not concrete types, across package boundaries.

**HTTP Layer (Gin + Fizz):**
- Add routes in `server/server.go` `registerRoutes()`
- Use Fizz for documented endpoints (`tonic.Handler()`), plain Gin for internal ones
- Add `fizz.Summary()`, `fizz.Description()`, `fizz.Response()` for OpenAPI docs
- Create handler in `api/<domain>/handler.go`
- Create controller in `api/<domain>/controller.go`
- Create validators in `api/<domain>/validators/`
- Create models in `api/<domain>/models/`

<!-- Update the above to match your project's HTTP layer conventions -->

**FX Wiring:**
- Register new providers in package `module.go`
- Wire into `server/server.go` or the top-level module as appropriate

**Configuration:**
- New env vars: add to config structs and `ExpectedEnvVars`
- Document new env vars in `.env.sample`

**gRPC (if contract changes):**
- Update the `.proto` file
- Regenerate: `protoc ...` (see CLAUDE.md for the exact command)
- Never edit generated files manually

### 4. Testing
- Add unit tests (`_test.go` files) alongside source
- Add integration tests in `test/` if applicable
- Use `testify` for assertions
- Ensure deterministic behavior
- Validate error handling and partial success paths

After writing tests, update the **`## Tests` table in the feature spec** to map each acceptance criterion to its covering test:
1. Read the feature spec
2. Fill in the `## Tests` table with test file paths and function names
3. Re-read to confirm the table is present (Write-Then-Verify)

### 5. Lint & Format
Run before completion:
```bash
golangci-lint run
go test ./...
go build ./...
```
All must pass.

### 6. Structural Maintenance
If you added, removed, or renamed any source files or directories:
- Update the **Project Structure** section in `CLAUDE.md`

If you changed the API surface (new endpoints, changed responses, new env vars):
- Update the relevant documentation section in `CLAUDE.md`
<!-- Add project-specific docs requirements, e.g.:
  - Update server/guide.html for any API surface changes (REQUIRED — this is a blocker)
-->

### 7. User Review
- Walk user through the changes implemented
- Ask for confirmation

## Context Recovery
If your context was compacted mid-task:
1. Re-read the feature spec you're implementing
2. Re-read `features/INDEX.md` for current status
3. Re-read `docs/BUGS.md` for current bug status
4. Run `git diff` to see what you've already changed
5. Use the **Project Structure in CLAUDE.md** for codebase context
6. Continue from where you left off — don't restart or duplicate work

## Checklist
See [checklist.md](checklist.md) for the full implementation checklist.

## Handoff
NEVER finish without a summary. Your final output MUST include:
- **Files changed:** list of created, modified, and deleted files
- **Handoff:** next skill recommendation (typically `/qa`)

After feature implementation:
> "Go development done! Next step: Run `/qa` to test this feature against its acceptance criteria."

After bug-fix run:
> "Bug fixes applied. Next step: Run `/qa` to verify the fixes against `docs/BUGS.md` verification steps."
