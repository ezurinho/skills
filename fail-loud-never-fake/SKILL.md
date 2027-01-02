---
name: fail-loud-never-fake
description: Use when writing or changing error handling, fallbacks, config loading, or calls to an API, database, or auth service. Prevents swallowed exceptions, fake data, and false success. Do not use for finding the cause of an existing bug (use fast-root-cause-debugging).
---

# Fail Loud, Never Fake

Coding agents often make code run by adding dummy data, silent defaults, or empty returns when something fails. That hides broken features until they reach production.

## Rules

- Never return fake, hardcoded, or mock data in production code when a real service fails.
- Never swallow an exception with `except: pass`, an empty `catch`, or a default such as `return None`. Handle it, or let it reach a caller that can.
- Catch specific exceptions, and only where you can recover or add context. Keep the original error attached (`raise ... from err`).
- Never report success (`200 OK`, `true`, an empty list) when the operation failed.
- Validate required config at startup and stop with a clear message if it is missing. Defaults are fine for settings that are truly optional, such as a page size.
- Validate input where it enters the system (request, file, CLI, external response). Do not repeat the same checks in every internal function.
- A fallback is acceptable only when the user or the product asks for one. Make it visible: log it and mark the result as stale or partial.
- Error messages name the operation and the field that failed. Do not put secrets or personal data in them.
- If a dependency cannot be reached during development, report the blocker instead of faking a response.

## Example

Bad:
```python
def get_user_age(payload):
    try:
        return int(payload["age"])
    except Exception:
        return 0
```

Good:
```python
def get_user_age(payload):
    if payload.get("age") is None:
        raise ValueError("Missing required field 'age'")
    try:
        return int(payload["age"])
    except (TypeError, ValueError) as err:
        raise ValueError("Field 'age' must be a whole number") from err
```
