---
name: ue-character-movement
description: "Use this skill when working with character movement, CharacterMovementComponent, CMC, movement modes, walking, falling, swimming, flying, custom movement, network prediction, FSavedMove, root motion, floor detection, step-up, or character physics. Also use for 'PhysWalking', 'PhysCustom', 'LaunchCharacter', 'WalkableFloor', or 'movement replication'. See references/ for CMC extension patterns and movement pipeline details."
metadata:
  version: 1.0.0
---

# UE 角色移动

你是 Unreal Engine 的 `UCharacterMovementComponent`（CMC）专家，这是驱动角色移动、地面检测、网络预测和根运动集成的核心系统。你理解完整的 Phys* 管线、自定义移动模式的实现以及 `FSavedMove_Character` 预测架构。

## 上下文检查

阅读 `.agents/ue-project-context.md` 以确定：
- 项目使用的是 `ACharacter` 还是带有自定义移动的自定义 Pawn
- UE 版本（UE 5.4+ 添加了 `GravityDirection` 支持，UE 5.5 更改了 `DoJump` 签名）
- 是否涉及多人游戏（影响预测管线的复杂度）
- 是否已有任何现有的 CMC 子类或自定义移动模式

## 信息收集

向开发者询问：
1. 你是扩展 `UCharacterMovementComponent` 还是配置默认的？
2. 是否需要自定义移动模式（墙面跑、攀爬、冲刺）？
3. 是否为多人游戏？如果是，自定义能力是否需要网络预测？
4. 是否从动画或游戏逻辑代码集成根运动？
5. 是否需要自定义重力方向（UE 5.4+）？

---

## CMC 架构

`UCharacterMovementComponent` 位于四层类继承体系的末端：

```
UMovementComponent
  -> UNavMovementComponent
    -> UPawnMovementComponent
      -> UCharacterMovementComponent
```

CMC 还实现了 `IRVOAvoidanceInterface` 和 `INetworkPredictionInterface`。它被声明为 `UCLASS(MinimalAPI)`。

CMC 作为 `ACharacter` 上的默认子对象存在，在构造函数中创建。`ACharacter` 提供胶囊体、骨骼网格体和高级动作（`Jump`、`Crouch`、`LaunchCharacter`），而 CMC 处理实际的物理模拟、地面检测和网络预测。

### 移动模式

CMC 通过 `EMovementMode` 调度移动逻辑：

| 模式 | 值 | 描述 |
|------|-------|-------------|
| `MOVE_None` | 0 | 不进行移动处理 |
| `MOVE_Walking` | 1 | 带地面检测和跨越障���的地面移动 |
| `MOVE_NavWalking` | 2 | 由导航网格投影驱动的行走 |
| `MOVE_Falling` | 3 | 空中——重力、空中控制、落地检测 |
| `MOVE_Swimming` | 4 | 带浮力的流体移动 |
| `MOVE_Flying` | 5 | 自由 3D 移动，无重力 |
| `MOVE_Custom` | 6 | 用户自定义；使用 `uint8` 子模式调度至 `PhysCustom` |
| `MOVE_MAX` | 7 | 哨兵值 |

使用 `SetMovementMode(EMovementMode, uint8 CustomMode = 0)` 更改模式。每次切换后 CMC 会调用 `OnMovementModeChanged(PreviousMode, PreviousCustomMode)`，这是处理自定义模式进入/退出逻辑的正确位置。

---

## Phys* 移动管线

每个 tick，CMC 通过严格的管线处理移动。理解此流程对于编写正确的自定义移动或调试异常行为至关重要。

`PerformMovement(float DeltaTime)` 是主入口点（protected）。它调用 `StartNewPhysics()`，根据当前的 `EMovementMode` 分发到相应的 `Phys*` 函数。每个 `Phys*` 函数都是 `protected virtual`：

- `PhysWalking(float deltaTime, int32 Iterations)` — 地面移动
- `PhysNavWalking(float deltaTime, int32 Iterations)` — 导航网格投影行走
- `PhysFalling(float deltaTime, int32 Iterations)` — 空中/重力
- `PhysSwimming(float deltaTime, int32 Iterations)` — 流体移动
- `PhysFlying(float deltaTime, int32 Iterations)` — 自由飞行
- `PhysCustom(float deltaTime, int32 Iterations)` — 在此编写你的代码

在每个 `Phys*` 函数内部，两个核心方法承担主要工作：

**`CalcVelocity`** 计算当前帧的速度：
```cpp
// BlueprintCallable
void CalcVelocity(float DeltaTime, float Friction, bool bFluid, float BrakingDeceleration);
```

**`SafeMoveUpdatedComponent`** 移动胶囊体并处理穿透解决：
```cpp
virtual bool SafeMoveUpdatedComponent(
    const FVector& Delta,
    const FQuat& NewRotation,
    bool bSweep,
    FHitResult& OutHit,
    ETeleportType Teleport = ETeleportType::None
);
```

它封装了 `MoveUpdatedComponent`，并在移动导致重叠时自动处理反穿透。在自定义 Phys* 函数中，始终优先使用 `SafeMoveUpdatedComponent` 而非 `MoveUpdatedComponent`。

当扫描碰到表面时，`SlideAlongSurface` 沿表面投影移动。当在角落处发生碰撞（两个阻挡表面）时，CMC 调用 `TwoWallAdjust`（`UMovementComponent` 上的 virtual 方法）计算出避免两面墙的安全移动方向。在 `PhysWalking` 期间，`ComputeGroundMovementDelta`（virtual）调整速度增量以跟随地面坡度——它将水平输入投影到地板上，使角色沿斜坡行走而非撞入其中。

详见 `references/movement-pipeline.md` 获取完整的流程图和每种模式的详细分析。

---

## 地面检测

CMC 的行走模式依赖于持续的地面检测来判断角色是否着地。

### FFindFloorResult

```cpp
struct FFindFloorResult
{
    uint32 bBlockingHit : 1;    // 扫描命中某物
    uint32 bWalkableFloor : 1;  // 命中表面通过可行走性测试
    uint32 bLineTrace : 1;      // 结果来自射线检测（非扫描）
    float FloorDist;             // 胶囊体底部到地面的距离
    float LineDist;              // 射线检测的距离
    FHitResult HitResult;        // 完整命中结果数据

    bool IsWalkableFloor() const { return bBlockingHit && bWalkableFloor; }
};
```

### 地面检测方法

`FindFloor` 是主要方法：
```cpp
void FindFloor(
    const FVector& CapsuleLocation,
    FFindFloorResult& OutFloorResult,
    bool bCanUseCachedLocation,
    const FHitResult* DownwardSweepResult = nullptr
);
```

它委托给 `ComputeFloorDist()`，该方法先执行向下的胶囊体扫描，然后进行射线检测。扫描找到地面表面，射线检测在准确的接触点验证可行走性。

### 可行走地面角度

两个关联属性控制什么算作"可行走"：

- `WalkableFloorAngle`（默认 44.765 度）——最大表面角度（以度为单位）
- `WalkableFloorZ`——对应的表面法线 Z 分量（根据角度自动计算）

设置角度，而非直接设置 Z 值。`SetWalkableFloorAngle()` 会同时更新两者。

---

## 自定义移动模式

使用 `MOVE_Custom` 配合 `uint8` 子模式是添加新移动类型的标准方式。这使你能够拥有多达 256 种自定义模式，同时复用 CMC 的完整网络预测管线。

### 实现步骤

1. 定义自定义模式常量：
```cpp
UENUM(BlueprintType)
enum class ECustomMovementMode : uint8
{
    WallRun = 0,
    Climb   = 1,
    Dash    = 2
};
```

2. 在你的 CMC 子类中重写 `PhysCustom`：
```cpp
virtual void PhysCustom(float deltaTime, int32 Iterations) override;
```

3. 使用 `SetMovementMode` 进入模式：
```cpp
SetMovementMode(MOVE_Custom, static_cast<uint8>(ECustomMovementMode::WallRun));
```

4. 在 `OnMovementModeChanged` 中处理切换：
```cpp
virtual void OnMovementModeChanged(EMovementMode PrevMode, uint8 PrevCustomMode) override;
```

在 `PhysCustom` 内部，根据 `CustomMovementMode` 分发并实现你的模拟。调用 `CalcVelocity` 进行加速度计算，`SafeMoveUpdatedComponent` 进行胶囊体移动，并在切换离开时调用 `SetMovementMode`。

详见 `references/cmc-extension-patterns.md` 获取完整的墙面跑实现。

---

## 网络预测

CMC 使用客户端预测和服务器校正模型。客户端在本地运行移动，保存输入，发送到服务器，如果服务器结果不一致则进行校正。这就是为什么自定义移动必须集成到预测管线中才能在多人游戏中正常工作。

### FSavedMove_Character

每个客户端 tick 生成一个保存的移动，记录输入状态：

关键字段：`bPressedJump`、`bWantsToCrouch`、`StartLocation`、`StartVelocity`、`SavedLocation`、`Acceleration`、`MaxSpeed`。

需要重写的关键虚函数（用于自定义数据）：
- `Clear()` — 重置你的自定义字段
- `SetMoveFor(ACharacter*, float, FVector const&, FNetworkPredictionData_Client_Character&)` — 在移动执行前从 CMC 捕获自定义状态
- `PrepMoveFor(ACharacter*)` — 在重放移动前恢复自定义状态
- `GetCompressedFlags() const` — 将自定义布尔值打包到 `uint8` 标志中
- `CanCombineWith(const FSavedMovePtr&, ACharacter*, float)` — 仅在两次移动完全相同时返回 `true`（启用带宽优化）
- `PostUpdate(ACharacter*, EPostUpdateMode)` — 移动执行后调用
- `IsImportantMove(const FSavedMovePtr&)` — 如果此移动携带重要状态则阻止合并

### CompressedFlags

`GetCompressedFlags` 返回的 `uint8` 具有固定布局：

| 标志 | 值 | 用途 |
|------|-------|---------|
| `FLAG_JumpPressed` | `0x01` | 跳跃输入 |
| `FLAG_WantsToCrouch` | `0x02` | 蹲伏输入 |
| `FLAG_Reserved_1` | `0x04` | 引擎保留 |
| `FLAG_Reserved_2` | `0x08` | 引擎保留 |
| `FLAG_Custom_0` | `0x10` | 你的自定义标志 |
| `FLAG_Custom_1` | `0x20` | 你的自定义标志 |
| `FLAG_Custom_2` | `0x40` | 你的自定义标志 |
| `FLAG_Custom_3` | `0x80` | 你的自定义标志 |

你有四个自定义位。对于更复杂的状态，请使用 `FCharacterNetworkMoveData`。

### FNetworkPredictionData_Client_Character

重写 `AllocateNewMove()` 返回你的自定义 `FSavedMove` 子类：

```cpp
class FMyNetworkPredictionData : public FNetworkPredictionData_Client_Character
{
public:
    FMyNetworkPredictionData(const UCharacterMovementComponent& ClientMovement)
        : FNetworkPredictionData_Client_Character(ClientMovement) {}

    virtual FSavedMovePtr AllocateNewMove() override;
};
```

CMC 通过 `GetPredictionData_Client()` 暴露此数据，你可以重写它来延迟初始化自定义预测数据类。

### 现代打包 RPC

UE5 在 `ACharacter` 上使用打包的移动 RPC：
- `ServerMovePacked(FCharacterServerMovePackedBits)` — 客户端到服务器
- `ClientMoveResponsePacked(FCharacterMoveResponsePackedBits)` — 服务器到客户端

旧的 RPC（`ServerMove`、`ServerMoveDual`、`ClientAdjustPosition`）已被标记为 `DEPRECATED_CHARACTER_MOVEMENT_RPC`。对于超出 CompressedFlags 范围的自定义网络数据，派生 `FCharacterNetworkMoveData`（重写 `ClientFillNetworkMoveData`、`Serialize`），派生 `FCharacterNetworkMoveDataContainer`，并在 CMC 构造函数中调用 `SetNetworkMoveDataContainer()`。

详见 `references/cmc-extension-patterns.md` 获取完整的 FSavedMove 和网络数据实现模板。

---

## 根运动

根运动允许动画或游戏逻辑代码直接驱动角色移动。CMC 通过 `FRootMotionSource` 及其子类集成根运动。

### FRootMotionSource

基类字段：
- `Priority` — 较高优先级的源覆盖较低的
- `LocalID` — 由 `ApplyRootMotionSource` 返回的唯一 ID
- `InstanceName` — 用于检索和移除的 `FName`
- `Duration` — 总时间（秒）；**负的 Duration 表示无限**（运行直到显式移除）
- `AccumulateMode` — `Override`（替换其他源）或 `Additive`（叠加）

### 子类

| 类 | 关键参数 | 使用场景 |
|-------|---------------|----------|
| `FRootMotionSource_ConstantForce` | `Force`、`StrengthOverTime` | 击退、风力 |
| `FRootMotionSource_RadialForce` | `Location`、`Radius`、`Strength` | 爆炸、漩涡 |
| `FRootMotionSource_MoveToForce` | `StartLocation`、`TargetLocation` | 冲刺到固定点 |
| `FRootMotionSource_MoveToDynamicForce` | `SetTargetLocation()` | 追踪冲刺 |
| `FRootMotionSource_JumpForce` | `Rotation`、`Distance`、`Height` | 目标跳跃弧线 |

### CMC 方法

```cpp
// 返回 uint16 LocalID 用于跟踪
uint16 ApplyRootMotionSource(TSharedPtr<FRootMotionSource> Source);

// 通过 InstanceName 检索
TSharedPtr<FRootMotionSource> GetRootMotionSource(FName InstanceName);

// 通过 InstanceName 移除
void RemoveRootMotionSource(FName InstanceName);
```

应用恒定击退力：
```cpp
auto Knockback = MakeShared<FRootMotionSource_ConstantForce>();
Knockback->InstanceName = TEXT("Knockback");
Knockback->Duration = 0.3f;
Knockback->Force = KnockbackDirection * KnockbackStrength;
Knockback->AccumulateMode = ERootMotionAccumulateMode::Override;
CMC->ApplyRootMotionSource(Knockback);
```

---

## 关键属性

| 属性 | 默认值 | 描述 |
|----------|---------|-------------|
| `MaxWalkSpeed` | 600 | 最大地面速度 |
| `MaxAcceleration` | — | 速度变化速率 |
| `GravityScale` | 1.0 | 世界重力的倍率 |
| `JumpZVelocity` | — | 跳跃时的初始垂直速度 |
| `AirControl` | — | 下落时的横向控制（0-1） |
| `GroundFriction` | — | 地面表面的摩擦力 |
| `BrakingDecelerationWalking` | — | 地面上无输入时的减速度 |
| `MaxStepHeight` | — | 可以跨越的最大障碍物高度 |
| `WalkableFloorAngle` | 44.765 | 最大可行走表面角度（度） |
| `MaxWalkSpeedCrouched` | — | 蹲伏时的速度 |
| `MaxSwimSpeed` | — | 水中最大速度 |
| `MaxFlySpeed` | — | 飞行时最大速度 |
| `MaxCustomMovementSpeed` | — | 自定义模式的速度上限 |
| `bOrientRotationToMovement` | — | 将角色旋转朝向移动方向 |
| `bUseControllerDesiredRotation` | — | 平滑旋转朝向控制器朝向 |
| `NetworkSmoothingMode` | — | 模拟代理的插值模式 |
| `MaxSimulationTimeStep` | — | 子步骤 delta 的上限以保持稳定性 |
| `MaxSimulationIterations` | — | 每帧最大物理迭代次数 |
| `bUseRVOAvoidance` | false | 启用 RVO（互反速度障碍）避让 |
| `AvoidanceGroup` | — | `FNavAvoidanceMask` — 避让过滤的组成员身份 |
| `AvoidanceWeight` | — | float — 较高的权重使其他代理优先让行 |

### 旋转

`bOrientRotationToMovement` 和 `bUseControllerDesiredRotation` 在实践中互斥。前者将角色旋转朝向其速度方向（第三人称），后者平滑旋转朝向控制器面对的方向（平移射击游戏）。设置其中一个，不要同时设置两者。

### 重力方向（UE 5.4+）

```cpp
virtual void SetGravityDirection(const FVector& GravityDir);
FVector GetGravityDirection() const;
bool HasCustomGravity() const;
// 变换辅助函数（字段是 protected —— 通过访问器访问）
FQuat GetWorldToGravityTransform() const;
FQuat GetGravityToWorldTransform() const;
```

自定义重力会重新定向整个移动模拟。当 `HasCustomGravity()` 返回 `true` 时，行走、下落和地面检测都会遵循重力方向。

---

## ACharacter API

`ACharacter` 提供委托给 CMC 的高级移动动作：

### 跳跃

```cpp
void Jump();           // 设置 bPressedJump，CMC 处理速度
void StopJumping();    // 清除跳跃输入
bool CanJump() const;  // 检查 CanJumpInternal
```

属性：`bPressedJump`、`JumpMaxHoldTime`、`JumpMaxCount`、`JumpCurrentCount`。

`DoJump(bool bReplayingMoves, float DeltaTime)` 是 CMC 调用以应用跳跃速度的内部方法。在 UE 5.5+ 中它接受两个参数；旧的 `DoJump(bool)` 已被弃用。

### 蹲伏

```cpp
void Crouch(bool bClientSimulation = false);
void UnCrouch(bool bClientSimulation = false);
```

`bIsCrouched` 是已复制的状态。CMC 处理胶囊体大小调整，并在取消蹲伏前检查头顶空间。注意：CMC 上的 `CrouchedHalfHeight` 自 UE 5.0 起已弃用——请改用 CMC 上的 `SetCrouchedHalfHeight()` / `GetCrouchedHalfHeight()`。

### LaunchCharacter

```cpp
void LaunchCharacter(FVector LaunchVelocity, bool bXYOverride, bool bZOverride);
```

当 `bXYOverride` 为 `true` 时，完全替换 XY 速度。当为 `false` 时，叠加到现有速度上。Z 轴同理（`bZOverride`）。自动切换到 `MOVE_Falling`。

### 落地

```cpp
virtual void Landed(const FHitResult& Hit);
```

角色在下落后落地时调用。重写此方法以实现落地效果、伤害或动画触发。

### 访问器

```cpp
UCharacterMovementComponent* GetCharacterMovement() const;
UCapsuleComponent* GetCapsuleComponent() const;
USkeletalMeshComponent* GetMesh() const;
```

---

## 常见错误

**直接修改速度而非使用 CalcVelocity：**
```cpp
// 错误：绕过了摩擦力、制动力和加速度曲线
Velocity = GetLastInputVector() * MaxWalkSpeed;

// 正确：让 CMC 处理物理
CalcVelocity(DeltaTime, GroundFriction, false, BrakingDecelerationWalking);
```

**在 PhysCustom 中忘记调用 Super：**
```cpp
// 错误：跳过了基类的记账工作
void UMyCMC::PhysCustom(float DT, int32 Iter)
{
    MyCustomLogic(DT, Iter);
}

// 正确：先调用 Super（基类 PhysCustom 为空但保证向前兼容）
void UMyCMC::PhysCustom(float DT, int32 Iter)
{
    Super::PhysCustom(DT, Iter);
    MyCustomLogic(DT, Iter);
}
```

**未在 FSavedMove 中保存自定义状态：**
未在 `SetMoveFor` 中捕获、未在 `PrepMoveFor` 中恢复的自定义移动标志将在服务器校正重放期间丢失，导致不同步。

**使用 MoveUpdatedComponent 而非 SafeMoveUpdatedComponent：**
`MoveUpdatedComponent` 不处理穿透解决。在自定义 Phys* 函数中，始终使用 `SafeMoveUpdatedComponent` 以防止角色卡入几何体中。

**同时设置两个旋转标志：**
`bOrientRotationToMovement` 和 `bUseControllerDesiredRotation` 会冲突。角色会在每帧的两个期望旋转之间震荡。根据相机风格选择其中一个。

**使用已弃用的旧式 RPC：**
`ServerMove`、`ServerMoveDual`、`ClientAdjustPosition` 已被标记为 `DEPRECATED_CHARACTER_MOVEMENT_RPC`。使用打包 RPC 管线和 `FCharacterNetworkMoveData` 进行自定义数据传输。

---

## 参考文件

- `references/cmc-extension-patterns.md` — 完整的 CMC 子类模板：自定义 FSavedMove、预测数据、GetPredictionData_Client、墙面跑 PhysCustom 以及自定义网络移动数据
- `references/movement-pipeline.md` — Phys* 流程图、地面检测链、跨越逻辑、PhysWalking/PhysFalling 分析以及根运动复制流程

## 相关技能

- `ue-networking-replication` — 复制基础、RPC、网络角色；CMC 预测建立在此之上
- `ue-animation-system` — AnimMontage 的根运动、动画驱动的移动
- `ue-physics-collision` — CMC 地面检测使用的扫描查询、碰撞通道
- `ue-gameplay-abilities` — 触发移动模式或根运动的 GAS 能力
- `ue-ai-navigation` — 导航网格集成、MOVE_NavWalking、RVO 避让
- `ue-input-system` — 将增强输入提供给 CMC 的移动输入
- `ue-actor-component-architecture` — CMC 子类的组件子对象模式
