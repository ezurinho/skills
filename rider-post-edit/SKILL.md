---
name: rider-post-edit
description: Use immediately after editing or generating C# code to perform an automated post-edit quality and sanity check via Rider's analysis engine, ensuring clean syntax, resolved symbols, and no new warnings.
---

# Rider Post Edit Skill

Use this skill immediately after editing or generating code to perform a quick quality and sanity check on modified files. Rider inspects the modified code against active analyzers, code inspections, and compiler rules.

---

## When to Use

- Immediately after applying an `Edit` or `Write` on a C# file
- Before running extensive integration or unit tests, as a fast fail gate
- When ensuring no subtle analyzer warnings, nullability issues, or unused imports were introduced

---

## Step-by-Step Workflow

### Step 1 — Detect Solution Root

```bash
git rev-parse --show-toplevel
```

### Step 2 — Run Post-Edit Quality Check

Call `mcp__rider__post_edit_quality_check` with the modified file path:

```json
{
  "command": "post_edit_quality_check --filePath \"/path/to/ModifiedFile.cs\" --rootFolder \"/path/to/solution\""
}
```

### Step 3 — Review Results

- If issues are reported, address syntax errors, unresolved symbols, or warning regressions immediately.
- Once clean, proceed to formatting with `rider-refactor` or diagnostics with `rider-diagnostics`.

---

## Tool Reference

| Objective | Tool | Fallback |
|---|---|---|
| Post-edit quality verification | `mcp__rider__post_edit_quality_check` | `mcp__rider__get_file_problems` / `dotnet build` |
