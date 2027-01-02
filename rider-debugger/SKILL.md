---
name: rider-debugger
description: Use when debugging .NET applications in JetBrains Rider, including setting/clearing breakpoints, stepping, evaluating C# expressions, inspecting stack traces, attaching to running processes, and capturing memory dumps.
---

# Rider Debugger Skill

Use this skill to interact with Rider's interactive debugger engine. Enables setting breakpoints, controlling debug execution, evaluating expressions at runtime, inspecting call stacks and thread states, attaching to active processes, and capturing memory dumps.

---

## When to Use

- Investigating runtime exceptions or complex bugs where static analysis is insufficient
- Inspecting runtime variable state or evaluating C# expressions during execution
- Setting conditional breakpoints before launching or attaching to a process
- Attaching to a running .NET process or capturing diagnostic memory dumps

---

## Step-by-Step Workflow

### Step 1 — Detect Solution Root & Target File

```bash
git rev-parse --show-toplevel
```

### Step 2 — Breakpoint Management

Set a breakpoint at a specific line in a source file:

```json
{
  "command": "set_breakpoint --filePath \"/path/to/File.cs\" --line 85 --rootFolder \"/path/to/solution\""
}
```

### Step 3 — Start or Attach to Session

#### Start a New Debug Session
```json
{
  "command": "start_debugger_session --rootFolder \"/path/to/solution\""
}
```

#### Attach to an Existing Process
```json
{
  "command": "attach_to_process --processId 12345 --rootFolder \"/path/to/solution\""
}
```

### Step 4 — Execution Control & Inspection

#### Step / Pause / Resume
```json
{
  "command": "control_session --action \"step_over\""
}
```
Available actions: `resume`, `pause`, `step_over`, `step_into`, `step_out`, `stop`.

#### Run to Line
```json
{
  "command": "run_to_line --filePath \"/path/to/File.cs\" --line 102"
}
```

#### Evaluate Expression
Evaluate arbitrary C# expressions within the current frame context:

```json
{
  "command": "evaluate_expression --expression \"request.Items.Count()\""
}
```

#### Inspect Call Stack & Frame Values
```json
{
  "command": "get_stack"
}
```

```json
{
  "command": "get_frame_values --frameIndex 0"
}
```

#### Memory Dump
Capture a process memory snapshot for diagnostic analysis:

```json
{
  "command": "memoryDump --processId 12345 --outputPath \"/tmp/dump.dmp\""
}
```

---

## Tool Reference

| Objective | Tool | Fallback |
|---|---|---|
| Set breakpoint | `mcp__rider__set_breakpoint` | IDE manual breakpoint |
| Start debug session | `mcp__rider__start_debugger_session` | CLI execution with logs |
| Control debug execution | `mcp__rider__control_session` | IDE UI controls |
| Step to line | `mcp__rider__run_to_line` | IDE UI |
| Evaluate expression | `mcp__rider__evaluate_expression` | Logging output |
| Inspect stack trace | `mcp__rider__get_stack` | Exception stack trace |
| Inspect frame locals | `mcp__rider__get_frame_values` | Logging / console |
| Attach to process | `mcp__rider__attach_to_process` | `dotnet-trace` / `dotnet-dump` |
| Capture memory dump | `mcp__rider__memoryDump` | `dotnet-dump collect` |
