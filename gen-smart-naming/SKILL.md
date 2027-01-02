---
name: gen-smart-naming
description: Trigger this Skill whenever a user needs better names for variables, functions, classes, methods, modules, files, database columns, API endpoints, or any code identifier. Use it for phrases such as “what should I name this,” “suggest names for this variable,” “rename this function,” “better name for this class,” “this placeholder name is bad — suggest alternatives,” “naming ideas for,” or “is this a good name.” The Skill analyzes the logic, type, role, return value, side effects, and surrounding context to produce 5 ranked suggestions with rationale, following language-specific naming conventions for casing, prefixes, and suffixes. It flags ambiguous or misleading names and provides a bad-name-to-good-name mapping. Not used for writing implementation code, debugging, or generating commit messages. Do not use it when the user only wants a definition or explanation without naming alternatives.
---

# Smart Naming Assistant

Users provide a logic description, a placeholder name, or a code snippet with a poorly-named identifier. This Skill analyzes the purpose, type, role, return value, and side effects to produce 5 ranked, context-aware, unambiguous name suggestions with rationale — following language-specific casing conventions.

## When to Use This Skill

Use this Skill when the user asks questions such as:

- "What should I name this variable?"
- "Suggest names for this function"
- "Better name for this class?"
- "This placeholder name is bad — give me alternatives"
- "Rename this method"
- "Naming ideas for a module that does X"
- "Is `processData` a good name?"
- "What do you call a function that does X?"

Do not use this Skill when the user only wants to write implementation code, debug, generate commit messages, or when no logic description or current name is provided.

## Core Workflow

### 1. Analyze the Target

Extract key information about what needs naming:

| Question | Example |
|----------|---------|
| What does it do? | "Validates an email address and returns a boolean" |
| What is its type? | Variable, function, class, method, module, constant, enum, interface, type alias, parameter |
| What does it return? | `boolean`, `User`, `Promise<void>`, `string[]` |
| What are its side effects? | None (pure), mutates state, makes API call, writes to DB, logs |
| What is its role? | Predicate, factory, handler, mapper, validator, builder, controller, service, repository, DTO |
| What language / framework? | TypeScript, Python, Go, Rust, React component, Express middleware |
| What is the domain? | Auth, billing, search, notifications, user management |

### 2. Apply Naming Conventions

| Language | Variable | Function | Class | Constant | Interface | File / Module |
|----------|----------|----------|-------|----------|-----------|---------------|
| **TypeScript / JavaScript** | camelCase | camelCase | PascalCase | UPPER_SNAKE | PascalCase | kebab-case.ts |
| **Python** | snake_case | snake_case | PascalCase | UPPER_SNAKE | PascalCase | snake_case.py |
| **Go** | camelCase | CamelCase (exported) / camelCase | PascalCase | PascalCase | PascalCase | snake_case.go |
| **Rust** | snake_case | snake_case | PascalCase | UPPER_SNAKE | PascalCase | snake_case.rs |
| **Java / C#** | camelCase | camelCase | PascalCase | UPPER_SNAKE | PascalCase | PascalCase.java |
| **Ruby** | snake_case | snake_case | PascalCase | UPPER_SNAKE | PascalCase | snake_case.rb |

### 3. Apply Role-Based Patterns

| Role | Pattern | Examples |
|------|---------|----------|
| **Predicate** (returns boolean) | `is`, `has`, `can`, `should` prefix | `isValid`, `hasPermission`, `canEdit`, `shouldRetry` |
| **Handler / Callback** | `on` or `handle` prefix | `onClick`, `handleSubmit`, `onUserCreated` |
| **Factory / Builder** | `create`, `build`, `make`, `from` prefix | `createUser`, `buildQuery`, `fromDTO` |
| **Mapper / Converter** | `to`, `from`, `map` prefix | `toDomain`, `fromAPI`, `mapToDTO` |
| **Validator** | `validate` or `assert` prefix | `validateEmail`, `assertNonNull` |
| **Getter** | `get` or bare noun | `getUser`, `config`, `settings` |
| **Setter** | `set` prefix | `setUserName`, `setConfig` |
| **Async / Promise-returning** | `fetch`, `load`, `query`, `read` prefix | `fetchUser`, `loadConfig`, `queryOrders` |
| **Side-effect / Command** | Action verb | `sendEmail`, `deleteUser`, `publishEvent` |
| **Hook (React)** | `use` prefix | `useAuth`, `useDebounce`, `useLocalStorage` |
| **Controller** | `Controller` suffix | `UserController`, `OrderController` |
| **Service** | `Service` suffix | `AuthService`, `PaymentService` |
| **Repository** | `Repository` suffix | `UserRepository`, `OrderRepository` |
| **DTO / Model** | Noun, `DTO` suffix if appropriate | `UserProfile`, `CreateOrderRequest`, `LoginResponse` |
| **Interface / Trait** | `I` prefix (TS), `able` suffix, or bare adjective | `IUserRepository`, `Serializable`, `Runnable` |
| **Middleware** | Descriptive function name | `authMiddleware`, `rateLimiter`, `errorHandler` |
| **Event** | Past-tense noun phrase | `UserCreated`, `OrderShipped`, `PaymentFailed` |

### 4. Remove Ambiguity

| Ambiguous Name | Problem | Better Alternative |
|---------------|---------|-------------------|
| `data` | What data? | `userProfile`, `orderList`, `apiResponse` |
| `result` | Result of what? | `validationResult`, `queryResult`, `parseResult` |
| `item` | What kind of item? | `user`, `order`, `product`, `message` |
| `process()` | What process? | `processPayment()`, `processImage()`, `processBatch()` |
| `handle()` | What is being handled? | `handleError()`, `handleClick()`, `handleTimeout()` |
| `manager` | Manager of what? | `UserManager`, `SessionManager`, `CacheManager` |
| `info`, `details`, `config` | Too generic | `userInfo`, `billingDetails`, `authConfig` |
| `temp`, `tmp`, `val` | Scope or purpose unclear | `intermediateResult`, `normalizedValue`, `parsedInput` |
| `flag`, `status` | What flag? What status? | `isActive`, `paymentStatus`, `errorFlag` |
| `list`, `array`, `map` | What does it contain? | `users`, `activeOrders`, `configMap` |

### 5. Rank and Output Suggestions

Produce 5 ranked suggestions with:

- The suggested name in the correct casing.
- A one-line rationale explaining why it fits.
- Whether it is a variable, function, class, etc.

Ranking criteria:

1. Clarity — Does the name describe exactly what the thing is or does?
2. Conciseness — Is it as short as possible while remaining clear?
3. Consistency — Does it match the existing codebase style?
4. Searchability — Is it unique enough to grep for?
5. Pronounceability — Can a teammate say it in conversation?

## Output Template

```markdown
## Name Suggestions: <Type> — <Short Description>

### Context

- **Type**: Variable / Function / Class / Method / Interface / Module / Other
- **Language**: TypeScript / Python / Go / Other
- **Domain**: Auth / Billing / Search / Other
- **Current name** (if provided): `<placeholder>`

### Suggestion 1 (Recommended)

```
<name>
```

- **Why**: <rationale>
- **Casing**: <camelCase / PascalCase / snake_case / kebab-case>

### Suggestion 2

```
<name>
```

- **Why**: <rationale>

### Suggestion 3

```
<name>
```

- **Why**: <rationale>

### Suggestion 4

```
<name>
```

- **Why**: <rationale>

### Suggestion 5

```
<name>
```

- **Why**: <rationale>

### Anti-Patterns Avoided

- <why the current name or obvious alternatives were not used>

### Usage Example

```<language>
<brief code snippet showing the name in context>
```

### Related Names

If this is part of a group (e.g., a class with methods), suggest consistent companion names:

| Role | Suggested Name |
|------|---------------|
| ... | ... |
```

## Common Pitfalls

### Pitfall 1: Vague Nouns

Bad: `data`, `info`, `result`, `item`, `value`, `obj`

Good: `userProfile`, `validationErrors`, `queryResult`, `selectedProduct`, `normalizedPrice`, `apiResponse`

### Pitfall 2: Type Instead of Purpose

Bad: `string`, `array`, `number`, `object`, `bool`

Good: `userName`, `orderList`, `retryCount`, `configOptions`, `isComplete`

### Pitfall 3: Overly Short Abbreviations

Bad: `usr`, `cnt`, `cfg`, `idx`, `prc`

Good: `user`, `count`, `config`, `index`, `price` (unless `cfg` and `idx` are deeply established conventions)

### Pitfall 4: Inconsistent Domain Language

A codebase should pick one term and stick with it:

Bad across files: `user`, `account`, `member`, `principal` for the same concept.

Good: Pick `user` and use it everywhere: `currentUser`, `UserService`, `userRepository`.

### Pitfall 5: Negatives in Boolean Names

Bad: `isNotValid`, `isDisabled`, `isHidden`

Good: `isValid`, `isEnabled`, `isVisible` — negate at the call site if needed.

## Quick Reference

| You Have | Good Name Pattern | Example |
|----------|-------------------|---------|
| Function returning boolean | `isX`, `hasX`, `canX` | `isValidEmail(email)` |
| Function returning data | `getX`, `fetchX`, `findX` | `getUserById(id)` |
| Function with side effects | `verb` + `noun` | `sendWelcomeEmail(user)` |
| Function converting types | `toX`, `fromX`, `mapToX` | `toDomain(dto)` |
| React component | PascalCase noun | `UserProfileCard` |
| React hook | `useX` | `useDebounce(value, delay)` |
| Class | PascalCase noun | `UserRepository` |
| Interface / type | PascalCase noun or adjective | `UserProfile`, `Serializable` |
| Constant value | UPPER_SNAKE | `MAX_RETRY_COUNT` |
| Private field | `_` prefix or `#` (JS) | `_cache`, `#state` |
| Event name | Past-tense noun | `UserCreated`, `PaymentFailed` |
| Callback prop | `onX` | `onSubmit`, `onChange` |
| Enum member | UPPER_SNAKE or PascalCase | `OrderStatus.PENDING` |
| File name | kebab-case (JS) / snake_case (Python) | `user-profile.ts`, `user_service.py` |

## Automation

Use the included script to generate 5 name suggestions from a description:

```bash
python3 scripts/suggest-names.py "function that validates a user email address and returns a boolean" --type function --lang typescript
```

Or from a placeholder name:

```bash
python3 scripts/suggest-names.py --current processData --type function --lang typescript
```

The script has no external dependencies and runs by default on Ubuntu 24 aarch64 with Python 3.

## References

| Reference | When to Read |
|-----------|--------------|
| `references/naming-conventions.md` | When you need detailed language-specific naming rules for TypeScript, Python, Go, Rust, Java, and Ruby. |
| `references/examples.md` | When you need worked examples of good-vs-bad naming for variables, functions, classes, and modules. |