---
name: soul-link-dialogue-quest
description: |
  当需要为 Soul Link 项目在 Unreal Engine 5 中实现 NPC 对话树、任务系统（主线/支线）、
  任务日志或对话 UI 时使用此技能。
---

# Soul Link 对话与任务系统

所有 NPC 对话和任务系统实现均使用此技能。

## 路由边界

- 当任务涉及对话树、任务链、NPC 交互或任务日志 UI 时，使用此技能。
- 对于 UI/UMG 布局实现（对话面板、任务日志控件），路由到 `ue-ui-umg-slate`。
- 对于角色交互触发器体积，路由到 `soul-link-level-blockout`。

## 必读参考资料

在生成对话/任务代码之前，请先阅读：
- [references/dialogue-system.md](references/dialogue-system.md)
- [references/quest-structure.md](references/quest-structure.md)
- [references/quest-log-ui.md](references/quest-log-ui.md)

## 核心立场

- 将对话实现为数据驱动系统：使用对话资产（UDataAsset）而非硬编码字符串。
- 支持分支对话：玩家选择影响 NPC 回应和任务状态。
- 任务系统支持主线任务（主线剧情）和支线任务（可选内容）。
- 任务状态机：锁定 → 可接取 → 进行中 → 已完成 →（任务后对话）。
- 对话和任务状态通过 `USoulLinkGameInstance` 或存档系统持久化保存。

## 质量准则

- 对话节点支持：说话者台词、玩家选择、NPC 回应、任务给予者/完成者、条件检查。
- 任务目标采用模块化设计：与NPC对话、到达地点、击败敌人、收集物品、交互物体。
- 任务奖励可编写脚本（经验值、物品、解锁、剧情标记）。
- 对话可以设置和检查 StoryFlag 值来控制内容解锁。
- 所有对话文本存储在 DataTable 中，便于本地化。

## 自检清单

- 主线任务链能否仅通过对话从头到尾完成？
- 支线任务能否独立于主线任务被接取、推进和完成？
- 任务目标在任务中途变化时，任务日志 UI 能否正确更新？
- 对话条件是否使用 GameplayTags 而非硬编码 ID？

## 附带的工具

无附带脚本。
