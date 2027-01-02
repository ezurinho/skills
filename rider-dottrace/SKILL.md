---
name: rider-dottrace
description: Use when analyzing performance profiling snapshots, call trees, hotspots, and execution timelines in JetBrains Rider via dotTrace.
---

# Rider dotTrace Skill

Use this skill to inspect performance snapshots, call trees, CPU bottlenecks, execution timelines, and trace events captured by JetBrains dotTrace.

---

## When to Use

- Investigating performance bottlenecks, latency spikes, or CPU spikes in .NET code
- Inspecting call trees and hottest execution paths from profiling snapshots
- Viewing timeline events and thread allocation profiles
- Reading structured performance reports inside Rider

---

## Step-by-Step Workflow

### Step 1 — Open Profiling Report

Open or load an existing dotTrace profiling snapshot (`.dtp`):

```json
{
  "command": "dotTraceOpenReport --snapshotPath \"/path/to/snapshot.dtp\""
}
```

### Step 2 — Analyze Call Tree & Hotspots

Query the call tree to identify functions taking the highest percentage of execution time:

```json
{
  "command": "dotTraceGetCallTree --snapshotPath \"/path/to/snapshot.dtp\""
}
```

### Step 3 — Inspect Timeline & Events

Retrieve timeline information and trace events:

```json
{
  "command": "dotTraceGetTimeline --snapshotPath \"/path/to/snapshot.dtp\""
}
```

```json
{
  "command": "dotTraceGetTimelineEvents --snapshotPath \"/path/to/snapshot.dtp\""
}
```

---

## Tool Reference

| Objective | Tool | Fallback |
|---|---|---|
| Open profiling snapshot | `mcp__rider__dotTraceOpenReport` | JetBrains dotTrace standalone viewer |
| Inspect top call tree / hotspots | `mcp__rider__dotTraceGetCallTree` | Manual profiler review / BenchmarkDotNet |
| View execution timeline | `mcp__rider__dotTraceGetTimeline` | PerfView / dotnet-trace |
