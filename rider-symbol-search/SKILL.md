---
name: rider-symbol-search
description: Use when searching for C# symbols (classes, methods, records, interfaces, enums) in the codebase, inspecting their signatures and types, or finding all callers and usages of a symbol. Prefers Rider MCP semantic tools over text search.
---

# Rider Symbol Search Skill

Use this skill whenever you need to locate a C# symbol, inspect its signature, or find where it is used across the solution.

---

## When to Use

- Finding where a class, record, interface, or enum is defined
- Inspecting method signatures, property types, or constructor parameters
- Discovering all callers of a method or all usages of a type
- Verifying a symbol exists before referencing it in new code

---

## Step-by-Step Workflow

### Step 1 — Detect Repository Root

```bash
git rev-parse --show-toplevel
```

If the command fails (not a git repo), use the current working directory and search upward/downward for `.sln` or `.csproj` files.

### Step 2 — Find the Relevant Solution

Search for `.sln` files under the detected root:

```bash
find <root> -maxdepth 3 -name "*.sln"
```

When multiple solutions exist, match by namespace or folder proximity to the symbol being searched. Use the solution's parent folder as `rootFolder` for all Rider MCP calls.

### Step 3 — Search for the Symbol

Call `mcp__rider__search_symbol` with:
- `symbolName`: the class, method, record, or interface name (partial names work)
- `rootFolder`: the discovered solution root (absolute path)

```json
{
  "command": "search_symbol --name \"CustomerNotFoundException\" --rootFolder \"/home/ermia/projects/MyApp\""
}
```

### Step 4 — Inspect Types and Signatures (if needed)

When you need parameter types, return types, or property details, call `mcp__rider__get_symbol_info`:

```json
{
  "command": "get_symbol_info --symbolId \"<id from search result>\" --rootFolder \"/home/ermia/projects/MyApp\""
}
```

### Step 5 — Find Callers / Usages (if needed)

To find all places in the codebase that call a method or use a type, call `mcp__rider__analyze_calls`:

```json
{
  "command": "analyze_calls --symbolId \"<id from search result>\" --rootFolder \"/home/ermia/projects/MyApp\""
}
```

---

## Tool Reference

| Goal | Tool | Fallback |
|---|---|---|
| Find symbol by name | `mcp__rider__search_symbol` | `Grep` for the symbol name |
| Inspect signature / types | `mcp__rider__get_symbol_info` | `Read` the file containing the symbol |
| Find callers / usages | `mcp__rider__analyze_calls` | `Grep` for usages |

---

## Rules

1. **Always pass `rootFolder`** — never omit it. Rider MCP needs it to resolve the correct solution context.
2. **Never hardcode paths** — always detect the root dynamically via `git rev-parse` or `.sln` search.
3. **Prefer semantic search over text search** — `search_symbol` understands C# type hierarchy; `Grep` does not.
4. **Graceful fallback** — if Rider MCP is unavailable or times out, fall back immediately to `Grep` / `Glob` / `Read`. Do not halt the task.
5. **Verify before use** — a symbol found in memory or a plan may have been renamed or removed. Always confirm with `search_symbol` before referencing it in new code.
