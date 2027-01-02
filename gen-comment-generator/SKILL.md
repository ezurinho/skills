---
name: gen-comment-generator
description: Trigger this Skill whenever a user needs documentation comments generated for a function, method, class, type, or module. Use it for phrases such as “add JSDoc to this function,” “generate TSDoc comments,” “document this function,” “add Doxygen comments,” “generate documentation for this code,” “write docstring for,” “add parameter descriptions,” or “auto-complete comments.” The Skill analyzes the function signature, return type, parameters, generics, thrown errors, side effects, and surrounding context, then produces a complete, standardized documentation comment in the requested format — JSDoc, TSDoc, Doxygen, Docstring (Python), GoDoc, or JavaDoc — with @param, @returns, @throws, @example, and @see tags as appropriate. Not used for writing implementation code, refactoring, or generating inline comments. Do not use it when the user only wants to format existing comments or write high-level module documentation.
---

# Comment Generator

Users provide a function, method, class, or type signature with or without a body. This Skill analyzes the signature, return type, parameters, generics, thrown errors, side effects, and context to produce a complete, standardized documentation comment in the requested format.

## When to Use This Skill

Use this Skill when the user asks questions such as:

- "Add JSDoc to this function"
- "Generate TSDoc comments for this method"
- "Document this function with Doxygen"
- "Write a docstring for this Python function"
- "Add GoDoc comments"
- "Generate JavaDoc for this class"
- "Auto-complete comments"
- "Add parameter descriptions"
- "Document the return type and thrown errors"

Do not use this Skill when the user only wants to write implementation code, refactor, or format existing comments without generating new content.

## Core Workflow

### 1. Identify the Documentation Format

| Format | Language / Tool | Delimiter |
|--------|----------------|-----------|
| JSDoc | JavaScript, TypeScript | `/** */` |
| TSDoc | TypeScript (strict) | `/** */` |
| ESDoc | JavaScript | `/** */` |
| Docstring | Python (reStructuredText) | `""" """` |
| Docstring | Python (Google style) | `""" """` |
| Docstring | Python (NumPy style) | `""" """` |
| GoDoc | Go | `//` (line comments) |
| JavaDoc | Java | `/** */` |
| Doxygen | C, C++, C#, PHP | `/** */` or `///` |
| XML Doc | C# | `///` |
| RubyDoc | Ruby | `##` or `=begin/=end` |
| RustDoc | Rust | `///` or `//!` |
| ElixirDoc | Elixir | `@doc """ """` |

Auto-detect from the code context if not specified. Default to JSDoc for `.ts`/`.js`, Docstring for `.py`, GoDoc for `.go`, JavaDoc for `.java`.

### 2. Analyze the Signature

Extract the following from the code:

| Element | Example | Tag |
|---------|---------|-----|
| Function / method name | `createUser` | implicit |
| Description | What the function does | First line or `@description` |
| Parameters | `name: string, age?: number` | `@param` |
| Return type / value | `Promise<User>` | `@returns` / `@return` |
| Generic types | `<T extends Entity>` | `@template` (TSDoc) |
| Thrown errors | `ValidationError`, `NotFoundError` | `@throws` / `@exception` |
| Default values | `limit = 20` | In `@param` description or `@default` |
| Async / Promise | `async function` | Note "async" in description |
| Deprecation | Decorated or commented as deprecated | `@deprecated` |
| Side effects | Mutates parameter, writes to DB | In description |
| Since version | When the API was added | `@since` |
| Example usage | Common call pattern | `@example` |
| See also | Related functions | `@see` |
| Visibility | `public`, `private`, `protected` | `@public` / `@private` / `@protected` |

### 3. Write the Description

A good description:

- Starts with a verb in the third person: "Creates", "Returns", "Validates", "Handles".
- Describes what the function does, not how.
- Includes context about when to use it or what it is for.
- Is 1-3 sentences.

For simple getters/setters, a short phrase is sufficient.

### 4. Fill in Tags

| Tag | Required? | Rules |
|-----|-----------|-------|
| `@param` | Yes, for every parameter | Name, type, and description. Include `[optional]` marker. |
| `@returns` / `@return` | Yes, if the function returns a value | Description of the returned value, not just the type. |
| `@throws` / `@exception` | If the function throws | Error type and when it is thrown. |
| `@template` / `@typeParam` | For generic functions | Generic parameter name and constraint. |
| `@example` | Optional, recommended | Brief usage example showing common call pattern. |
| `@see` | Optional | Link to related functions, docs, or specs. |
| `@deprecated` | If deprecated | Reason and what to use instead. |
| `@since` | Optional | Version when the API was introduced. |
| `@default` | If parameter has a default | The default value. |
| `@async` | For async functions | Some formats mark this explicitly. |

### 5. Format by Convention

#### JSDoc (JavaScript / TypeScript)

```typescript
/**
 * Creates a new user in the database after validating the input.
 *
 * @param userData - The user registration data containing email and password.
 * @param userData.email - Must be a valid email address.
 * @param userData.password - Must be at least 8 characters.
 * @param options - Optional configuration for user creation.
 * @param options.sendWelcomeEmail - Whether to send a welcome email. Defaults to true.
 * @returns The created user object with an assigned ID.
 * @throws {ValidationError} If the email or password fails validation.
 * @throws {DuplicateError} If a user with the same email already exists.
 * @example
 * ```ts
 * const user = await createUser({
 *   email: "alice@example.com",
 *   password: "securepass123"
 * });
 * ```
 * @since 2.0.0
 * @see {@link validateUserData}
 */
async function createUser(
  userData: { email: string; password: string },
  options?: { sendWelcomeEmail?: boolean }
): Promise<User> { ... }
```

#### TSDoc (TypeScript, strict)

TSDoc follows JSDoc conventions but adds strict tag rules and `@typeParam`, `@decorator`, `@remarks`:

```typescript
/**
 * Creates a new user in the database after validating the input.
 *
 * @typeParam T - The user entity type, extending the base User interface.
 * @param userData - The user registration data.
 * @returns The created user object with an assigned ID.
 * @throws {@link ValidationError} If the email or password fails validation.
 */
```

#### Docstring — Google Style (Python)

```python
def create_user(user_data: dict, options: dict | None = None) -> User:
    """Creates a new user in the database after validating the input.

    Validates the email and password, checks for duplicates, hashes the
    password, and inserts the new user record.

    Args:
        user_data: The user registration data containing email and password keys.
        options: Optional configuration. Supported keys:
            send_welcome_email (bool): Whether to send a welcome email.
                Defaults to True.

    Returns:
        The created User object with an assigned ID and timestamps.

    Raises:
        ValidationError: If the email or password fails validation.
        DuplicateError: If a user with the same email already exists.

    Example:
        >>> user = create_user({
        ...     "email": "alice@example.com",
        ...     "password": "securepass123"
        ... })
        >>> user.id
        'usr_abc123'
    """
```

#### Docstring — reStructuredText (Python)

```python
def create_user(user_data, options=None):
    """Create a new user in the database.

    :param user_data: The user registration data with email and password.
    :type user_data: dict
    :param options: Optional configuration dictionary.
    :type options: dict, optional
    :returns: The created User object.
    :rtype: User
    :raises ValidationError: If the email or password fails validation.
    :raises DuplicateError: If a user with the same email already exists.
    """
```

#### GoDoc (Go)

```go
// CreateUser inserts a new user record into the database after validating
// the email and password fields and checking for duplicates.
//
// The password is hashed before storage. If sendWelcomeEmail is true,
// a welcome message is queued for delivery.
//
// Deprecated: Use CreateUserWithContext instead for cancellation support.
func CreateUser(ctx context.Context, userData UserData, opts ...CreateOption) (*User, error) { ... }
```

#### Doxygen (C / C++)

```cpp
/**
 * @brief Creates a new user in the database after validating the input.
 *
 * Validates the email format and password strength, checks for duplicate
 * emails, hashes the password, and inserts the record. If send_welcome_email
 * is true, a welcome message is queued.
 *
 * @param user_data Pointer to the user registration data structure.
 * @param opts Optional configuration flags.
 * @return Pointer to the created User struct, or NULL on failure.
 * @retval NULL If validation fails or the email already exists.
 * @throws std::invalid_argument If user_data is NULL.
 *
 * @since v2.0.0
 * @see validate_user_data()
 */
User* create_user(const UserData* user_data, CreateFlags opts);
```

## Output Template

```markdown
## Generated Documentation Comment

**Format**: JSDoc / TSDoc / Docstring / GoDoc / JavaDoc / Doxygen
**Target**: `<function signature>`

```<language>
<the complete documentation comment, placed directly above the function signature>
```

### Tags Used

| Tag | Value |
|-----|-------|
| `@param` `<name>` | `<description>` |
| `@returns` | `<description>` |
| `@throws` `{<type>}` | `<when thrown>` |
| ... | ... |

### Description

<the plain-text description, written from the user's perspective>

### Notes

- <any assumptions made about the code's behavior>
- <suggestions for additional tags that could be added with more context>
```

## Common Pitfalls

### Pitfall 1: Describing the Obvious

Bad:

```typescript
/**
 * Sets the name.
 *
 * @param name - The name.
 */
function setName(name: string): void { ... }
```

Good:

```typescript
/**
 * Sets the user's display name and triggers a profile update event.
 *
 * @param name - The new display name. Must be 1-100 characters and non-empty.
 */
function setName(name: string): void { ... }
```

### Pitfall 2: Wrong Format for the Language

Bad (Python with JSDoc):

```python
/** @param {str} email - The email. */
def validate_email(email): ...
```

Good (Python with Docstring):

```python
def validate_email(email: str) -> bool:
    """Check whether the given string is a valid email address.

    Args:
        email: The email address to validate.

    Returns:
        True if the email matches RFC 5322 format, False otherwise.
    """
```

### Pitfall 3: Missing @throws

Bad:

```typescript
/** Fetches a user by ID. */
async function getUserById(id: string): Promise<User> { ... }
```

Good:

```typescript
/**
 * Fetches a user by their unique ID.
 *
 * @param id - The user's unique identifier.
 * @returns The user object if found.
 * @throws {NotFoundError} If no user exists with the given ID.
 */
async function getUserById(id: string): Promise<User> { ... }
```

## Quick Reference

| Language | Format | Delimiter | Parameter Tag | Return Tag |
|----------|--------|-----------|--------------|------------|
| TypeScript / JS | JSDoc | `/** */` | `@param {type} name` | `@returns {type}` |
| TypeScript | TSDoc | `/** */` | `@param name` | `@returns` |
| Python | Google Docstring | `""" """` | `name (type):` | `Returns:` |
| Python | reST Docstring | `""" """` | `:param name:` | `:returns:` |
| Python | NumPy Docstring | `""" """` | `Parameters\n----------` | `Returns\n-------` |
| Go | GoDoc | `//` | (inline) | (inline) |
| Java | JavaDoc | `/** */` | `@param name` | `@return` |
| C / C++ | Doxygen | `/** */` | `@param name` | `@return` / `@retval` |
| Rust | RustDoc | `///` | (inline `# Arguments`) | (inline) |
| Ruby | YARD | `##` or `@param` | `@param name [Type]` | `@return [Type]` |

## References

| Reference | When to Read |
|-----------|--------------|
| `references/format-reference.md` | When you need the full specification of tags, syntax, and conventions for each documentation format. |
| `references/examples.md` | When you need worked examples of generated comments for different function types and languages. |