---
name: rider-refactoring
description: Use when performing AST-level automated C# refactorings in JetBrains Rider, including extracting methods, interfaces, or base classes, changing API/method signatures, renaming symbols across the solution, moving types to namespaces, and safe deleting symbols.
---

# Rider Refactoring Skill

Use this skill to perform automated, semantics-preserving C# refactorings via JetBrains Rider. Unlike manual text search-and-replace, Rider refactorings update all references, fix imports, and preserve solution integrity.

---

## When to Use

- **Renaming**: Renaming a class, interface, method, property, parameter, or local variable across the entire solution.
- **Extracting Methods**: Extracting selected statements/expressions into a new private/public method.
- **Extracting Interfaces**: Generating an interface from an existing class and optionally updating implementations.
- **Extracting Base Classes**: Moving common members up into a newly created abstract or base class.
- **Signature Changes**: Adding, removing, or reordering parameters in a method or API endpoint.
- **Namespace Reorganization**: Moving types to matching folder namespaces or reorganizing namespace declarations.
- **Safe Delete**: Deleting a symbol only after verifying zero active usages remain across the solution.

---

## Step-by-Step Workflow

### Step 1 — Detect Repository Root & Solution

```bash
git rev-parse --show-toplevel
```

Search for the target `.sln` or `.csproj` file to determine the absolute `rootFolder`:

```bash
find <root> -maxdepth 3 -name "*.sln"
```

### Step 2 — Choose the Specific Refactoring Tool

All tools require `rootFolder` and `filePath` (absolute paths).

#### 2.1 Rename Refactoring
Renames a symbol and updates all references across the solution.

```json
{
  "command": "renameRefactoring --filePath \"/path/to/File.cs\" --rootFolder \"/path/to/solution\" --offset 124 --newName \"NewSymbolName\""
}
```

#### 2.2 Extract Interface
Extracts selected members from a class into a new interface.

```json
{
  "command": "extract_interface --filePath \"/path/to/Service.cs\" --rootFolder \"/path/to/solution\" --interfaceName \"IService\""
}
```

#### 2.3 Extract Method
Extracts a block of code into a separate method.

```json
{
  "command": "extract_method --filePath \"/path/to/Handler.cs\" --rootFolder \"/path/to/solution\" --methodName \"ValidateCustomer\" --startLine 45 --endLine 60"
}
```

#### 2.4 Extract Base Class
Extracts shared properties and methods into a new base class.

```json
{
  "command": "extract_base_class --filePath \"/path/to/Entity.cs\" --rootFolder \"/path/to/solution\" --baseClassName \"BaseAggregate\""
}
```

#### 2.5 Change API Signature
Modifies method signature, parameter list, or return types across usages.

```json
{
  "command": "change_api_signature --filePath \"/path/to/Repository.cs\" --rootFolder \"/path/to/solution\" --methodName \"GetByIdAsync\""
}
```

#### 2.6 Move Type to Namespace & Reorganize Namespaces
Adjusts type declarations and using directives to match file directory structure.

```json
{
  "command": "move_type_to_namespace --filePath \"/path/to/MovedEntity.cs\" --rootFolder \"/path/to/solution\" --targetNamespace \"MamRp.Domain.Entities\""
}
```

```json
{
  "command": "reorganize_namespaces --filePath \"/path/to/File.cs\" --rootFolder \"/path/to/solution\""
}
```

#### 2.7 Safe Delete
Verifies usages before removing a symbol to prevent build breakage.

```json
{
  "command": "safe_delete --filePath \"/path/to/ObsoleteClass.cs\" --rootFolder \"/path/to/solution\""
}
```

---

## Step 3 — Verification

After performing any refactoring:
1. Verify compilation with `rider-diagnostics` (`mcp__rider__get_file_problems` or `dotnet build`).
2. Run test suites to ensure behavior remains identical.

---

## Tool Reference

| Operation | Tool | Fallback |
|---|---|---|
| Rename symbol across solution | `mcp__rider__renameRefactoring` | `Grep` + `Edit` |
| Extract interface | `mcp__rider__extract_interface` | Manual interface creation |
| Extract method | `mcp__rider__extract_method` | Manual refactor with `Edit` |
| Extract base class | `mcp__rider__extract_base_class` | Manual base class extraction |
| Change signature | `mcp__rider__change_api_signature` | Manual signature update across callers |
| Move to namespace | `mcp__rider__move_type_to_namespace` | Manual namespace & using adjustments |
| Clean namespaces | `mcp__rider__reorganize_namespaces` | Manual using cleanup |
| Safe delete | `mcp__rider__safe_delete` | `mcp__rider__analyze_calls` check then delete |
