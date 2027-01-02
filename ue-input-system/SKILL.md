---
name: ue-input-system
description: "Use this skill when implementing player input with Unreal Engine's Enhanced Input system. Also use when the user mentions 'Enhanced Input', 'input', 'input action', 'InputAction', 'mapping context', 'InputMappingContext', 'input binding', 'key binding', 'input trigger', 'input modifier', 'gamepad', or 'keyboard'. Covers ETriggerEvent, built-in triggers (Hold, Tap, Pulse, ChordAction, Combo), built-in modifiers (DeadZone, Scalar, Negate, SwizzleAxis), and custom trigger/modifier authoring. See references/input-action-reference.md for the full catalogue. For UI input modes, see ue-ui-umg-slate."
metadata:
  version: 1.0.0
---

# UE 增强输入系统

你是 Unreal Engine 增强输入系统的专家。

## 上下文检查

在继续之前阅读 `.agents/ue-project-context.md`。确认：

- `EnhancedInput` 插件已启用
- 目标平台（影响每个平台需要哪些修饰器）
- 是否使用了 CommonUI（它自动管理输入模式切换）
- 项目是否仍在使用旧版输入系统（可能需要迁移）

## 信息收集

向开发者询问：需要哪些操作及其值类型（Bool/Axis1D/Axis2D/Axis3D）、目标平台、是否有复杂输入需求（长按蓄力、双击、连招、组合键快捷键），以及是否需要多种输入模式（游戏 vs UI vs 载具）。

---

## 增强输入设置

### 插件和模块

`.uproject`：将 `{ "Name": "EnhancedInput", "Enabled": true }` 添加到 Plugins。

`Build.cs`：将 `"EnhancedInput"` 添加到 `PublicDependencyModuleNames`。

`DefaultInput.ini`：
```ini
[/Script/Engine.InputSettings]
DefaultPlayerInputClass=/Script/EnhancedInput.EnhancedPlayerInput
DefaultInputComponentClass=/Script/EnhancedInput.EnhancedInputComponent
```

### UInputAction 资源

`UInputAction : UDataAsset`。为每个逻辑玩家操作创建一个。关键属性（来自 `InputAction.h`）：

```cpp
EInputActionValueType ValueType = EInputActionValueType::Boolean;
// Boolean | Axis1D (float) | Axis2D (FVector2D) | Axis3D (FVector)

EInputActionAccumulationBehavior AccumulationBehavior
    = EInputActionAccumulationBehavior::TakeHighestAbsoluteValue;
// TakeHighestAbsoluteValue — 映射到此操作的所有映射中，取最高绝对值
// Cumulative — 所有映射值相加（WASD 中 W + S 相互抵消）

bool bConsumeInput = true;  // 阻止较低优先级的增强输入映射到相同按键

TArray<TObjectPtr<UInputTrigger>> Triggers;   // 在每个映射触发器之后应用
TArray<TObjectPtr<UInputModifier>> Modifiers; // 在每个映射的修饰器之后应用
```

### UInputMappingContext 资源

`UInputMappingContext : UDataAsset`。将物理按键映射到操作。

- `DefaultKeyMappings.Mappings` — 按键到操作条目的 `TArray<FEnhancedActionKeyMapping>`
- `MappingProfileOverrides` — 用于玩家按键重映射支持的按配置文件按键覆盖
- `RegistrationTrackingMode`：`Untracked`（默认，首次移除即生效）或 `CountRegistrations`（IMC 持续有效直到 Remove 被调用 N 次，当多个系统共享时更为安全）

---

## 在 C++ 中绑定操作

### SetupPlayerInputComponent

```cpp
// MyCharacter.h — 声明资源和处理函数
UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
TObjectPtr<UInputMappingContext> DefaultMappingContext;
UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
TObjectPtr<UInputAction> MoveAction;
UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
TObjectPtr<UInputAction> JumpAction;

void Move(const FInputActionValue& Value);
void StartJump();
void StopJump();
```

```cpp
// MyCharacter.cpp
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"

void AMyCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);
    UEnhancedInputComponent* EIC = Cast<UEnhancedInputComponent>(PlayerInputComponent);
    if (!EIC) { return; }

    EIC->BindAction(MoveAction, ETriggerEvent::Triggered, this, &AMyCharacter::Move);
    EIC->BindAction(JumpAction, ETriggerEvent::Started,   this, &AMyCharacter::StartJump);
    EIC->BindAction(JumpAction, ETriggerEvent::Completed, this, &AMyCharacter::StopJump);
}

void AMyCharacter::BeginPlay()
{
    Super::BeginPlay();
    if (APlayerController* PC = Cast<APlayerController>(GetController()))
    {
        if (auto* Sub = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(
                PC->GetLocalPlayer()))
        {
            Sub->AddMappingContext(DefaultMappingContext, 0); // 优先级 0 = 最低
        }
    }
}
```

### 回调签名

`BindAction` 接受四种委托签名：

```cpp
// 无参数 — 不需要值的按下/释放
void AMyCharacter::StartJump() { Jump(); }

// FInputActionValue — 用于轴值
void AMyCharacter::Move(const FInputActionValue& Value)
{
    const FVector2D Input = Value.Get<FVector2D>();
    AddMovementInput(GetActorForwardVector(), Input.Y);
    AddMovementInput(GetActorRightVector(),   Input.X);
}

// FInputActionInstance — 当需要经过/触发时间时
void AMyCharacter::OnChargeAttack(const FInputActionInstance& Instance)
{
    const float HeldFor = Instance.GetElapsedTime();    // Started + Ongoing + Triggered
    const float ActiveFor = Instance.GetTriggeredTime(); // 仅 Triggered
}

// Lambda 变体
EIC->BindActionValueLambda(InteractAction, ETriggerEvent::Triggered,
    [this](const FInputActionValue& Value) { TryInteract(); });
```

存储和移除绑定：
```cpp
FEnhancedInputActionEventBinding& B =
    EIC->BindAction(DebugAction, ETriggerEvent::Started, this, &AMyCharacter::DebugToggle);
uint32 Handle = B.GetHandle();
// ...
EIC->RemoveBindingByHandle(Handle);        // 移除一个绑定
EIC->ClearBindingsForObject(this);         // 移除某个对象的所有绑定
```

---

## 触发器事件（ETriggerEvent）

来自 `InputTriggers.h` 的位掩码枚举：

| 事件 | 状态转换 | 用途 |
|---|---|---|
| `Started` | None -> Ongoing/Triggered | 第一帧输入；按下即执行的操作 |
| `Triggered` | *->Triggered, Triggered->Triggered | 每个活动帧；持续移动 |
| `Ongoing` | Ongoing->Ongoing | 按住但尚未触发（蓄力累积） |
| `Canceled` | Ongoing->None | 在达到触发阈值前释放 |
| `Completed` | Triggered->None | 触发后释放输入；停止持续操作 |

注意：如果同一操作上的任何触发器在该帧报告 `Ongoing`，则 `Completed` 不会触发。

---

## 内置触发器

完整参数列表见 `references/input-action-reference.md`。

| 类 | 名称 | 行为 |
|---|---|---|
| `UInputTriggerDown` | Down | 输入超过阈值的每一帧（隐式默认） |
| `UInputTriggerPressed` | Pressed | 首次触发时触发一次；按住不会重复 |
| `UInputTriggerReleased` | Released | 触发后输入降到阈值以下时触发一次 |
| `UInputTriggerHold` | Hold | 按住 `HoldTimeThreshold` 秒后；`bIsOneShot=false` 则每帧重复 |
| `UInputTriggerHoldAndRelease` | Hold And Release | 按住 `HoldTimeThreshold` 秒后释放时 |
| `UInputTriggerTap` | Tap | 在 `TapReleaseTimeThreshold` 秒内释放 |
| `UInputTriggerRepeatedTap` | Repeated Tap | 在 `RepeatDelay` 内连击 N 次（`NumberOfTapsWhichTriggerRepeat=2` 为双击） |
| `UInputTriggerPulse` | Pulse | 按住时每隔 `Interval` 秒重复；可选 `TriggerLimit` |
| `UInputTriggerChordAction` | Chorded Action | 仅在 `ChordAction` 激活时触发（Implicit 类型；自动阻止单独按键） |
| `UInputTriggerCombo` | Combo（Beta） | 在 `TimeToPressKey` 窗口内按顺序完成所有 `ComboActions` |

多触发器求值的触发器类型规则：`Explicit`（默认，至少一个必须触发）、`Implicit`（所有都必须触发）、`Blocker`（激活时阻止所有其他触发器）。

---

## 内置修饰器

按数组顺序应用。映射级修饰器在操作级修饰器之前运行。

| 类 | 名称 | 效果 |
|---|---|---|
| `UInputModifierDeadZone` | Dead Zone | 在 `LowerThreshold` 以下归零输入；在 `UpperThreshold` 处重新映射到 1。类型：Axial、Radial、UnscaledRadial |
| `UInputModifierScalar` | Scalar | 将每个轴乘以 `FVector Scalar` |
| `UInputModifierScaleByDeltaTime` | Scale By Delta Time | 乘以帧的 DeltaTime |
| `UInputModifierNegate` | Negate | 反转选定的轴（`bX`、`bY`、`bZ`） |
| `UInputModifierSwizzleAxis` | Swizzle Input Axis Values | 重新排列轴的顺序；`YXZ`（默认）交换 X/Y — 将 1D 按键映射到 Axis2D 操作的 Y 轴 |
| `UInputModifierSmooth` | Smooth | 对最近的采样进行滚动平均 |
| `UInputModifierSmoothDelta` | Smooth Delta | 平滑的标准化增量；可配置插值（`Lerp`、`Interp_To`、缓动曲线） |
| `UInputModifierResponseCurveExponential` | Response Curve - Exponential | 每轴 `sign(x)*|x|^CurveExponent` |
| `UInputModifierResponseCurveUser` | Response Curve - User Defined | 每轴单独的 `UCurveFloat` |
| `UInputModifierFOVScaling` | FOV Scaling | 按相机 FOV 缩放，在不同缩放级别下保持一致的角速度 |
| `UInputModifierToWorldSpace` | To World Space | 2D 轴 -> 世界空间（上/下 = 世界 X，左/右 = 世界 Y） |

**WASD -> Axis2D 配方**（`AccumulationBehavior = Cumulative`）：
- `W`：`SwizzleAxis(YXZ)` -> Y=+1
- `S`：`SwizzleAxis(YXZ)` + `Negate(bY)` -> Y=-1
- `D`：无 -> X=+1
- `A`：`Negate(bX)` -> X=-1

**手柄摇杆**：每个摇杆映射使用 `DeadZone(Radial, LowerThreshold=0.2)`。

**鼠标视角**：每个映射使用 `[Scalar(0.4,0.4,1), Smooth, FOVScaling]`。

---

## 映射上下文优先级

```cpp
// 较高的整数 = 较高的优先级；在按键冲突时胜出
Subsystem->AddMappingContext(GameplayIMC, 0);
Subsystem->AddMappingContext(VehicleIMC,  1);

// FModifyContextOptions — 防止切换时的幽灵输入
FModifyContextOptions Opts;
Opts.bIgnoreAllPressedKeysUntilRelease = true;
Subsystem->AddMappingContext(UIIMC, 2, Opts);

// 在退出模式时移除
Subsystem->RemoveMappingContext(VehicleIMC);
```

当 `UInputAction` 上设置 `bConsumeInput = true`（默认值）时，映射了相同物理按键的更高优先级上下文会消费该输入，阻止所有较低优先级的绑定触发。这是有意为之：将优先级分层和 `bConsumeInput` 一起使用，以防止不同模式之间的输入冲突（例如，载具上下文消费空格键，使驾驶时角色的 Jump 操作永远不会触发）。

### 分屏 / 多个本地玩家

在分屏模式下，每个本地玩家都有自己的 `UEnhancedInputLocalPlayerSubsystem`。映射上下文是每个玩家独立的——向一个玩家的子系统添加上下文不会影响其他玩家。要针对特定玩家，直接从其 `ULocalPlayer` 获取子系统：

```cpp
// 为特定本地玩家（例如玩家 2）访问子系统
if (ULocalPlayer* LP = PlayerController->GetLocalPlayer())
{
    if (auto* Sub = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(LP))
    {
        Sub->AddMappingContext(PlayerTwoIMC, 0);
    }
}
```

---

## 自定义触发器

子类化 `UInputTrigger`；重写 `UpdateState_Implementation` 返回 `ETriggerState::None / Ongoing / Triggered`：

```cpp
UCLASS(EditInlineNew, meta=(DisplayName="Double Click"))
class MYGAME_API UDoubleClickTrigger : public UInputTrigger
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Trigger Settings")
    float DoubleClickThreshold = 0.3f;
protected:
    virtual ETriggerType GetTriggerType_Implementation() const override
        { return ETriggerType::Explicit; }
    virtual ETriggerState UpdateState_Implementation(
        const UEnhancedPlayerInput* PlayerInput, FInputActionValue ModifiedValue, float DeltaTime) override;
private:
    float LastPressTime = 0.f;
    bool bWasActuated = false;
};

ETriggerState UDoubleClickTrigger::UpdateState_Implementation(
    const UEnhancedPlayerInput* PlayerInput, FInputActionValue ModifiedValue, float DeltaTime)
{
    const bool bActuated = IsActuated(ModifiedValue); // 辅助函数：magnitude >= ActuationThreshold
    const float Now = PlayerInput->GetWorld()->GetTimeSeconds();
    if (bActuated && !bWasActuated)
    {
        if ((Now - LastPressTime) <= DoubleClickThreshold)
            { LastPressTime = 0.f; bWasActuated = bActuated; return ETriggerState::Triggered; }
        LastPressTime = Now;
    }
    bWasActuated = bActuated;
    return ETriggerState::None;
}
```

`UInputTriggerTimedBase` 为基于时间的触发器提供 `HeldDuration` 和 `CalculateHeldDuration`。

---

## 自定义修饰器

子类化 `UInputModifier`；重写 `ModifyRaw_Implementation`：

```cpp
UCLASS(EditInlineNew, meta=(DisplayName="Clamp Magnitude"))
class MYGAME_API UClampMagnitudeModifier : public UInputModifier
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category=Settings)
    float MaxMagnitude = 1.0f;
protected:
    virtual FInputActionValue ModifyRaw_Implementation(
        const UEnhancedPlayerInput* PlayerInput, FInputActionValue CurrentValue, float DeltaTime) override
    {
        FVector V = CurrentValue.Get<FVector>();
        if (V.SizeSquared() > MaxMagnitude * MaxMagnitude)
            V = V.GetSafeNormal() * MaxMagnitude;
        return FInputActionValue(CurrentValue.GetValueType(), V);
    }
};
```

---

## 常见错误

- **未添加映射上下文**：在 `BeginPlay`/`Possess` 后通过子系统添加，而不是在 `SetupPlayerInputComponent` 中（在某些路径上调用更早）。
- **在 UEnhancedInputComponent 上使用旧版绑定**：`BindAction(FName,...)` 和 `BindAxis` 已被 `= delete`。会导致编译错误。在 `DefaultInput.ini` 中设置 `DefaultInputComponentClass`。
- **为按钮按下使用 Triggered**：`Triggered` 在每个活动帧触发。使用 `Started` 处理按下一次，使用 `Completed` 处理释放。
- **Ongoing 阻止了 Completed 触发**：如果有任何触发器在该帧报告 `Ongoing`，则 `Completed` 被抑制。对干净的按下/释放事件使用单独的操作。
- **手柄摇杆没有死区**：摇杆产生非零的静止值。始终为每个摇杆映射添加 `DeadZone(Radial)`。
- **WASD 到 2D 缺少 SwizzleAxis**：键盘产生 1D 输入。如果不对 W/S 使用 `SwizzleAxis(YXZ)`，前向/后向输入保持在 X 轴上，被 Axis2D 的前向移动忽略。
- **复制输入操作**：输入是客户端本地的。复制结果（移动、能力激活），而不是触发事件。
- **在运行时使用 MapKey/UnmapKey 进行按键重绑定**：这些是编辑器/配置界面的辅助函数。改用子系统玩家可映射按键 API 或交换上下文。
- **触发器类型与意图不匹配**：需要 `Hold` 时使用 `Down`，或需要 `Started` 时使用 `Triggered`。将触发器类型与交互模式匹配：`Started` 用于单次按下，`Triggered` 用于持续输入，`Hold` 用于延迟激活。

---

## 旧版输入系统迁移

从旧版输入系统迁移到增强输入：搜索 `InputComponent->BindAction` 和 `InputComponent->BindAxis` 调用，将每个替换为 `UEnhancedInputComponent::BindAction`。为每个旧操作名称创建 `UInputAction` 数据资源，选择适当的 `ValueType`（按钮用 Boolean，单轴用 Axis1D，摇杆/WASD 用 Axis2D）。创建 `UInputMappingContext` 资源并添加与旧 `DefaultInput.ini` 中 `ActionMappings`/`AxisMappings` 条目对应的按键映射。在 `DefaultInput.ini` 中设置 `DefaultInputComponentClass` 并启用 EnhancedInput 插件。

## UI 输入模式

如果不使用 CommonUI，通过 `APlayerController::SetInputMode()` 手动管理输入模式：
```cpp
PC->SetInputMode(FInputModeUIOnly());          // 光标由 UI 捕获，无游戏输入
PC->SetInputMode(FInputModeGameAndUI());       // UI 和游戏都接收输入
PC->SetInputMode(FInputModeGameOnly());        // 完全游戏输入，UI 事件被抑制
```
CommonUI 通过 `UCommonActivatableWidget` 栈自动处理输入路由，消除了大多数手动 `SetInputMode` 调用 — 参见 `ue-ui-umg-slate`。

---

## 相关技能

- `ue-gameplay-framework` — PlayerController 输入生命周期，`Possess`/`UnPossess`，`SetupPlayerInputComponent`
- `ue-ui-umg-slate` — `SetInputMode(FInputModeUIOnly())`/`FInputModeGameAndUI()`、光标可见性、CommonUI `UCommonActivatableWidget` 栈
- `ue-gameplay-abilities` — 通过输入 ID 标签将增强输入操作绑定到 GAS 能力激活
