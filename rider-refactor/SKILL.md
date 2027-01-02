---
name: rider-refactor
description: Use after editing C# files to apply the project's code style and formatting rules via Rider. Runs reformat_file on changed files to enforce consistent indentation, spacing, and style conventions.
---

# Rider Reformat Skill

Use this skill after writing or editing C# files to apply the solution's code style rules (EditorConfig, Rider `.editorconfig`, or `.DotSettings`) automatically.

---

## When to Use

- After writing a new C# file (`Write` tool)
- After editing an existing C# file (`Edit` tool)
- When the project has an `.editorconfig` or Rider `.DotSettings` and consistent style matters
- When asked to "reformat", "apply code style", or "clean up formatting"

Do **not** use this skill as a standalone pass on files you did not touch in the current task.

---

## Step-by-Step Workflow

### Step 1 — Detect Repository Root

```bash
git rev-parse --show-toplevel
```

Use the result as `rootFolder` for the Rider MCP call.

### Step 2 — Collect Changed Files

Identify every `.cs` file that was created or edited in the current task. Use the list of files you already modified — do not scan the filesystem.

### Step 3 — Reformat Each File

Call `mcp__rider__reformat_file` for each changed file:

```json
{
  "command": "reformat_file --filePath \"/home/ermia/projects/MyApp/src/Application/ApplicationServices/Customer/Commands/Add/AddCustomerCommandHandler.cs\" --rootFolder \"/home/ermia/projects/MyApp\""
}
```

- `filePath`: absolute path to the file
- `rootFolder`: the discovered solution root

Repeat for each changed file. These calls are independent and can be made in parallel.

### Step 4 — Verify (Optional)

After reformatting, run `mcp__rider__get_file_problems` to confirm no new errors were introduced by the reformat.

---

## Tool Reference

| Goal | Tool | Fallback |
|---|---|---|
| Apply code style to a file | `mcp__rider__reformat_file` | Manual review of indentation and spacing |

---

## Rules

1. **Always pass `rootFolder`** — never omit it.
2. **filePath must be absolute** — never pass a relative path.
3. **Only reformat files you changed** — do not reformat unrelated files; that creates noisy diffs.
4. **Run after editing, not before** — reformatting before writing changes produces no benefit.
5. **Graceful fallback** — if Rider MCP is unavailable, skip reformatting and note it in your report. Do not block the task over a style pass.
