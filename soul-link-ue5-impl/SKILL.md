---
name: soul-link-ue5-impl
description: |
  当 execution-plan.json 中的某个任务已准备好进行 Soul Link 项目的 UE5 C++ 实现时，
  或者编写必须遵循 Soul Link 项目架构、类层次结构和编码约定的新 Unreal Engine 5 C++ 代码时使用此技能。
---

# Soul Link UE5 实现

将此技能作为 Soul Link 项目的主要 UE5 C++ 实现桥接。

## 路由边界

- 这是所有 Soul Link UE5 C++ 代码的**中心实现技能**。
- 在 `game-design-execution-runner` 从 `execution-plan.json` 生成可运行的实现任务后使用此技能。
- 对于动画特定工作（AnimBlueprint、蒙太奇），请在内部路由到 `ue-animation-system`。
- 对于 UI/UMG 工作（HUD、菜单、对话 UI），请在内部路由到 `ue-ui-umg-slate`。
- 对于模块/构建配置（Build.cs、.uproject），请在内部路由到 `ue-module-build-system`。
- 对于通用 UE5 C++ 游戏逻辑模式，请在内部路由到 `unreal-cpp-gameplay`。
- 不要用于游戏设计、规格说明编写或计划生成。

## 必读参考

在生成代码之前请阅读：
- [references/class-hierarchy.md](references/class-hierarchy.md)
- [references/project-structure.md](references/project-structure.md)
- [references/mechanics-map.md](references/mechanics-map.md)
- [references/coding-conventions.md](references/coding-conventions.md)
- [references/execution-adapter.md](references/execution-adapter.md)

## 核心立场

- 读取当前的 `execution-plan.json` 和 `execution-run-state.json` 以了解下一个任务。
- 将每个游戏设计系统 ID（`SYS-*`）映射到其对应的 C++ 模块和类。
- 生成遵循 Soul Link 类层次结构和编码约定的 UE5 C++ 代码。
- 使用 GameplayTags 进行运行时状态查询，使用 EnhancedInput 处理玩家输入，在适当的地方使用 GameplayAbilitySystem。
- 输出完整、可编译的 `.h` 和 `.cpp` 文件，包含正确的包含路径和模块依赖。

## 类命名约定

| 前缀 | 类型 | 示例 |
|--------|------|---------|
| `ASoulLink` | ACharacter / APawn | `ASoulLinkCharacter` |
| `USoulLink` | UActorComponent | `USoulLinkComponent` |
| `USoulLink` | UObject（非组件） | `USoulLinkGameInstance` |
| `FSoulLink` | 结构体 | `FSoulLinkHandle` |
| `ESoulLink` | 枚举 | `ESoulLinkState` |
| `USoulLinkAnim` | AnimInstance | `USoulLinkAnimInstance` |
| `USoulLinkBT` | BehaviorTree 节点 | `USoulLinkBTDecorator_CheckLink` |
| `USoulLinkTask` | GameplayTask / BTTask | `USoulLinkBTTask_FindTarget` |

## 质量准则

- 每个生成的 `.h` 文件必须包含正确的 `GENERATED_BODY()` 和 UCLASS/USTRUCT/UPROPERTY 宏。
- 对另一个 Soul Link 模块的每个依赖都必须在模块的 `Build.cs` 中声明。
- 简单 C++ 函数能满足需求时不要生成 Blueprint 函数库。
- 对暴露给 Blueprint 的持久对象引用使用 `const TObjectPtr<UObject>`（UE5 推荐方式）。
- 当标签集合可能增长时，使用 `FGameplayTag` 标记游戏逻辑状态，而非原始枚举。

## 自检清单

- 每个生成的类/结构体是否都能追溯到游戏设计规格说明中的某个系统 ID？
- 代码是否可独立编译（正确的包含路径、模块依赖、导出宏）？
- EnhancedInput 动作绑定是否在 `SetupPlayerInputComponent` 中完成？
- GameplayTags 是否在项目标签表中声明，而非内联为 FName？

## 捆绑工具

没有捆绑脚本。此技能将代码生成委托给 AI 模型自身的 UE5 C++ 编写能力。
