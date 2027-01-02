---
name: gameplay-design-orchestrator
description: 当游戏创意仍处于完整规格说明的上游阶段，需要顶层的游戏玩法设计流程时使用： 锁定方向、按序执行阶段，并整合为一个游戏玩法设计包。 这是全新游戏设计工作的常规入口。不适用于非游戏产品设计或直接实现。
---

# 游戏玩法设计编排器

将此技能用作游戏玩法设计的上游控制层。

## 目标

产出恰好一份《游戏玩法设计包》，而非松散的自由讨论。

设计包必须：
- 包含一个真实可重复乐趣的假设
- 遵守目标规模和产品裁剪
- 结构足够严谨，可供 `$game-design-spec` 及后续实现工具使用

起草前请阅读以下内容：
- [references/pipeline.md](references/pipeline.md)
- [references/output-schema.md](references/output-schema.md)
- [references/scale-rules.md](references/scale-rules.md)
- [references/anti-patterns.md](references/anti-patterns.md)
- [references/handoff-contract.md](references/handoff-contract.md)
- [references/selection-rules.md](references/selection-rules.md)
- [references/iteration-rules.md](references/iteration-rules.md)

## 路由边界

- 将此技能用于游戏设计探索、方向锁定和游戏玩法设计包的整合。
- 如果任务是非游戏产品、SaaS 功能、工作流工具或轻度游戏化的产品界面，请路由到 `$product-design-orchestrator` 或 `$product-design-spec`。
- 如果任务已经是对可玩网页游戏的实现或迭代，请在设计包或完整规格说明就绪后路由到 `$develop-web-game`。
- 如果任务是在设计锁定后的高保真游戏 UI 实现，请路由到 `$frontend-skill`。
- 如果任务是在风格锚点和资产合同锁定后的位图资产生成，请路由到 `$imagegen` 或选定的外部资产工具路径。
- 不要将下游的 `gameplay-*` 阶段技能视为新任务的常规自由入口技能。它们是本编排器控制下的内部阶段。

## 流程

按以下顺序执行工作：

1. 使用 `$gameplay-input-normalizer` 将原始输入转换为稳定的设计约束。
2. 在本技能内部生成 2-3 个候选方向，并恰好选择一个最强方向。
3. 使用 `$gameplay-fantasy-loop-designer` 锁定玩家承诺和循环结构。
4. 使用 `$gameplay-pacing-and-structure` 锁定时间层级的节奏和重玩吸引力。
5. 使用 `$gameplay-world-and-narrative-weaver` 在已验证的循环之上包装身份、冲突和成长弧线。
6. 使用 `$gameplay-system-weaver-and-scope-cutter` 定义系统网络、资源流动、MVP 保留清单和裁剪清单。
7. 使用 `$gameplay-coding-handoff-compiler` 将设计包编译为可供编码使用的结构。
8. 将所有输出合并为一份《游戏玩法设计包》并验证。

本仓库在编排器之下包含六个下游游戏玩法阶段技能。
一旦正式流程启动，所有六个下游阶段均为强制性步骤。
正常情况下不得跳过、并行化或挑拣其中任何环节。

该顺序是依赖顺序，而非禁止迭代。
如果后续阶段暴露出真实的上游缺陷，请显式回环、记录原因、修订上游阶段，然后继续向前推进。
不要在下游添加补偿性复杂度来默默修补上游缺陷。

## 硬性规则

- 从玩家承诺出发，而非从系统出发。
- 从身份、冲突和可重复行为出发，而非从主题皮肤出发。
- 在扩展机制之前锁定目标规模。
- 在本技能锁定方向、目标规模和上游约束之前，不允许任何下游游戏玩法阶段启动。
- 本技能进入正式阶段链后，必须按顺序驱动所有六个下游游戏玩法阶段技能。
- 仅当本编排器已有现成的设计包，且用户明确要求重新审视某一个确切阶段时，才允许孤立的单阶段修订。
- 每个次要系统都必须服务于核心循环，否则就应被裁剪。
- 每个叙事节拍都必须改变压力、目标或奖励预期。
- 始终包含首版本的裁剪边界。
- 始终以可供编码使用的结构收尾，而非仅有设计描述。
- 被丢弃的方向保留在评审笔记中，不要出现在设计包正文中。
- 在评审笔记中记录重大回环，注明触发阶段、失败信号、所做的更改以及新选择更强的理由。

## 输出合同

使用 `references/output-schema.md` 中的模式产出恰好一份《游戏玩法设计包》。
该设计包是 `$game-design-spec` 唯一认可的上游输入。

一旦创建，请保留规范 ID：
- `SYS-*`
- `RES-*`
- `FML-*`
- `CFG-*`
- `VAR-*`

不要在下游重命名它们。

## 附带工具

- `python scripts/bootstrap_gameplay_package.py --game-name "<name>" --outdir "<dir>"`
- `python scripts/validate_gameplay_package.py "<markdown-file>"`
- `python scripts/validate_gameplay_package.py --package-dir "<dir>"`

在将设计包移交给 `$game-design-spec` 之前进行验证。

## 交接

当设计包完成后，将其作为主要真相源移交给 `$game-design-spec`。
使用 `references/handoff-contract.md` 中定义的固定下游映射。
