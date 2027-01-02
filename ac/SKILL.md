---
name: ac
description: Creates the acceptance criteria for a Pull Request
allowed-tools: Bash, Read, mcp__linear-server__get_issue, mcp__linear-server__list_comments
---
By default this skill's base branch must be `staging`, if the user invokes this skill referencing another branch, use that one instead.

Create the acceptance criteria for a Pull Request using the following rules:

<idempotency>
IDEMPOTENCY — reconcile, do not regenerate (run this check FIRST):
Free regeneration is non-deterministic: re-running on the same diff renumbers, re-splits, and re-merges ACs, so the count drifts upward with near-duplicate items across runs. Prevent that.
- Before generating, look for an existing AC set for this PR: a prior `/ac` comment on the PR, or an AC artifact the user/ticket points to.
- If NONE exists: generate fresh, numbering AC1..ACn.
- If one EXISTS, treat it as the source of truth and RECONCILE against it — do not regenerate from scratch:
   * Preserve the existing AC number AND wording for every behavior still present in the diff.
   * Assign a NEW number (continuing the sequence) only to a genuinely new behavior no existing AC covers.
   * Mark an AC `(removed: <reason>)` when its behavior is no longer in the diff. Never silently drop one.
   * Do NOT re-split, re-merge, or re-word an existing AC unless its underlying behavior actually changed. Cosmetic renumbering between runs is the failure mode to avoid.
- Keep ONE canonical AC artifact per PR. Prefer EDITING the existing `/ac` comment in place over posting a new one each run, so there is a single current-state list. Post a separate comment only for a short "what changed this run" delta when the history needs to be visible.
</idempotency>

<ticket-context>
TICKET CONTEXT (intent only — the diff stays the source of truth for behavior):
- Derive the ticket ID from the first segment of the current branch name (e.g., `feature/RET-1234/add-login` → `RET-1234`).
- Fetch the ticket with `mcp__linear-server__get_issue`. Use the ticket ONLY to:
   * Check that every requirement stated in the ticket has a matching AC.
   * List ticket requirements with no supporting code in the diff under a "NOT COVERED BY DIFF" section at the end of the output.
- Never write an AC for code that does not exist in the diff, even when the ticket asks for that behavior.
- If no ticket resolves from the branch name, proceed diff-only and state so in the output.
</ticket-context>

<analysis>
ANALYSIS APPROACH:
1. Use git diff to compare changes between the base branch and the current branch
2. Read all modified and new files to understand complete functionality
3. Identify whether the changed code participates in a flow that crosses services (frontend call → bff → backend, or RabbitMQ publisher → consumer). If it does, read the counterpart code in the sibling local repo before writing ACs, so cross-service ACs describe real behavior at both ends.
4. Analyze key implementation files in order: controllers, services, repositories, domain models
5. Identify all validation scenarios, error cases, and success paths
6. Separate concerns by architectural layer
</analysis>

<evidence-rules>
EVIDENCE RULES (anti-hallucination — apply to every AC):
- Every AC must end with an `Evidence:` line citing one or more `repo/path/file:line` references.
- At least one evidence reference must point to a line in THIS PR's diff.
- An AC may cite evidence from more than one repo when the behavior spans services (example: `Evidence: front-leadsales/src/hooks/Subscription.hook.ts:120, bff-web/internal/handlers/credits.go:45`). References outside this PR's diff must come from code actually read in the sibling local repo, never assumed.
- An AC with no anchor in the current diff must not be written.
</evidence-rules>

<layers>
STRUCTURE:
- For HTTP backend diffs, structure the ACs by these layers (in execution order):
   1. AUTHENTICATION LAYER - Middleware authentication (Firebase, JWT, etc.)
   2. REQUEST VALIDATION LAYER - Input validation, required fields
   3. REPOSITORY LAYER - Data retrieval, null handling, error resilience
   4. BUSINESS VALIDATION LAYER - Entity existence, state checks, expiration
   5. AUTHORIZATION LAYER - Permission checks, requester validation
   6. BUSINESS LOGIC LAYER - Core functionality execution
   7. EVENT PUBLISHING LAYER - Event creation and publishing
   8. SUCCESS RESPONSE LAYER - HTTP codes and response structure
   9. ERROR HANDLING LAYER - Exception mapping to HTTP codes
- For frontend, event-consumer, or cron diffs, organize ACs by user-visible flow instead.
- When the flow spans services, organize each service's ACs by that service's own rule above (layer structure for HTTP backend services, user-visible flow for frontend/consumer/cron), and add a final "END-TO-END" section:
   * An end-to-end AC lives in the AC set of the PR where the flow starts (the user-facing side). In that PR, the END-TO-END section holds the cross-service `[smoke]` ACs.
   * In every other involved PR, the END-TO-END section holds references to those ACs (PR link + AC number), never duplicated copies.
</layers>

<format>
FORMAT REQUIREMENTS:
- ALWAYS write acceptance criteria in English
- Use GIVEN-WHEN-THEN format for each AC
- Use markdown headers (##, ###) to organize sections
- Use bold (**text**) for important terms, layer names, HTTP codes, and states
- Number each AC sequentially (AC1, AC2, AC3, etc.)
- Include bullet points for sub-requirements within each AC
- Each AC must be verifiable by a unit test or a smoke test. Tag each AC with the test type that should cover it:
   * `[unit]` when the GIVEN and the THEN sit in the same service
   * `[smoke]` when the GIVEN and the THEN sit in different services (e.g., a user action in the frontend and a state change in the backend or database). Cross-service ACs are valid and must be tagged `[smoke]`.
- End each AC with its `Evidence:` line (see <evidence-rules/>)

GIVEN-WHEN-THEN FORMAT:
**GIVEN** [precondition or initial state]
**WHEN** [action or event occurs]
**THEN** [expected outcome or behavior]
- Additional details as bullet points
- Multiple assertions can be listed

WORKED EXAMPLE (one complete AC):
### AC3 `[unit]`
**GIVEN** a workspace with an **ACTIVE** subscription and no stored payment method
**WHEN** a `POST /workspaces/{workspaceUuid}/credits/purchase` request is received
**THEN** the service responds **422** and no purchase entity is created
- The response body contains the error code `payment_method_required`
- The subscription state is not modified
Evidence: leadbilling/app/Http/Controllers/CreditsController.php:88, leadbilling/app/Services/CreditPurchaseService.php:41
</format>

<principles>
KEY PRINCIPLES:
- Distinguish between different error types: "not found" vs "invalid state" vs "expired" vs "unauthorized"
- Separate middleware responsibilities (auth) from service responsibilities (business logic)
- Be explicit about null handling - specify what null states mean
- State the status code the code actually returns; the Evidence line must include the line that maps the outcome to that code. Do not assume conventional codes.
   * Non-binding reference glossary (typical conventions only — never assume them): 200 success, 401 authentication failure, 404 not found, 409 conflict/invalid state, 422 validation error, 500 server error
- Report the repository's actual error behavior (throw vs null vs default) as found in the code
- Each AC must be testable and map to specific code behavior
- The logging of a certain log isn't a valid acceptance criteria
- Acceptance Criteria must reflect changes on the user's side. This can be changes on the database or on the frontend.
</principles>

<refinement>
REFINEMENT PROCESS:
- Initial criteria may be too granular or grouped incorrectly
- Consolidate related criteria when they share the same exception/behavior
- Clarify null handling explicitly
- Ensure authentication/authorization ACs come before business logic ACs. Not all services implement authentication.
- Group related validations by layer
</refinement>

<execution-order>
EXECUTION ORDER SECTION:
- Must show numbered steps in the exact order they execute
- Mark new additions with arrows (⬅️ NEW)
- Follow the same organization rule as <layers/>: for HTTP backend diffs include all layers from authentication to error handling; for frontend, event-consumer, or cron diffs list the steps of the user-visible flow instead
- Reference AC numbers for traceability
</execution-order>

<output-destination>
OUTPUT DESTINATION:
- Post/update the canonical AC list as a PR comment via `gh` (through Bash). Output to chat only when no PR exists yet.
- This PR comment is the same artifact the <idempotency/> section reconciles against.
</output-destination>
