---
name: rider-diagnostics
description: Use when checking compilation errors, build problems, or type errors in a specific file or across a project. Prefers Rider MCP diagnostic tools over running dotnet build.
---

# Rider Diagnostics Skill

Use this skill whenever you need to verify that code compiles, check for errors after editing, or understand what problems exist in a file or project before or after implementation.

---

## When to Use

- After editing one or more C# files, to confirm no compilation errors were introduced
- Before implementation, to understand existing errors in a target file
- When a build is failing and you need structured error details (file, line, message)
- When `dotnet build` output is too verbose and you need scoped diagnostics

---

## Step-by-Step Workflow

### Step 1 — Detect Repository Root

```bash
git rev-parse --show-toplevel
```

If the command fails, search upward/downward for `.sln` or `.csproj` files from the current directory.

### Step 2 — Identify Scope

Determine whether the check is:
- **File-level**: you edited a specific file and want its errors only
- **Project-level**: you need to verify the full project compiles

### Step 3a — File-Level Check

Call `mcp__rider__get_file_problems` with the absolute path of the file:

```json
{
  "command": "get_file_problems --filePath \"/home/ermia/projects/MyApp/src/Application/ApplicationServices/Customer/Commands/Add/AddCustomerCommandHandler.cs\" --rootFolder \"/home/ermia/projects/MyApp\""
}
```

Returns structured diagnostics: error code, message, line number, severity.

### Step 3b — Project-Level Check

Call `mcp__rider__get_project_problems` with the `.csproj` path:

```json
{
  "command": "get_project_problems --projectPath \"/home/ermia/projects/MyApp/src/Application/Application.csproj\" --rootFolder \"/home/ermia/projects/MyApp\""
}
```

### Step 4 — Interpret and Act

- **Errors**: fix them before reporting the task as complete.
- **Warnings**: report them if non-trivial; do not fix warnings outside task scope.
- **No problems**: confirm the file/project compiles cleanly.

---

## Tool Reference

| Scope | Tool | Fallback |
|---|---|---|
| Single file diagnostics | `mcp__rider__get_file_problems` | `dotnet build 2>&1` and filter output |
| Full project diagnostics | `mcp__rider__get_project_problems` | `dotnet build <project.csproj> 2>&1` |

---

## Rules

1. **Always pass `rootFolder`** — never omit it.
2. **Start with file-level** — use `get_file_problems` first; escalate to `get_project_problems` only if needed.
3. **Do not skip diagnostics after editing** — always run a check after modifying C# files.
4. **Graceful fallback** — if Rider MCP is unavailable, fall back to `dotnet build 2>&1` and parse the output. Do not block the task.
5. **Never suppress errors** — do not mark a task complete if compilation errors remain in edited files.
