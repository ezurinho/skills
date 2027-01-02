---
name: ue-statetree-smartobjects
description: Guide for UE5 StateTree and SmartObjects systems — AI behavior, NPC interaction, C++ Task/Evaluator authoring, and MCP blueprint wiring. Use when creating NPC AI behavior, StateTree Tasks/Conditions/Evaluators, SmartObject slots, or wiring these systems in Blueprints.
---

# UE5 StateTree + SmartObjects 开发指南

## 一、StateTree 核心概念

StateTree 是 UE5 的层级状态机框架，结合行为树的选择器逻辑与传统状态机的状态/转换。

```
StateTree
├── State: Idle          ← 父状态（Selector 或 Sequence）
│   ├── Evaluator        ← 每帧更新共享数据（如感知结果）
│   ├── Task: WaitIdle   ← 执行具体行为
│   └── Transition → Patrol  [条件: !bEnemyVisible]
├── State: Patrol
│   ├── Task: MoveAlongPath
│   └── Transition → Chase   [条件: bEnemyVisible]
└── State: Chase
    ├── Task: MoveToTarget
    └── Transition → Attack   [条件: DistToTarget < 150]
```

### 关键类型

| 类型 | 基类 | 职责 |
|------|------|------|
| Task | `FStateTreeTaskBase` | 执行具体行为（移动、播放动画等） |
| Evaluator | `FStateTreeEvaluatorBase` | 每帧更新共享上下文数据 |
| Condition | `FStateTreeConditionBase` | 转换条件判断 |
| Schema | `UStateTreeSchema` | 定义 StateTree 可访问的 Context 对象 |

---

## 二、C++ Task 编写模板

### 最小 Task 骨架

```cpp
// MyAITask.h
#pragma once
#include "StateTreeTaskBase.h"
#include "MyAITask.generated.h"

USTRUCT()
struct FMyAITaskInstanceData
{
    GENERATED_BODY()

    // 输入参数（在 StateTree 编辑器中绑定）
    UPROPERTY(EditAnywhere, Category = "Input")
    float Duration = 2.f;

    // 运行时状态
    float ElapsedTime = 0.f;
};

USTRUCT(DisplayName = "My AI Task")
struct FMyAITask : public FStateTreeTaskBase
{
    GENERATED_BODY()

    using FInstanceDataType = FMyAITaskInstanceData;

    virtual const UStruct* GetInstanceDataType() const override
    {
        return FMyAITaskInstanceData::StaticStruct();
    }

    virtual EStateTreeRunStatus EnterState(
        FStateTreeExecutionContext& Context,
        const FStateTreeTransitionResult& Transition) const override;

    virtual EStateTreeRunStatus Tick(
        FStateTreeExecutionContext& Context,
        const float DeltaTime) const override;

    virtual void ExitState(
        FStateTreeExecutionContext& Context,
        const FStateTreeTransitionResult& Transition) const override;
};
```

```cpp
// MyAITask.cpp
#include "MyAITask.h"

EStateTreeRunStatus FMyAITask::EnterState(
    FStateTreeExecutionContext& Context,
    const FStateTreeTransitionResult& Transition) const
{
    FMyAITaskInstanceData& Data = Context.GetInstanceData(*this);
    Data.ElapsedTime = 0.f;
    return EStateTreeRunStatus::Running;
}

EStateTreeRunStatus FMyAITask::Tick(
    FStateTreeExecutionContext& Context,
    const float DeltaTime) const
{
    FMyAITaskInstanceData& Data = Context.GetInstanceData(*this);
    Data.ElapsedTime += DeltaTime;

    if (Data.ElapsedTime >= Data.Duration)
    {
        return EStateTreeRunStatus::Succeeded;
    }
    return EStateTreeRunStatus::Running;
}

void FMyAITask::ExitState(
    FStateTreeExecutionContext& Context,
    const FStateTreeTransitionResult& Transition) const
{
    // 清理资源
}
```

### 返回值语义

| 返回值 | 含义 |
|--------|------|
| `Running` | 继续执行，下帧继续 Tick |
| `Succeeded` | 任务完成，触发 Succeeded 转换 |
| `Failed` | 任务失败，触发 Failed 转换 |

---

## 三、C++ Evaluator 编写模板

Evaluator 在 StateTree 激活期间每帧运行，用于更新共享数据（如感知结果）。

```cpp
USTRUCT()
struct FMyEvaluatorInstanceData
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, Category = "Output")
    bool bEnemyVisible = false;

    UPROPERTY(EditAnywhere, Category = "Output")
    float DistanceToEnemy = 0.f;
};

USTRUCT(DisplayName = "Enemy Perception Evaluator")
struct FMyEvaluator : public FStateTreeEvaluatorBase
{
    GENERATED_BODY()

    using FInstanceDataType = FMyEvaluatorInstanceData;

    virtual const UStruct* GetInstanceDataType() const override
    {
        return FMyEvaluatorInstanceData::StaticStruct();
    }

    virtual void Tick(
        FStateTreeExecutionContext& Context,
        const float DeltaTime) const override
    {
        FMyEvaluatorInstanceData& Data = Context.GetInstanceData(*this);
        // 更新感知数据...
        Data.bEnemyVisible = CheckLineOfSight(Context);
    }
};
```

---

## 四、Schema — 定义 Context 对象

Schema 决定 StateTree 能访问哪些外部对象（Actor、Component 等）。

```cpp
UCLASS()
class UMyAIStateTreeSchema : public UStateTreeSchema
{
    GENERATED_BODY()

public:
    virtual bool IsStructAllowed(const UScriptStruct* InScriptStruct) const override
    {
        return InScriptStruct->IsChildOf(FStateTreeTaskBase::StaticStruct())
            || InScriptStruct->IsChildOf(FStateTreeEvaluatorBase::StaticStruct())
            || InScriptStruct->IsChildOf(FStateTreeConditionBase::StaticStruct());
    }

    // Context 对象（在 StateTree 组件上绑定）
    UPROPERTY(EditAnywhere, Category = "Context")
    TObjectPtr<AAIController> AIController;

    UPROPERTY(EditAnywhere, Category = "Context")
    TObjectPtr<APawn> Pawn;
};
```

---

## 五、SmartObjects 核心概念

SmartObjects 把"可交互行为"从 Actor 中抽离，变成空间可查询的数据库。

### 组件配置（蓝图/C++）

```
Actor (椅子、掩体、道具...)
└── USmartObjectComponent
    └── SmartObjectDefinition (DA_SmartObject_Chair)
        ├── Slot 0
        │   ├── Tags: "Sit", "Rest"
        │   ├── User Tags Filter（哪类 Agent 可用）
        │   └── Behavior Definition（动画/行为数据）
        └── Slot 1 (可选多槽)
```

### C++ 查询与使用流程

```cpp
// 1. 获取子系统
USmartObjectSubsystem* SOSubsystem =
    USmartObjectSubsystem::GetCurrent(GetWorld());

// 2. 构建查询请求
FSmartObjectRequestFilter Filter;
Filter.BehaviorDefinitionClass = USmartObjectGameplayBehaviorDefinition::StaticClass();

FSmartObjectRequest Request(
    FBox(AgentLocation - FVector(500), AgentLocation + FVector(500)),
    Filter
);

// 3. 执行查询
FSmartObjectRequestResult Result = SOSubsystem->FindSmartObject(Request);

// 4. 认领 Slot
if (Result.IsValid())
{
    FSmartObjectClaimHandle ClaimHandle = SOSubsystem->Claim(Result);

    if (ClaimHandle.IsValid())
    {
        // 5. 使用（触发行为）
        SOSubsystem->Use(ClaimHandle, AgentActor);
        CachedClaimHandle = ClaimHandle;
    }
}

// 6. 完成后释放
SOSubsystem->Release(CachedClaimHandle);
```

---

## 六、蓝图集成（MCP 操作）

### 为 Actor 添加 SmartObject 组件

```json
ue_batch({
  "actions": [
    {"action_id": "blueprint.add_component",
     "params": {
       "blueprint_name": "BP_Chair",
       "component_type": "SmartObjectComponent",
       "component_name": "SmartObject"
     }}
  ]
})
```

### 在蓝图中使用 StateTree 组件

StateTree 通常挂在 AIController 或 Pawn 上：

```json
ue_batch({
  "actions": [
    {"action_id": "blueprint.add_component",
     "params": {
       "blueprint_name": "BP_MyAIController",
       "component_type": "StateTreeAIComponent",
       "component_name": "StateTreeComp"
     }}
  ]
})
```

---

## 七、调试技巧

### 运行时可视化

- 编辑器菜单 → **Window → StateTree Debugger**：实时查看状态机执行
- 控制台命令：`ai.debug.statetree 1` 开启屏幕调试信息

### 常见错误

| 错误 | 原因 | 解决 |
|------|------|------|
| Task 不出现在编辑器 | 未注册 `USTRUCT` 或模块未加载 | 检查 `Build.cs` 是否添加 `StateTreeModule`, `GameplayStateTreeModule` |
| Context 对象为空 | Schema 未正确配置 | 检查 StateTree 组件上的 Context 绑定 |
| SmartObject 查询无结果 | SmartObjectSubsystem 未初始化 | 确认关卡有 `ASmartObjectCollection` 或启用了自动收集 |
| Slot 无法认领 | Slot 已被占用或标签不匹配 | 检查 UserTagsFilter 和 Agent 的 GameplayTags |

### Build.cs 依赖

```csharp
PrivateDependencyModuleNames.AddRange(new string[]
{
    "StateTreeModule",
    "GameplayStateTreeModule",
    "SmartObjectsModule",
    "GameplayTags",
});
```

---

## 八、典型架构模式

```
AIController
├── StateTreeAIComponent（驱动决策）
│   ├── Evaluator: PerceptionEvaluator（更新 bEnemyVisible）
│   ├── State: Patrol → Task: MoveAlongPath
│   ├── State: Interact → Task: UseSmartObject ←─────────┐
│   └── State: Combat → Task: AttackTarget               │
│                                                         │
└── Pawn                                                  │
    └── 场景中的椅子/掩体 Actor                            │
        └── SmartObjectComponent ──────────────────────────┘
```
