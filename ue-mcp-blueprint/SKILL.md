---
name: ue-mcp-blueprint
description: Guide AI through MCP-based Blueprint, Widget, and Gameplay operations in Unreal Engine. Use when the user asks to create/edit Blueprints, add nodes, build UI widgets, set up gameplay logic, or perform any UE editor operation via MCP tools.
---

# UE MCP Blueprint 操作指南

通过 `ue-editor-mcp` 的 Action 操作 Unreal Engine 编辑器。本 Skill 提供具体的操作流程和参数知识。

## 核心工作流

所有 MCP 操作遵循三步模式：

```
1. ue_actions_search("关键词")     → 发现可用 Action
2. ue_actions_schema("action.id")  → 确认参数结构
3. ue_actions_run / ue_batch       → 执行操作
```

## 一、蓝图创建与编辑

### 创建蓝图

```json
ue_batch({
  "actions": [
    {"action_id": "blueprint.create", "params": {"name": "BP_MyActor", "parent_class": "Actor", "path": "/Game/Blueprints"}},
    {"action_id": "blueprint.add_component", "params": {"blueprint_name": "BP_MyActor", "component_type": "StaticMeshComponent", "component_name": "Mesh"}},
    {"action_id": "blueprint.compile", "params": {"blueprint_name": "BP_MyActor"}}
  ]
})
```

### 读取蓝图（修改前必做）

- 概览：`blueprint.get_summary` → 变量、函数、组件、父类、编译状态
- 完整快照：`blueprint.describe_full` → 包含所有图的节点拓扑
- 单图详情：`graph.describe_enhanced` → 含完整 PinType、变量引用追踪

### 变量操作

| 操作 | Action | 关键参数 |
|------|--------|---------|
| 创建 | `variable.create` | `blueprint_name`, `variable_name`, `variable_type`（Boolean/Int/Float/String/Vector/Rotator/Transform/UObject类名）|
| 删除 | `variable.delete` | `blueprint_name`, `variable_name` |
| 重命名 | `variable.rename` | `blueprint_name`, `old_name`, `new_name`（自动更新引用）|
| 设默认值 | `variable.set_default` | `blueprint_name`, `variable_name`, `default_value` |
| 设元数据 | `variable.set_metadata` | `blueprint_name`, `variable_name`, `category`, `tooltip`, `instance_editable`, `replicated` |
| 添加局部变量 | `variable.add_local` | `blueprint_name`, `function_name`, `variable_name`, `variable_type` |
| Getter 节点 | `variable.add_getter` | `blueprint_name`, `variable_name`, 可选 `owner_class` |
| Setter 节点 | `variable.add_setter` | `blueprint_name`, `variable_name`, 可选 `owner_class` |

### 函数操作

| 操作 | Action | 关键参数 |
|------|--------|---------|
| 创建 | `function.create` | `blueprint_name`, `function_name`, inputs/outputs 数组 |
| 删除 | `function.delete` | `blueprint_name`, `function_name` |
| 重命名 | `function.rename` | `blueprint_name`, `old_name`, `new_name` |
| 调用 | `function.call` | `blueprint_name`, `function_name` |

## 二、图节点操作（推荐使用 Patch）

### graph.apply_patch — 声明式批量修改（首选方式）

单次提交一个 patch 文档，包含所有操作，自动编译：

```json
ue_actions_run({
  "action_id": "graph.apply_patch",
  "params": {
    "blueprint_name": "BP_MyActor",
    "graph_name": "EventGraph",
    "ops": [
      {"op": "add_node", "id": "evt", "node_type": "Event", "event_name": "BeginPlay"},
      {"op": "add_node", "id": "print", "node_type": "FunctionCall",
       "function_name": "PrintString", "target_class": "KismetSystemLibrary",
       "defaults": {"InString": "Hello!"}, "pos_x": 400, "pos_y": 0},
      {"op": "connect", "from": {"node": "evt", "pin": "then"}, "to": {"node": "print", "pin": "execute"}},
      {"op": "set_pin_default", "node": "print", "pin": "bPrintToScreen", "value": "true"}
    ]
  }
})
```

### Patch 支持的 op 类型

| op | 用途 | 必需参数 |
|----|------|---------|
| `add_node` | 创建节点 | `id`（临时ID）, `node_type`, 以及类型相关参数 |
| `remove_node` | 删除节点 | `node`（临时ID/GUID/`$last_node`）|
| `connect` | 连线 | `from: {node, pin}`, `to: {node, pin}` |
| `disconnect` | 断线 | `node`, `pin` |
| `set_pin_default` | 设置引脚默认值 | `node`, `pin`, `value` |
| `add_variable` | 添加变量 | `name`, `type` |
| `set_variable_default` | 设置变量默认值 | `name`, `value` |
| `set_node_property` | 设置节点属性 | `node`, `property`, `value` |

### node_type 可选值

`Event`, `CustomEvent`, `FunctionCall`, `Branch`, `VariableGet`, `VariableSet`, `Cast`, `Self`, `Reroute`, `MacroInstance`

- **VariableGet / VariableSet**：可选 `owner_class` 参数，指定后创建外部成员节点（带 Target pin）
- **Cast**：`class_name` 支持 `AMyCharacter`、`MyCharacter`、`/Script/MyGame.MyCharacter` 等格式

### 单独添加节点（非 Patch 方式）

| 节点类型 | Action |
|---------|--------|
| 事件 | `node.add_event`（BeginPlay, Tick 等）|
| 函数调用 | `node.add_function_call` |
| 分支 | `node.add_branch` |
| 类型转换 | `node.add_cast` |
| 宏（循环等） | `node.add_macro`（ForEachLoop, ForLoop, DoOnce, Gate）|
| 序列 | `node.add_sequence` |
| Switch | `node.add_switch_int` / `node.add_switch_string` |
| Make/Break 结构体 | `node.add_make_struct` / `node.add_break_struct` |
| SpawnActor | `node.add_spawn_actor` |
| 增强输入 | `node.add_enhanced_input_action` |
| 获取子系统 | `node.add_get_subsystem` |
| 获取自身 | `node.add_self_reference` |
| 组件引用 | `node.add_component_reference` |

## 三、Widget / UMG 操作

### 创建 Widget 完整流程

```json
ue_batch({
  "actions": [
    {"action_id": "widget.create", "params": {"widget_name": "WBP_HUD"}},
    {"action_id": "widget.add_component", "params": {"widget_name": "WBP_HUD", "component_type": "VerticalBox", "component_name": "RootBox"}},
    {"action_id": "widget.add_component", "params": {"widget_name": "WBP_HUD", "component_type": "TextBlock", "component_name": "TitleText", "text": "Score", "font_size": 24}},
    {"action_id": "widget.add_child", "params": {"widget_name": "WBP_HUD", "child_name": "TitleText", "parent_name": "RootBox"}}
  ]
})
```

### 支持的组件类型

TextBlock, Button, Image, Border, Overlay, HorizontalBox, VerticalBox, Slider, ProgressBar, ComboBoxString 等

### Widget 读取

- `widget.get_tree` — 完整层级树（含 slot、render transform）
- `widget.list_components` — 组件列表

## 四、关卡与 Actor 操作

| 操作 | Action |
|------|--------|
| 列出所有 Actor | `editor.get_actors` |
| 搜索 Actor | `editor.find_actors` |
| 生成 Actor | `editor.spawn_actor` |
| 删除 Actor | `editor.delete_actor` |
| 设置 Transform | `editor.set_actor_transform`（location: [X,Y,Z], rotation: [Pitch,Yaw,Roll]）|
| 设置属性 | `editor.set_actor_property` |
| 读取属性 | `editor.get_actor_properties` |
| Outliner 树 | `editor.get_outliner_tree` |

## 五、材质操作

| 操作 | Action |
|------|--------|
| 创建材质 | `material.create` |
| 简单颜色材质 | `blueprint.create_colored_material` |
| 添加表达式节点 | `material.add_expression` |
| 应用到 Actor | `material.apply_to_actor` |
| 后处理体积 | `material.create_post_process_volume` |

## 六、编辑器工具

| 操作 | Action |
|------|--------|
| 列出资产 | `editor.list_assets` |
| 重命名资产 | `editor.rename_assets` |
| 打开资产编辑器 | `editor.open_asset_editor` |
| 全部保存 | `editor.save_all` |
| Diff（版本控制） | `editor.diff_against_depot` |

## 七、常见错误与解决

| 错误 | 原因 | 解决 |
|------|------|------|
| `Blueprint 'X' not found` | 路径或名称错误 | `editor.list_assets` 查找 |
| `Node 'X' not found` | GUID 过期 | `graph.find_nodes` 重新获取 |
| `Unknown component_type` | 不支持的组件类型 | `ue_actions_schema("widget.add_component")` 查看支持列表 |
| `Unknown action` | action_id 不存在 | `ue_actions_search` 搜索正确 ID |
| 节点堆叠在 [0,0] | 未指定位置 | 添加节点时设置 `pos_x`/`pos_y`，或用 `layout.auto_blueprint` |

## 八、验证清单

每次蓝图操作完成后，按以下顺序验证：

1. `blueprint.compile` — 编译通过？
2. `blueprint.describe_full` — 结构符合预期？
3. `ue_logs_tail(source="editor", n=20)` — 有无警告/错误？

## 九、常用蓝图函数白名单（function_name → target_class）

白名单内可直接用于 `node.add_function_call` 或 `graph.apply_patch`，无需搜索确认。

**KismetSystemLibrary**: PrintString, Delay, SetTimerByFunctionName, SetTimerByEvent, ClearTimer, IsValid, DoesImplementInterface, GetDisplayName, LineTraceSingle, SphereTraceSingle, BoxTraceSingle

**GameplayStatics**: GetPlayerController, GetPlayerCharacter, GetPlayerPawn, GetGameMode, GetGameState, GetGameInstance, GetActorOfClass, GetAllActorsOfClass, GetAllActorsWithTag, SpawnEmitterAtLocation, PlaySoundAtLocation, ApplyDamage, ApplyPointDamage, ApplyRadialDamage, ProjectWorldLocationToScreen, SetGlobalTimeDilation, BeginDeferredActorSpawnFromClass, FinishSpawningActor

**KismetMathLibrary**: MakeRotFromX, FindLookAtRotation, Lerp, FClamp, RandomFloatInRange, RandomIntegerInRange, VectorLength, GetForwardVector

**WidgetBlueprintLibrary**: CreateWidget, SetInputMode_GameOnly

白名单外 → 先 `ue_actions_search` 或 grep 引擎头文件确认 function_name 和 target_class。

## 十、常见 Pin 名称速查

通用执行引脚：输入 `execute`，输出 `then`。以下列出非标准 pin：

- **Branch**: in=`Condition` | out=`True`, `False`
- **Sequence**: out=`then 0`, `then 1`, `then 2`...
- **ForEachLoop**: in=`Array` | out=`LoopBody`, `Array Element`, `Array Index`, `Completed`
- **ForLoop**: in=`FirstIndex`, `LastIndex` | out=`LoopBody`, `Index`, `Completed`
- **Delay**: in=`Duration` | out=`Completed`
- **PrintString**: in=`InString`, `bPrintToScreen`, `bPrintToLog`, `TextColor`, `Duration`
- **SpawnActorFromClass**: in=`Class`, `SpawnTransform`, `CollisionHandlingOverride`, `Owner` | out=`ReturnValue`
- **SetTimerByFunctionName**: in=`Object`, `FunctionName`, `Time`, `bLooping` | out=`ReturnValue`
- **Cast**: in=`Object` | out=`CastFailed`, `As [ClassName]`
- **Gate**: in=`Open`, `Close`, `Toggle`, `StartClosed`
- **DoOnce**: in=`Reset` | out=`Completed`
- **FlipFlop**: out=`A`, `B`, `IsA`
- **IsValid (exec)**: in=`InputObject` | out=`Is Valid`, `Is Not Valid`
- **SwitchOnInt**: in=`Selection` | out=`0`, `1`..., `Default`
- **LineTraceSingle**: in=`Start`, `End`, `TraceChannel` | out=`ReturnValue`, `OutHit`

不在此表中的 pin → 连线失败时 `graph.get_node_pins` 获取正确名称。
