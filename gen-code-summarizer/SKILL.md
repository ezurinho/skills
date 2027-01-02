---
name: gen-code-summarizer
description: Trigger this Skill whenever a user pastes an unfamiliar file, a long function, a class, or a block of code and needs a one-sentence summary of what it does at its core. Use it for phrases such as “summarize this code,” “what does this file do,” “explain this function in one sentence,” “summarize this class,” “what is the purpose of this module,” “give me a one-liner for this code,” or “quick summary of this logic.” The Skill reads the code, identifies the primary purpose, inputs, outputs, side effects, and the main algorithm or flow, then produces a one-sentence executive summary, optionally expanded to a brief paragraph with key details. It should handle multiple languages, nested logic, async flows, and framework-specific patterns. Not used for explaining code line by line, debugging, refactoring, or writing documentation. Do not use it when the user wants a full code review or architectural analysis.
---

# Code Summarizer

Users provide a file, a long function, a class, or a block of unfamiliar code. This Skill extracts the primary purpose, inputs, outputs, side effects, and main algorithm or flow, then produces a one-sentence executive summary — optionally expanded to a short paragraph with key details — making it easy to understand unfamiliar code in seconds.

## When to Use This Skill

Use this Skill when the user asks questions such as:

- "Summarize this code"
- "What does this file do?"
- "Explain this function in one sentence"
- "What is the purpose of this class?"
- "Give me a one-liner for this code"
- "Quick summary of this module"
- "What does this block of code accomplish?"
- "Summarize the core logic of this function"

Do not use this Skill when the user wants a line-by-line explanation, a full code review, debugging help, refactoring suggestions, or architectural analysis.

## Core Workflow

### 1. Scan the Code Structure

Before writing the summary, quickly scan for:

| Element | What to Look For |
|---------|-----------------|
| **Function signature** | Name, parameters, return type, async/sync |
| **Class definition** | Name, extends/implements, public methods |
| **Module-level** | Exports, imports, top-level logic |
| **Control flow** | Loops, conditionals, early returns, error handling |
| **Side effects** | I/O, API calls, DB writes, mutations, logging, events |
| **Data transformations** | Mapping, filtering, reducing, parsing, formatting |
| **Error handling** | try-catch, validation, fallback logic |
| **Framework patterns** | React hooks, Express middleware, Django views, etc. |

### 2. Identify the Primary Purpose

Ask these questions to distill the essence:

| Question | Example Answer |
|----------|---------------|
| What is the single most important thing this code does? | "Validates a user's session token and attaches the user to the request." |
| What are the inputs? | "An Express request object with an Authorization header." |
| What are the outputs? | "Calls next() if valid; returns 401 if not." |
| What are the key side effects? | "Reads the token, queries the database for the user, attaches req.user." |
| What pattern or algorithm does it use? | "Middleware pattern — runs before route handlers." |

### 3. Write the Summary

Produce output at three levels:

| Level | Length | Format | Example |
|-------|--------|--------|---------|
| **One-liner** | 1 sentence, <= 40 words | Subject + verb + object + purpose | "Middleware that validates a JWT from the Authorization header and attaches the authenticated user to the request object, returning 401 if the token is missing or invalid." |
| **Brief paragraph** | 3-5 sentences | One-liner expanded with inputs, flow, and key decisions | Full paragraph explaining the function's logic. |
| **Key details** | Bullet list | Inputs, outputs, side effects, dependencies, edge cases | Structured reference for developers. |

### 4. Adapt by Code Type

| Code Type | Summary Focus | Example One-Liner |
|-----------|--------------|-------------------|
| **Pure function** | Input -> output transformation | "Converts a Date object to an ISO 8601 string with timezone offset." |
| **Async function** | What data it fetches/sends and the result | "Fetches paginated user orders from the API and returns them sorted by creation date descending." |
| **Class** | What the class represents and its primary responsibility | "Repository class that encapsulates all database queries for the users table with methods for CRUD and search." |
| **Middleware** | What it intercepts and the outcome | "Middleware that rate-limits requests by IP using a sliding window and returns 429 when the limit is exceeded." |
| **React component** | What it renders and its key props/state | "Card component that displays user avatar, name, and email with an onClick handler for navigation." |
| **React hook** | What state or side effect it manages | "Custom hook that debounces a value by the specified delay, returning the debounced result." |
| **Utility module** | What collection of helpers it provides | "Collection of date formatting, parsing, and comparison utility functions used across the billing module." |
| **Configuration file** | What it configures | "Webpack configuration for the production build with code splitting, minification, and environment variable injection." |
| **Database migration** | What schema change it performs | "Migration that adds a password_reset_tokens table with token, user_id, expiry, and created_at columns." |
| **Test file** | What behavior it verifies | "Integration tests for the authentication flow covering login, logout, token refresh, and invalid credential scenarios." |

## Output Template

```markdown
## Summary: `<function_name | class_name | file_name>`

### One-Liner

<1 sentence, <= 40 words, describing the core purpose.>

### What It Does

<3-5 sentence paragraph explaining the flow, key decisions, and important details. Write for a developer who needs to understand this code without reading the implementation.>

### Key Details

- **Inputs**: <parameters, props, dependencies>
- **Outputs**: <return value, rendered UI, side effects>
- **Side effects**: <API calls, mutations, logging, events>
- **Depends on**: <imports, services, context>
- **Edge cases handled**: <null, empty, error, boundary states>
- **Language / Framework**: <TypeScript, React, Express, Django, etc.>
```

## One-Liner Writing Rules

A good one-liner answers "what does this do, to what, and why?"

| Component | Example |
|-----------|---------|
| **Subject** (what kind of thing is this?) | "Middleware", "Custom hook", "Utility function", "Class" |
| **Verb** (what action does it perform?) | "validates", "fetches", "renders", "transforms", "handles" |
| **Object** (what does it act on?) | "a JWT from the Authorization header" |
| **Purpose / Outcome** (what is the result?) | "and attaches the authenticated user to the request object" |

Bad one-liners:

- "This is a function that does some stuff." (too vague)
- "Handles the login flow with authentication and session management." (missing the how)
- "Middleware for auth." (too short, no outcome)

Good one-liners:

- "Validates a JWT from the Authorization header and attaches the authenticated user to the request object, returning 401 if invalid."
- "Fetches paginated product listings from the search API, applies client-side filters, and returns sorted results."
- "Renders a modal dialog with a form for creating or editing a user profile, handling validation and submission."

## Common Pitfalls

### Pitfall 1: Describing How Instead of What

Bad: "This function calls getUserById with the userId parameter, then checks if the result is null, and if it is, it throws a NotFoundError."

Good: "Returns a user by ID from the database, throwing a NotFoundError if the user does not exist."

### Pitfall 2: Too Many Details

Bad: "This class has a constructor that takes a DatabaseConnection, a Logger, and a Config object, and has methods: findById which queries the users table by primary key with a JOIN on the profiles table, findByEmail which uses a parameterized query to prevent SQL injection..."

Good: "Repository class for the users table providing lookup by ID, email, and status with profile joining and parameterized queries."

### Pitfall 3: Missing the Purpose

Bad: "This component takes user and onClick props."

Good: "Displays a user's avatar, name, and email in a clickable card that navigates to their profile page."

### Pitfall 4: Jargon Without Context

Bad: "Implements the Repository pattern with Unit of Work for aggregate root persistence."

Good: "Handles saving and loading order aggregates to and from the database, ensuring related entities are persisted together in a single transaction."

## Quick Reference

| Code Pattern | One-Liner Template |
|-------------|-------------------|
| Function | "[Verb] [inputs] to [result]." |
| Async function | "Fetches/sends [data] from/to [source] and returns [output]." |
| Class | "[Type] class for [domain] providing [key capabilities]." |
| Middleware | "Middleware that [intercepts/validates/transforms] [request element] and [outcome]." |
| Component | "Renders [UI description] with [key props/state]." |
| Hook | "Custom hook that manages [state/side-effect] for [use case]." |
| Utility module | "Collection of [N] utility functions for [domain-specific task]." |
| Test file | "Tests for [feature/module] covering [scenarios]." |
| Migration | "Migration that [adds/removes/alters] [schema element]." |
| Config file | "Configuration for [tool/framework] with [key settings]." |

## Automation

Use the included script to generate a one-line summary from a code file or snippet:

```bash
python3 scripts/summarize-code.py path/to/file.ts
```

Or pipe code directly:

```bash
cat path/to/function.ts | python3 scripts/summarize-code.py
```

The script has no external dependencies and runs by default on Ubuntu 24 aarch64 with Python 3.

## References

| Reference | When to Read |
|-----------|--------------|
| `references/summary-patterns.md` | When you need templates for summarizing specific code patterns across languages and frameworks. |
| `references/examples.md` | When you need worked examples of one-liners and expanded summaries for functions, classes, components, and modules. |