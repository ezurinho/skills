---
name: rider-dotcover
description: Use when discovering tests, analyzing test impact, and inspecting test coverage across a .NET solution via JetBrains dotCover in Rider.
---

# Rider dotCover Skill

Use this skill to locate unit and integration tests across a .NET solution, determine which tests cover specific code sections, and discover tests impacted by recent code edits.

---

## When to Use

- Finding all test methods and fixtures covering a specific class or namespace
- Determining test coverage impact after modifying domain or application logic
- Discovering existing tests before authoring new test cases

---

## Step-by-Step Workflow

### Step 1 — Detect Solution Root

```bash
git rev-parse --show-toplevel
```

### Step 2 — Find Tests with dotCover

Call `mcp__rider__findTests` to search for relevant tests:

```json
{
  "command": "findTests --query \"AddCustomerCommandHandler\" --rootFolder \"/path/to/solution\""
}
```

Parameters:
- `query`: Symbol, class, method name, or text to locate related test fixtures
- `rootFolder`: Discovered solution root directory

---

## Tool Reference

| Objective | Tool | Fallback |
|---|---|---|
| Find tests & coverage fixtures | `mcp__rider__findTests` | `dotnet test --filter ...` / `Grep` in `test/` directory |
