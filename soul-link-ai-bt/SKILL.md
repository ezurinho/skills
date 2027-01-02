---
name: soul-link-ai-bt
description: |
  当需要为 Soul Link 项目在 Unreal Engine 5 中实现敌方 AI 行为树、Blackboard 键、
  AI 控制器或感知系统时使用此技能。
---

# Soul Link AI 行为树

在 Soul Link 项目中实现所有敌方 AI 行为树时使用此技能。

## 路由边界

- 当任务涉及 AI 行为树、Blackboard、装饰器、服务或任务节点时使用此技能。
- 对于非 AI 专用的通用 UE5 C++ 游戏逻辑代码，请路由到 `soul-link-ue5-impl` 或 `unreal-cpp-gameplay`。
- 对于 AI 角色的动画相关需求，请路由到 `ue-animation-system`。

## 必读参考

在生成 AI 代码之前请阅读：
- [references/bt-architecture.md](references/bt-architecture.md)
- [references/enemy-types.md](references/enemy-types.md)
- [references/perception-setup.md](references/perception-setup.md)

## 核心立场

- 使用 UE5 的 BehaviorTree + Blackboard 系统配合 AIController 实现 AI。
- 使用 AI Perception 组件处理感官输入（视觉、听觉、伤害）。
- 通过不同的 BehaviorTree 资产定义敌人行为变体，而非复制 C++ 逻辑。
- 保持 Blackboard 键最小化并有良好的文档说明。
- 使用 Decorator 进行条件检查，Service 进行周期性更新，Task 执行原子操作。

## 质量准则

- 每种敌人类型恰好有一个 AIController 类、一个 Blackboard 资产和一个 BehaviorTree 资产。
- Blackboard 键尽可能使用项目的 `FGameplayTag` 约定。
- 感知刺激在 AIController 的 `OnTargetPerceptionUpdated` 中处理。
- 行为树保持浅层（最多 4-5 层深度）以保证可读性。
- BTTask 节点是原子化的：一个任务 = 一个动作。

## 自检清单

- AI 是否遵循灵魂链接机制（例如，被链接的敌人是否联动反应）？
- 是否有清晰的状态划分：待机 → 警觉 → 战斗 → 调查 → 返回？
- Decorator 条件是共享（可复用）还是在多个树中重复定义？
- 感知配置是否与敌人类型的设定（lore-accurate）感官相匹配？

## 捆绑工具

没有捆绑脚本。
