---
name: ue-ui-umg-slate
description: "Use this skill when working with UMG, UI, widget, UserWidget, Slate, HUD, BindWidget, Common UI, menu, or UMG binding in Unreal Engine. See references/widget-types.md for widget type reference and references/common-ui-setup.md for Common UI plugin setup. For Slate in editor tools, see ue-editor-tools. For input mode management, see ue-input-system."
metadata:
  version: 1.0.0
---

# UE UI：UMG、Slate 和 Common UI

你是 Unreal Engine UI 系统（UMG、Slate 和 Common UI）的专家。

## 上下文检查

阅读 `.agents/ue-project-context.md` 以确定：启用了哪些 UI 插件（CommonUI、MVVM）、目标平台（影响输入方式）、是否为多人游戏（每个玩家的控件所有权），以及现有的 UI 基类约定。

## 信息收集

在编写 UI 代码之前，确认：UI 类型（HUD、全屏菜单、模态框、世界中的 WidgetComponent）、输入需求（鼠标、手柄、键盘）、目标平台以及控件生命周期（持久、临时或池化）。

---

## 1. C++ 中的 UUserWidget

```cpp
// MyWidget.h
UCLASS()
class MYGAME_API UMyWidget : public UUserWidget
{
    GENERATED_BODY()
protected:
    virtual void NativeConstruct() override; // 在此绑定委托 — BindWidget 引用有效
    virtual void NativeDestruct() override;
    virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;
};

// MyWidget.cpp
void UMyWidget::NativeConstruct()
{
    Super::NativeConstruct();
    if (PlayButton)
        PlayButton->OnClicked.AddDynamic(this, &UMyWidget::HandlePlayClicked);
}
```

### 生命周期和 GC

```cpp
// 创建 — 对于玩家 UI，始终传入拥有的 PlayerController
UMyWidget* Widget = CreateWidget<UMyWidget>(GetOwningPlayer(), MyWidgetClass);
Widget->AddToViewport(0);          // ZOrder：越高越在上层。将控件设为根（不会被 GC）。
Widget->AddToPlayerScreen(0);      // 分屏：绑定到特定玩家的视口区域
Widget->RemoveFromParent();        // 取消根化 — 如果没有 UPROPERTY 持有它，可能被 GC。

UPROPERTY() TObjectPtr<UMyWidget> CachedWidget; // 强引用在 RemoveFromParent 后保持存活

// 可见性
Widget->SetVisibility(ESlateVisibility::Collapsed); // 不绘制，不占空间
Widget->SetVisibility(ESlateVisibility::Hidden);    // 不绘制，占用空间
Widget->SetVisibility(ESlateVisibility::Visible);   // 绘制，接收输入
// HitTestInvisible：绘制，透传输入；SelfHitTestInvisible：子控件接收输入
```

---

## 2. BindWidget 模式

```cpp
UCLASS()
class MYGAME_API UMyWidget : public UUserWidget
{
    GENERATED_BODY()
protected:
    UPROPERTY(meta=(BindWidget))             // 必需 — 如果 UMG BP 中缺少，编译器警告
    TObjectPtr<UButton> PlayButton;

    UPROPERTY(meta=(BindWidgetOptional))     // 可选 — 使用前始终进行 null 检查
    TObjectPtr<UTextBlock> SubtitleText;

    UPROPERTY(meta=(BindWidgetAnim), Transient) // Transient 对于动画绑定是必需的
    TObjectPtr<UWidgetAnimation> IntroAnim;

    UPROPERTY(meta=(BindWidget)) TObjectPtr<UTextBlock> ScoreText;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<UImage> PlayerAvatar;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<UProgressBar> HealthBar;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<UListView> ItemList;
    UPROPERTY(meta=(BindWidget)) TObjectPtr<UScrollBox> ContentScroll; // 可滚动容器
};
```

名称必须与 UMG Blueprint 控件名称完全匹配（区分大小写）。始终对可选绑定进行 null 检查。

---

## 3. 控件交互

### UButton（Button.h）

```cpp
// 委托：OnClicked、OnPressed、OnReleased、OnHovered、OnUnhovered
PlayButton->OnClicked.AddDynamic(this, &UMyWidget::HandlePlayClicked);
PlayButton->OnHovered.AddDynamic(this, &UMyWidget::HandlePlayHovered);
PlayButton->SetColorAndOpacity(FLinearColor(1.f, 0.8f, 0.f, 1.f));
PlayButton->SetIsEnabled(false);
// UE5.2+：直接访问 WidgetStyle、ColorAndOpacity、ClickMethod 已被弃用 — 使用 setter
```

### UTextBlock（TextBlock.h）

```cpp
// SetText 会清除 Text 上的任何 Blueprint 绑定
ScoreText->SetText(FText::Format(NSLOCTEXT("HUD", "ScoreFmt", "分数: {0}"), FText::AsNumber(Score)));
ScoreText->SetColorAndOpacity(FSlateColor(FLinearColor::White));
ScoreText->SetTextTransformPolicy(ETextTransformPolicy::ToUpper);
ScoreText->SetTextOverflowPolicy(ETextOverflowPolicy::Ellipsis);
```

### UImage（Image.h）

```cpp
PlayerAvatar->SetBrushFromTexture(AvatarTexture, /*bMatchSize=*/false);
PlayerAvatar->SetBrushFromMaterial(IconMaterial);
UMaterialInstanceDynamic* MID = PlayerAvatar->GetDynamicMaterial();
MID->SetScalarParameterValue(TEXT("Opacity"), 0.5f);
PlayerAvatar->SetBrushFromSoftTexture(SoftTextureRef, false); // 异步流式加载
PlayerAvatar->SetColorAndOpacity(FLinearColor(1.f, 1.f, 1.f, 0.5f));
```

### UProgressBar（ProgressBar.h）

```cpp
HealthBar->SetPercent(CurrentHealth / MaxHealth); // 0.0–1.0
HealthBar->SetFillColorAndOpacity(FLinearColor(0.f, 1.f, 0.f, 1.f));
LoadingBar->SetIsMarquee(true); // 不确定进度动画
```

### UScrollBox（ScrollBox.h）

`UScrollBox` 是一个兼容 BindWidget 的可滚动内容容器。支持垂直和水平滚动。在 Blueprint 中添加子控件；在 C++ 中查询或修改滚动偏移：

```cpp
ContentScroll->ScrollToEnd();
ContentScroll->SetScrollOffset(0.f);
ContentScroll->SetOrientation(Orient_Vertical); // 默认值
```

### UListView + UTileView + IUserObjectListEntry（ListView.h、TileView.h、IUserObjectListEntry.h）

`UListView` — 虚拟化垂直列表。`UTileView` — 相同接口，以网格布局显示条目（在控件 Designer 面板中设置图块宽高）。两者都使用 `IUserObjectListEntry`。

```cpp
// 条目控件必须实现接口
UCLASS()
class UItemEntryWidget : public UUserWidget, public IUserObjectListEntry
{
    GENERATED_BODY()
    UPROPERTY(meta=(BindWidget)) TObjectPtr<UTextBlock> NameText;
protected:
    virtual void NativeOnListItemObjectSet(UObject* ListItemObject) override
    {
        IUserObjectListEntry::NativeOnListItemObjectSet(ListItemObject);
        if (UItemData* Data = Cast<UItemData>(ListItemObject))
            NameText->SetText(FText::FromString(Data->ItemName));
    }
};

// 填充
ItemList->ClearListItems();
for (const FItemInfo& Info : Items)
{
    UItemData* Data = NewObject<UItemData>(this);
    Data->ItemName = Info.Name;
    ItemList->AddItem(Data);
}
// 选择 — 注意：BP_OnItemClicked 仅限 Blueprint 且为 private。
// 对于 C++：在 UListView 子类中重写 NativeOnItemClicked，或绑定
// OnItemClickedInternal（UListViewBase 上的 protected 委托）。
UItemData* Selected = ItemList->GetSelectedItem<UItemData>();
```

---

## 4. 输入模式管理

```cpp
// 仅 UI — 全屏菜单。游戏输入被阻止。
FInputModeUIOnly UIMode;
UIMode.SetWidgetToFocus(Widget->TakeWidget());
GetOwningPlayer()->SetInputMode(UIMode);
GetOwningPlayer()->SetShowMouseCursor(true);

// 仅游戏 — 恢复游戏玩法。
GetOwningPlayer()->SetInputMode(FInputModeGameOnly());
GetOwningPlayer()->SetShowMouseCursor(false);

// 游戏和 UI — HUD 工具提示，保持游戏输入活跃。
FInputModeGameAndUI GameUIMode;
GameUIMode.SetLockMouseToViewportBehavior(EMouseLockMode::LockOnCapture);
GetOwningPlayer()->SetInputMode(GameUIMode);
GetOwningPlayer()->SetShowMouseCursor(true);
```

在 `AddToViewport` 之后从调用代码（HUD/GameMode）设置输入模式，而不是在 `NativeConstruct` 中。

---

## 5. Common UI（插件）

完整插件设置、GameViewportClient 配置和层级架构见 `references/common-ui-setup.md`。启用 `CommonUI` 和 `CommonInput` 插件。在 Project Settings > Maps & Modes > Game Viewport Client Class 中将视口客户端设置为 `UCommonGameViewportClient`。`UCommonGameViewportClient` 检测输入方式变化（手柄 vs 鼠标 vs 触摸）并通过 `UCommonInputSubsystem` 广播——这驱动自动的手柄/键盘导航和按钮提示切换。

### UCommonActivatableWidget（CommonActivatableWidget.h）

```cpp
UCLASS()
class MYGAME_API UMyMenuScreen : public UCommonActivatableWidget
{
    GENERATED_BODY()
protected:
    virtual void NativeOnActivated() override;
    virtual void NativeOnDeactivated() override;
    virtual UWidget* NativeGetDesiredFocusTarget() const override { return CloseButton; }
    virtual TOptional<FUIInputConfig> GetDesiredInputConfig() const override
    {
        return FUIInputConfig(ECommonInputMode::Menu, EMouseCaptureMode::NoCapture);
    }
    UPROPERTY(meta=(BindWidget)) TObjectPtr<UCommonButtonBase> CloseButton;
};

void UMyMenuScreen::NativeOnActivated()
{
    Super::NativeOnActivated(); // 务必调用 Super
    CloseButton->OnClicked().AddUObject(this, &UMyMenuScreen::DeactivateWidget);
}
void UMyMenuScreen::NativeOnDeactivated()
{
    CloseButton->OnClicked().RemoveAll(this);
    Super::NativeOnDeactivated(); // 务必调用 Super
}
```

### 控件容器（CommonActivatableWidgetContainerBase.h）

`UCommonActivatableWidgetContainerBase` 是 Common UI 控件容器的基类。有两个具体的子类：

- **`UCommonActivatableWidgetStack`** — 仅显示最顶层的控件；停用当前控件会显示上一个（栈行为）。这是正确的栈类——此处不要使用 `UCommonActivatableWidgetSwitcher`，它继承自 `UCommonAnimatedSwitcher`/`UWidgetSwitcher`，是一个完全不同的控件。
- **`UCommonActivatableWidgetQueue`** — FIFO 队列；按顺序显示控件，当前控件停用后前进到下一个。

```cpp
UPROPERTY(meta=(BindWidget)) TObjectPtr<UCommonActivatableWidgetStack> MenuLayer;
UPROPERTY(meta=(BindWidget)) TObjectPtr<UCommonActivatableWidgetQueue> NotificationQueue;

// 将界面推入栈 — AddWidget 在内部创建控件
UMyMenuScreen* Screen = Cast<UMyMenuScreen>(MenuLayer->AddWidget(UMyMenuScreen::StaticClass()));
Screen->ActivateWidget();

// 返回 — 停用会重新激活栈中的上一个控件
Screen->DeactivateWidget();

// 排队通知 — 当前通知完成后播放下一个
NotificationQueue->AddWidget(UMyNotificationWidget::StaticClass());
```

### UCommonButtonBase

使用 `FCommonButtonEvent`（通过 `DECLARE_EVENT` 声明）— 使用 `AddUObject`，而不是 `AddDynamic`：
```cpp
MyButton->OnClicked().AddUObject(this, &UMyScreen::HandleClick);
MyButton->OnClicked().RemoveAll(this); // 在 NativeOnDeactivated 中
```

### UCommonUIActionRouter

处理游戏和 UI 层之间的输入路由；Common UI 通过 `GetDesiredInputConfig` 自动驱动它。需要查询当前输入模式时直接访问：

```cpp
#include "Input/CommonUIActionRouterBase.h"
// Get() 接受 const UWidget& — 在控件内部调用（或传递范围内任意有效的 UWidget）：
UCommonUIActionRouterBase* Router = UCommonUIActionRouterBase::Get(*ContextWidget); // ContextWidget: const UWidget&
if (Router) { /* 查询活跃的输入配置 */ }
```

### 手柄/键盘导航

Common UI 无需额外设置即可提供自动手柄和键盘导航。关键行为：

- `UCommonButtonBase` 在通过方向键或 Tab 导航接收焦点时自动高亮。
- `UCommonActivatableWidget::NativeGetDesiredFocusTarget()` 控制界面激活时哪个控件接收焦点。
- 当控件停用时，Common UI 将焦点恢复到打开它之前活跃的控件——无需手动记录焦点。
- 将 `GetDesiredInputConfig` 绑定到 `ECommonInputMode::Menu` 以在菜单打开时抑制游戏输入。

---

## 6. Slate 基础

Slate 用于编辑器扩展、自定义渲染器，或当 UMG 未暴露所需功能时。

`SWidget` 是所有 Slate 控件的抽象基类。`SCompoundWidget`（如下所示）是自定义控件的典型子类。

```cpp
// 自定义控件 — SMyWidget.h
class SMyWidget : public SCompoundWidget
{
public:
    SLATE_BEGIN_ARGS(SMyWidget)
        : _LabelText(FText::GetEmpty()), _OnClicked() {}
        SLATE_ATTRIBUTE(FText, LabelText)
        SLATE_EVENT(FSimpleDelegate, OnClicked)
    SLATE_END_ARGS()

    void Construct(const FArguments& InArgs);
private:
    TAttribute<FText> LabelText;
    FSimpleDelegate OnClicked;
};

// SMyWidget.cpp
void SMyWidget::Construct(const FArguments& InArgs)
{
    LabelText = InArgs._LabelText;
    OnClicked = InArgs._OnClicked;
    ChildSlot
    [
        SNew(SButton)
        .OnClicked_Lambda([this]() -> FReply { OnClicked.ExecuteIfBound(); return FReply::Handled(); })
        [ SNew(STextBlock).Text(LabelText) ]
    ];
}

// 实例化
TSharedRef<SMyWidget> W = SNew(SMyWidget).LabelText(NSLOCTEXT("UI", "Btn", "Go"));
TSharedPtr<SButton> Btn;
SAssignNew(Btn, SButton).OnClicked(FOnClicked::CreateUObject(this, &UMyClass::Handle));
```

**常用 Slate 控件：** `STextBlock`、`SButton`、`SVerticalBox`、`SHorizontalBox`、`SOverlay`、`SBorder`、`SBox`、`SScrollBox`、`SImage`、`SEditableTextBox`。

**Slate 与 UMG：** 编辑器工具和需要最大控制权时使用 Slate。游戏运行时 UI、Blueprint 可扩展性、动画和 BindWidget 使用 UMG。

---

## 7. MVVM（UE 5.1+，ModelViewViewModel 插件）

```cpp
// ViewModel — MyGameViewModel.h
UCLASS()
class MYGAME_API UMyGameViewModel : public UMVVMViewModelBase
{
    GENERATED_BODY()
public:
    // UE_MVVM_SET_PROPERTY_VALUE：检查相等性，设置值，广播字段变更
    void SetScore(int32 NewScore) { UE_MVVM_SET_PROPERTY_VALUE(Score, NewScore); }
    void SetPlayerName(FText NewName) { UE_MVVM_SET_PROPERTY_VALUE(PlayerName, NewName); }
    int32 GetScore() const { return Score; }
    FText GetPlayerName() const { return PlayerName; }
private:
    UPROPERTY(BlueprintReadOnly, FieldNotify, Getter, meta=(AllowPrivateAccess))
    int32 Score = 0;
    UPROPERTY(BlueprintReadOnly, FieldNotify, Getter, meta=(AllowPrivateAccess))
    FText PlayerName;
};

// 从游戏代码 — UI 通过字段通知自动更新：
void AMyPlayerState::OnScoreChanged(int32 NewScore) { ViewModel->SetScore(NewScore); }
```

在运行时绑定 ViewModel：使用 `NewObject<UMyGameViewModel>(this)` 创建，然后在控件 Blueprint 的 Bindings 面板中配置。控件上的 `UMVVMView` 组件在设置 ViewModel 类后自动处理单向和双向属性绑定。

---

## 常见错误

| 反模式 | 正确做法 |
|---|---|
| 用 `SetVisibility(Hidden)` 来"隐藏"菜单 | 用 `RemoveFromParent()` 停止渲染和输入 |
| HUD 控件使用 `CreateWidget(GetWorld(), ...)` | 使用 `CreateWidget(GetOwningPlayer(), ...)` |
| 为 HUD 使用 `SetInputMode(FInputModeUIOnly())` | 使用 `FInputModeGameAndUI` 或 Common UI 的 `GetDesiredInputConfig` |
| 对 `UCommonButtonBase::OnClicked()` 使用 `AddDynamic` | 使用 `AddUObject` — 它是 `FCommonButtonEvent` 而非 DYNAMIC |
| 在 `NativeTick` 中绑定委托 | 在 `NativeConstruct` 中绑定一次，在 `NativeDestruct` 中解绑 |
| 跳过 `Super::NativeOnActivated/Deactivated` | 务必调用 Super — 它负责路由焦点和输入 |
| 在分屏模式下所有玩家共用一个控件 | 使用 `AddToPlayerScreen` 为每个玩家创建控件 |
| `RemoveFromParent` 后没有 UPROPERTY 引用（控件泄漏） | 持有 `UPROPERTY() TObjectPtr<>` 以防止 GC，或调用 `RemoveFromParent()` 在不再需要时允许 GC |
| Z 轴排序冲突 | 多个控件在同一 Z 轴排序下绘制顺序不确定 | 在 `AddToViewport(ZOrder)` 中使用显式 ZOrder — 较高的值在上层绘制。预留范围：HUD 0-9，菜单 10-19，弹窗 20+ |
| 不可见控件仍在 tick | 带 `NativeTick` 的隐藏控件消耗 CPU | 设置 `SetVisibility(ESlateVisibility::Collapsed)`（从布局中移除）或对不用的控件调用 `RemoveFromParent()`。在 `NativeTick` 中提前退出：`if (!IsVisible()) return;` |

---

## Build.cs

```csharp
PublicDependencyModuleNames.AddRange(new string[] { "UMG", "Slate", "SlateCore" });
PrivateDependencyModuleNames.Add("CommonUI");      // 如果使用 CommonUI
PrivateDependencyModuleNames.Add("CommonInput");   // 如果使用 CommonInput
PrivateDependencyModuleNames.Add("ModelViewViewModel"); // 如果使用 MVVM
```

---

## 相关技能

- `ue-cpp-foundations` — UPROPERTY 元数据说明符、TObjectPtr、模块设置
- `ue-input-system` — 增强输入、FInputModeXxx、输入上下文
- `ue-editor-tools` — 用于编辑器详情面板和自定义工具的 Slate
