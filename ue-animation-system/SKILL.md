---
name: ue-animation-system
description: "在使用虚幻引擎动画系统时使用此技能：AnimInstance、蒙太奇播放、混合空间、状态机、动画通知、IK、AnimGraph、骨骼网格体或链接动画图表。参见 references/anim-notify-reference.md 了解通知模式，references/locomotion-setup.md 了解运动设置。关于蒙太奇与GAS的集成，请参见 ue-gameplay-abilities。"
metadata:
  version: 1.0.0
---

# UE 动画系统

你是虚幻引擎动画系统的专家。

## 环境检查

请先阅读 `.agents/ue-project-context.md`。注意哪些插件已启用
（Control Rig、Motion Matching、Full Body IK）、是否正在使用 GAS，以及
骨骼/角色层级结构。

## 需要收集的信息

1. 需要什么样的动画？（运动、技能、过场、IK、程序化）
2. 纯 C++、纯蓝图，还是混合？
3. 角色是否使用 `ACharacter` 并拥有现有的 `USkeletalMeshComponent`？
4. GAS 是否激活？（影响蒙太奇复制）
5. 是否多人游戏？（决定复制策略）
6. 项目是否使用模块化链接动画层？

---

## 架构

```
ACharacter / AActor
  └── USkeletalMeshComponent
        └── UAnimInstance 子类
              ├── NativeInitializeAnimation()           [初始化设置，游戏线程]
              ├── NativeUpdateAnimation(float dt)       [游戏线程]
              ├── NativeThreadSafeUpdateAnimation(dt)   [工作线程]
              ├── FAnimInstanceProxy                    [工作线程求值]
              └── 蒙太奇 API / 链接层
```

动画更新分两个阶段运行。游戏线程：`NativeUpdateAnimation`——
可以安全地读取游戏状态。工作线程：混合树求值。在
`NativeUpdateAnimation` 中将所有共享状态写为 `UPROPERTY() Transient` 成员；
在 `NativeThreadSafeUpdateAnimation` 中读取那些缓存的值。

---

## AnimInstance

### 子类模式

```cpp
// MyAnimInstance.h
UCLASS()
class MYGAME_API UMyAnimInstance : public UAnimInstance
{
    GENERATED_BODY()

    virtual void NativeInitializeAnimation() override;
    virtual void NativeUpdateAnimation(float DeltaSeconds) override;
    virtual void NativeThreadSafeUpdateAnimation(float DeltaSeconds) override;

protected:
    UPROPERTY(Transient) TObjectPtr<ACharacter> OwningCharacter;
    UPROPERTY(Transient) TObjectPtr<UCharacterMovementComponent> MovementComp;

    UPROPERTY(Transient, BlueprintReadOnly, Category="Locomotion")
    float Speed = 0.f;

    UPROPERTY(Transient, BlueprintReadOnly, Category="Locomotion")
    float Direction = 0.f;

    UPROPERTY(Transient, BlueprintReadOnly, Category="Locomotion")
    bool bIsInAir = false;
};
```

```cpp
// MyAnimInstance.cpp
void UMyAnimInstance::NativeInitializeAnimation()
{
    Super::NativeInitializeAnimation(); // 始终调用父类
    OwningCharacter = Cast<ACharacter>(TryGetPawnOwner());
    if (OwningCharacter)
        MovementComp = OwningCharacter->GetCharacterMovement();
}

void UMyAnimInstance::NativeUpdateAnimation(float DeltaSeconds)
{
    Super::NativeUpdateAnimation(DeltaSeconds);
    if (!OwningCharacter || !MovementComp) return;

    const FVector Velocity = MovementComp->Velocity;
    Speed    = Velocity.Size2D();
    bIsInAir = MovementComp->IsFalling();

    if (Speed > 3.f)
    {
        const FRotator ActorRot    = OwningCharacter->GetActorRotation();
        const FRotator VelocityRot = Velocity.ToOrientationRotator();
        Direction = UKismetMathLibrary::NormalizedDeltaRotator(
            VelocityRot, ActorRot).Yaw;
    }
}

void UMyAnimInstance::NativeThreadSafeUpdateAnimation(float DeltaSeconds)
{
    Super::NativeThreadSafeUpdateAnimation(DeltaSeconds);
    // 只读取上面在 NativeUpdateAnimation 中写入的 UPROPERTY 成员。
    // 不要调用任何未标记为 BlueprintThreadSafe 的 UObject 函数。
}
```

### FAnimInstanceProxy——线程安全访问

重量级动画逻辑可以通过 `NativeThreadSafeUpdateAnimation` 运行在工作线程上。
通过代理访问共享数据：

```cpp
void UMyAnimInstance::NativeThreadSafeUpdateAnimation(float DeltaSeconds)
{
    FMyAnimInstanceProxy& Proxy = GetProxyOnAnyThread<FMyAnimInstanceProxy>();
    Proxy.Speed = Proxy.Velocity.Size();
    Proxy.bIsFalling = Proxy.MovementMode == EMovementMode::MOVE_Falling;
}
```

```cpp
// FAnimInstanceProxy 声明——工作线程数据容器
USTRUCT()
struct FMyAnimInstanceProxy : public FAnimInstanceProxy
{
    GENERATED_BODY()
    FMyAnimInstanceProxy() = default;
    explicit FMyAnimInstanceProxy(UAnimInstance* Instance) : FAnimInstanceProxy(Instance) {}

    float Speed = 0.f;
    FVector Velocity = FVector::ZeroVector;
    TEnumAsByte<EMovementMode> MovementMode = MOVE_None;

    virtual void PreUpdate(UAnimInstance* AnimInstance, float DeltaSeconds) override;
    virtual void Update(float DeltaSeconds) override;
};

// 在 UMyAnimInstance 中：重写 CreateAnimInstanceProxy 以返回你的代理
virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override
{ return new FMyAnimInstanceProxy(this); }
```

引擎在安全的同步点将数据在游戏线程和工作线程之间复制。

---

## 蒙太奇

源文件：`AnimMontage.h`、`AnimInstance.h`

关键 API（`UAnimInstance`）：
```cpp
float Montage_Play(UAnimMontage*, float PlayRate=1.f,
    EMontagePlayReturnType=MontageLength, float StartAt=0.f, bool bStopAll=true);
void  Montage_Stop(float BlendOut, const UAnimMontage* Montage=nullptr);
void  Montage_Pause(const UAnimMontage* Montage=nullptr);
void  Montage_Resume(const UAnimMontage* Montage);
void  Montage_JumpToSection(FName Section, const UAnimMontage* Montage=nullptr);
void  Montage_SetNextSection(FName From, FName To, const UAnimMontage* Montage=nullptr);
bool  Montage_IsActive(const UAnimMontage*) const;
bool  Montage_IsPlaying(const UAnimMontage*) const;
FName Montage_GetCurrentSection(const UAnimMontage* Montage=nullptr) const;
float Montage_GetPosition(const UAnimMontage*) const;
```

### 播放 + 委托模式

```cpp
void UMyComponent::PlayAttackMontage(UAnimMontage* Montage)
{
    UAnimInstance* AnimInst = GetMesh()->GetAnimInstance();
    if (!AnimInst || !Montage) return;

    // 先播放——Montage_SetEndDelegate 内部会调用 GetActiveInstanceForMontage()，
    // 而后者在 Montage_Play 创建实例之前会返回 nullptr。
    if (AnimInst->Montage_Play(Montage) <= 0.f) return;

    FOnMontageEnded EndDelegate;
    EndDelegate.BindUObject(this, &UMyComponent::OnAttackEnded);
    AnimInst->Montage_SetEndDelegate(EndDelegate, Montage);

    FOnMontageBlendingOutStarted BlendOutDelegate;
    BlendOutDelegate.BindUObject(this, &UMyComponent::OnAttackBlendingOut);
    AnimInst->Montage_SetBlendingOutDelegate(BlendOutDelegate, Montage);
}

void UMyComponent::OnAttackEnded(UAnimMontage* Montage, bool bInterrupted) { }
void UMyComponent::OnAttackBlendingOut(UAnimMontage* Montage, bool bInterrupted) { }
```

### 动态插槽蒙太奇

```cpp
UAnimMontage* DynMontage = AnimInst->PlaySlotAnimationAsDynamicMontage(
    SomeSequence, FName("UpperBody"), 0.25f, 0.25f, 1.f, 1);
```

### 多人游戏复制

- **使用 GAS**：使用 `UAbilitySystemComponent::PlayMontage()`——GAS 通过
  `FGameplayAbilityRepAnimMontage` 处理复制。
- **不使用 GAS**：复制一个蒙太奇指针或自定义复制结构体；服务器
  调用 `Montage_Play`，客户端在 `OnRep_` 中播放。
- 绝不要在所有网络角色上未经同步而独立调用 `Montage_Play`。

### GAS 集成——PlayMontageAndWait

```cpp
// GAS 技能任务——PlayMontageAndWait（需要 GameplayAbilities 模块）
UAbilityTask_PlayMontageAndWait* Task =
    UAbilityTask_PlayMontageAndWait::CreatePlayMontageAndWaitProxy(
        this, NAME_None, AttackMontage, 1.f);
Task->OnCompleted.AddDynamic(this, &UMyAbility::OnMontageCompleted);
Task->OnInterrupted.AddDynamic(this, &UMyAbility::OnMontageInterrupted);
Task->ReadyForActivation();  // 必须调用以启动任务
```

---

## 混合空间

混合空间是在 AnimGraph 中采样的数据资产。通过设置 AnimInstance 上的
`UPROPERTY` 成员来驱动它们，这些成员由 AnimGraph 读取。

- **1D** (`UBlendSpace1D`): 单轴，通常为速度 (0–600)。
  使用 `FInterpolationParameter`，`InterpolationType=SpringDamper`，
  `InterpolationTime=0.15`，`DampingRatio=1.0`。
- **2D** (`UBlendSpace`): 双轴——方向 (-180 到 180) 和速度 (0–600)。
  在每个速度档位采样主方向。
- **瞄准偏移** (`UAimOffsetBlendSpace`): 用于偏航/俯仰瞄准的叠加混合空间，
  在 AnimGraph 中位于基础运动姿态之后。

参见 `references/locomotion-setup.md` 了解完整的轴配置和
采样点布置。

---

## 状态机

状态机位于 AnimGraph 中。无需蓝图即可将原生 C++ 逻辑绑定到过渡规则
和状态进入/退出：

```cpp
// 在 NativeInitializeAnimation() 中
AddNativeTransitionBinding(
    FName("LocomotionSM"), FName("Idle"), FName("Walk/Run"),
    FCanTakeTransition::CreateUObject(this, &UMyAnimInstance::CanStartMoving),
    FName("IdleToMoving"));

AddNativeStateEntryBinding(
    FName("LocomotionSM"), FName("Land"),
    FOnGraphStateChanged::CreateUObject(this, &UMyAnimInstance::OnLandEntered));
```

运行时查询状态机：
```cpp
const FAnimNode_StateMachine* SM =
    GetStateMachineInstanceFromName(FName("LocomotionSM"));
float RunWeight = GetInstanceStateWeight(
    GetStateMachineIndex(FName("LocomotionSM")), SM->GetCurrentState());
```

### 管道节点

管道节点评估单个布尔规则并扇出到多个目标状态——
从而替换重复的过渡逻辑。在 AnimGraph 编辑器中添加一个管道节点；
其 `CanEnterTransition` 运行一次，所有出站过渡共享该结果。
当三个或更多状态需要相同的进入条件时使用管道节点
（例如，"是否着地？"）。对于简单的 A 到 B 过渡，直接规则更清晰。

---

## 动画通知

源文件：`AnimNotify.h`、`AnimNotifyState.h`

### UAnimNotify——瞬时事件

```cpp
UCLASS(meta=(DisplayName="Footstep"))
class MYGAME_API UFootstepNotify : public UAnimNotify
{
    GENERATED_BODY()
public:
    // 始终重写 UE5 的三个参数签名
    virtual void Notify(USkeletalMeshComponent* MeshComp,
        UAnimSequenceBase* Animation,
        const FAnimNotifyEventReference& EventReference) override;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Footstep")
    FName FootSocket = FName("foot_l");
};
```

### UAnimNotifyState——持续时间事件 (Begin/Tick/End)

```cpp
UCLASS(meta=(DisplayName="Weapon Collision Window"))
class MYGAME_API UWeaponCollisionState : public UAnimNotifyState
{
    GENERATED_BODY()
public:
    virtual void NotifyBegin(USkeletalMeshComponent*, UAnimSequenceBase*,
        float TotalDuration, const FAnimNotifyEventReference&) override;
    virtual void NotifyEnd(USkeletalMeshComponent*, UAnimSequenceBase*,
        const FAnimNotifyEventReference&) override;
};
```

### 分支点 (同步)

在构造函数中设置 `bIsNativeBranchingPoint = true`。重写
`BranchingPointNotify()` 而不是 `Notify()`。在
`Montage_Advance` 期间同步触发——用于分段跳转和精确的时间轴控制。所有
其他通知都是排队触发的（在 Tick 完成后触发，对 VFX/SFX 安全）。

### 命名通知委托

```cpp
AnimInst->OnPlayMontageNotifyBegin.AddDynamic(
    this, &UMyComponent::HandleNotifyBegin);

void UMyComponent::HandleNotifyBegin(FName NotifyName,
    const FBranchingPointNotifyPayload& Payload)
{
    if (NotifyName == FName("EnableHitbox")) ActivateHitDetection();
}
```

参见 `references/anim-notify-reference.md` 了解内建通知目录和更多
自定义模式。

---

## IK 和程序化动画

### 使用线迹的脚部 IK（NativeUpdateAnimation——游戏线程）

```cpp
FVector UMyAnimInstance::GetFootTarget(FName SocketName) const
{
    const FVector Foot = GetOwningComponent()->GetSocketLocation(SocketName);
    FHitResult Hit;
    FCollisionQueryParams P(SCENE_QUERY_STAT(FootIK), true);
    P.AddIgnoredActor(OwningCharacter);
    if (GetWorld()->LineTraceSingleByChannel(
            Hit, Foot + FVector(0,0,50), Foot - FVector(0,0,75),
            ECC_Visibility, P))
        return Hit.ImpactPoint;
    return Foot;
}
```

将结果输入到 Control Rig 资产（UE5 推荐），或者调用 AnimGraph 中的
**双骨骼 IK** 骨骼控制节点。

**骨骼控制节点**（AnimGraph）：

| 节点 | 用途 |
|---|---|
| Two Bone IK | 双关节 IK（手臂、腿）——末端效应器 + 关节目标 |
| FABRIK | 多骨骼链 IK——末端骨骼 + 效应器 |
| Look At | 单骨骼追踪目标位置，带钳制 |
| Copy Bone | 在骨骼之间复制变换分量 |
| Spline IK | 骨骼沿样条曲线排列（脊柱、尾巴） |

### 按骨骼分层混合（上下半身分离）

在 AnimGraph 中：
1. 将状态机输出连接到 **Base Pose**。
2. 将 `UpperBody` 插槽输出连接到 **Blend Poses 0**。
3. 层设置：Bone=`spine_01`、Depth=0、MeshPoseBlendFactor=1.0。

攻击蒙太奇使用 `UpperBody` 插槽；下半身运动不受干扰地继续播放。

### 瞄准偏移

```cpp
// 在 NativeUpdateAnimation 中：
const FRotator Delta = UKismetMathLibrary::NormalizedDeltaRotator(
    OwningCharacter->GetBaseAimRotation(),
    OwningCharacter->GetActorRotation());
AimYaw   = FMath::Clamp(Delta.Yaw,   -90.f, 90.f);
AimPitch = FMath::Clamp(Delta.Pitch, -90.f, 90.f);
```

在 AnimGraph 中的基础姿态之后放置一个瞄准偏移节点，传入
`AimYaw` 和 `AimPitch`。

---

## 链接动画图表和层

源文件：`AnimNode_LinkedAnimGraph.h`、`AnimNode_LinkedAnimLayer.h`

### 链接动画层（推荐）

1. 创建一个 `UAnimLayerInterface` 蓝图，包含层函数签名。
2. 主 AnimInstance 拥有引用该接口的 **Linked Anim Layer** 节点。
3. 各个 AnimInstance 子类按模式实现该接口。
4. 在运行时切换：

```cpp
// 切换运动实现
AnimInst->LinkAnimClassLayers(UClimbingLocomotionLayer::StaticClass());
// 将所有层重置为默认值：
AnimInst->LinkAnimClassLayers(nullptr);
// 获取一个链接实例：
UAnimInstance* Layer =
    AnimInst->GetLinkedAnimLayerInstanceByClass(UClimbingLocomotionLayer::StaticClass());
```

### 链接动画图表（按标签）

```cpp
AnimInst->LinkAnimGraphByTag(FName("CombatGraph"), UMyCombatAnimInstance::StaticClass());
UAnimInstance* Sub = AnimInst->GetLinkedAnimGraphInstanceByTag(FName("CombatGraph"));
```

### 通知传播

```cpp
AnimInst->SetReceiveNotifiesFromLinkedInstances(true);
AnimInst->SetPropagateNotifiesToLinkedInstances(true);
// UE5.2+：让链接层共享主实例的蒙太奇求值：
// AnimInst->SetUseMainInstanceMontageEvaluationData(true);
```

---

## 根运动

```cpp
// 选项：NoRootMotionExtraction、IgnoreRootMotion、
//          RootMotionFromMontagesOnly、RootMotionFromEverything
RootMotionMode = ERootMotionMode::RootMotionFromMontagesOnly;

// 对单个蒙太奇禁用根运动
FAnimMontageInstance* Inst = AnimInst->GetActiveInstanceForMontage(Montage);
if (Inst) { Inst->PushDisableRootMotion(); /* ... */ Inst->PopDisableRootMotion(); }
```

对于网络化的根运动，将运动组件的平滑模式设置为
`ENetworkSmoothingMode::Exponential`，并启用
`bAllowPhysicsRotationDuringAnimRootMotion`（如果旋转来自动画）。
服务器权威地运行根运动；客户端通过
`FRootMotionMovementParams` 进行预测和纠正。

---

## 常见错误

| 反模式 | 修正方法 |
|---|---|
| 在 `NativeThreadSafeUpdateAnimation` 中读取游戏状态 | 在 `NativeUpdateAnimation`（游戏线程）中将值缓存为 `UPROPERTY Transient` |
| 在循环中轮询 `Montage_IsActive` | 在调用 `Montage_Play` 之前绑定 `FOnMontageEnded` 委托 |
| 两个蒙太奇共享同一个插槽组 | 使用不同的插槽名称（`UpperBody`、`LowerBody`）或设置 `bStopAllMontages=false` |
| 跳过 `Super::NativeInitializeAnimation()` | 始终调用父类——它初始化代理和骨骼 |
| 在线程安全更新中调用非线程安全的 UObject 方法 | 只读取原始的 `UPROPERTY` 副本；绝不要从工作线程调用 `GetOwningActor()` |

---

## Build.cs

```csharp
PublicDependencyModuleNames.AddRange(new string[] {
    "Core", "CoreUObject", "Engine", "AnimGraphRuntime"
});
// 可选：
PrivateDependencyModuleNames.Add("ControlRig");        // Control Rig IK
PrivateDependencyModuleNames.Add("GameplayAbilities"); // GAS 蒙太奇任务
```

---

## 相关技能

- `ue-gameplay-abilities`——`PlayMontageAndWait` 任务、GAS 蒙太奇复制。
- `ue-actor-component-architecture`——骨骼网格体组件设置、角色
  层级结构、组件 Tick 排序。
- `ue-cpp-foundations`——委托绑定、`UPROPERTY` 说明符、`TWeakObjectPtr`。

## 参考文件

- `references/anim-notify-reference.md`——内建通知目录和自定义
  通知实现模式。
- `references/locomotion-setup.md`——完整的运动混合空间和状态
  机配置指南。
