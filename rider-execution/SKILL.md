---
name: rider-execution
description: Use when discovering, configuring, and executing IDE Run Configurations in JetBrains Rider, such as running Web APIs, microservices, background workers, or custom build/launch tasks.
---

# Rider Execution Skill

Use this skill to inspect and launch JetBrains Rider Run Configurations. Run Configurations define how projects, executables, compound services, and launch profiles run within the IDE environment.

---

## When to Use

- Discovering available launch profiles and run configurations in the solution
- Starting an API host, ASP.NET Core server, or microservice configured in Rider
- Running specific execution profiles with pre-configured environment variables and working directories

---

## Step-by-Step Workflow

### Step 1 — Detect Solution Root

```bash
git rev-parse --show-toplevel
```

### Step 2 — List Available Run Configurations

Call `mcp__rider__get_run_configurations` to inspect available profiles:

```json
{
  "command": "get_run_configurations --rootFolder \"/path/to/solution\""
}
```

Returns profile names, types (.NET Project, Compound, Docker, etc.), and configuration targets.

### Step 3 — Execute a Run Configuration

Run the desired configuration by name:

```json
{
  "command": "execute_run_configuration --name \"Api: https\" --rootFolder \"/path/to/solution\""
}
```

---

## Tool Reference

| Objective | Tool | Fallback |
|---|---|---|
| List run configurations | `mcp__rider__get_run_configurations` | Read `.idea/runConfigurations` or `launchSettings.json` |
| Execute run configuration | `mcp__rider__execute_run_configuration` | `dotnet run --project <path>` via Bash |
