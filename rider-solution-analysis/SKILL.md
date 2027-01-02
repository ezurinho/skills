---
name: rider-solution-analysis
description: Use when analyzing the architecture, project references, dependencies, and build state across a .NET solution in Rider. Inspects project dependency graphs, solution modules, lint issues, and triggers background solution builds.
---

# Rider Solution Analysis Skill

Use this skill to inspect and analyze high-level solution architecture, dependency graphs between projects, solution project listings, and background solution builds via JetBrains Rider.

---

## When to Use

- Discovering all projects and modules contained within a `.sln` or workspace
- Inspecting project dependency graphs and inter-project references
- Triggering and monitoring asynchronous solution-wide builds (`build_solution_start`, `build_solution_state`)
- Running solution-wide lint and static analysis inspections across multiple files

---

## Step-by-Step Workflow

### Step 1 — Detect Repository Root & Solution

```bash
git rev-parse --show-toplevel
```

Identify the root folder containing the target solution (`.sln` / `.slnx`).

### Step 2 — Choose the Analysis Operation

#### 2.1 Get Solution Projects
Lists all projects contained in the loaded solution:

```json
{
  "command": "get_solution_projects --rootFolder \"/path/to/solution\""
}
```

#### 2.2 Get Project Dependencies
Analyzes project dependencies and references for a specific project:

```json
{
  "command": "get_project_dependencies --projectPath \"/path/to/solution/src/Api/Api.csproj\" --rootFolder \"/path/to/solution\""
}
```

#### 2.3 Start Solution Build
Triggers an asynchronous background build inside Rider:

```json
{
  "command": "build_solution_start --rootFolder \"/path/to/solution\""
}
```

#### 2.4 Check Solution Build State
Checks status, compilation errors, and progress of the active build:

```json
{
  "command": "build_solution_state --rootFolder \"/path/to/solution\""
}
```

#### 2.5 Collect Solution Lint Files
Collects static analysis, warnings, and code smell issues across files:

```json
{
  "command": "collectLintFiles --rootFolder \"/path/to/solution\""
}
```

---

## Tool Reference

| Objective | Tool | Fallback |
|---|---|---|
| List solution projects | `mcp__rider__get_solution_projects` | `dotnet sln list` |
| Inspect project dependencies | `mcp__rider__get_project_dependencies` | Read `.csproj` ProjectReference tags |
| Trigger background build | `mcp__rider__build_solution_start` | `dotnet build` in background |
| Check build status | `mcp__rider__build_solution_state` | Monitor build process output |
| Solution-wide lint issues | `mcp__rider__collectLintFiles` | `dotnet format --verify-no-changes` |
