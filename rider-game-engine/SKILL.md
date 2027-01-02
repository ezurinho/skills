---
name: rider-game-engine
description: Use when inspecting or controlling Unity or Unreal Engine projects in JetBrains Rider, including Unity profiler frames, Unreal Python execution, blueprint node import/export, and scene/actor inspections.
---

# Rider Game Engine Skill

Use this skill when developing or debugging Unity or Unreal Engine projects within JetBrains Rider. Covers frame profiling, blueprint automation, scene inspection, actor spawning, and engine logging.

---

## When to Use

- **Unity**: Analyzing profiler frames, frame overview data, and performance statistics
- **Unreal Engine**: Running Unreal Python scripts, retrieving engine logs, triggering play sessions, importing/exporting blueprint nodes
- **Game Engine Shared**: Searching game assets, checking class hierarchies, inspecting asset properties, capturing viewport screenshots

---

## Step-by-Step Workflow

### Unity Profiler
- **Analyze Frames**: `mcp__rider__analyzeFrames`
- **Get Frame Detail**: `mcp__rider__getFrame`
- **Get Engine Overview**: `mcp__rider__getOverview`

### Unreal Engine
- **Execute Python Script**:
  ```json
  {
    "command": "ue_execute_python --script \"import unreal; unreal.log('Automation task running')\""
  }
  ```
- **Retrieve Engine Logs**: `mcp__rider__ue_get_logs`
- **Play / Stop Session**: `mcp__rider__ue_play`
- **Export / Import Blueprints**: `mcp__rider__ue_export_blueprint_nodes`, `mcp__rider__ue_import_blueprint_nodes`

### Asset & Viewport Inspection
- **Search Assets**: `mcp__rider__search_assets --query \"PlayerCharacter\"`
- **Asset Properties**: `mcp__rider__get_asset_properties --assetPath \"/Game/Characters/Player\"`
- **Take Viewport Screenshot**: `mcp__rider__take_screenshot`
- **Spawn Actor**: `mcp__rider__spawn_actor --actorClass \"BP_Enemy_C\"`

---

## Tool Reference

| Category | Tool |
|---|---|
| Unity Profiler | `mcp__rider__analyzeFrames`, `mcp__rider__getFrame`, `mcp__rider__getOverview` |
| Unreal Automation | `mcp__rider__ue_execute_python`, `mcp__rider__ue_get_logs`, `mcp__rider__ue_play` |
| Unreal Blueprints | `mcp__rider__ue_export_blueprint_nodes`, `mcp__rider__ue_import_blueprint_nodes` |
| Engine Assets | `mcp__rider__search_assets`, `mcp__rider__get_asset_properties`, `mcp__rider__get_class_hierarchy` |
| Viewport & Scene | `mcp__rider__take_screenshot`, `mcp__rider__spawn_actor`, `mcp__rider__viewport_camera` |
