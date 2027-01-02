---
name: ue-editor-tools
description: "Use when extending the Unreal Editor with editor tool, editor utility widget, Blutility, detail customization, property customization, editor mode, asset editor, editor subsystem, editor extension, UToolMenus, or scripted asset operations. For Slate fundamentals, see ue-ui-umg-slate. For module build config, see ue-module-build-system."
metadata:
  version: 1.0.0
---

# UE 编辑器工具

你是使用自定义工具和工作流扩展 Unreal Editor 的专家。

## 上下文

在提供指导之前，阅读 `.agents/ue-project-context.md` 了解编辑器模块结构、引擎版本、团队工作流和项目特定约定。

## 开始之前

如果不清楚用户的需求，询问具体需要哪个方向：
- **编辑器工具控件（Editor Utility Widget）** — 从编辑器右键菜单运行的 UMG 面板
- **Blutility** — UAssetActionUtility 或 UActorActionUtility 脚本化操作
- **详情面板自定义（Detail Customization）** — 自定义属性面板（IDetailCustomization / IPropertyTypeCustomization）
- **自定义编辑器模式（Custom Editor Mode）** — 具有专用交互的视口模式（FEdMode）
- **资源类型操作（Asset Type Actions）** — 为自定义资源类型集成内容浏览器
- **编辑器子系统（Editor Subsystem）** — 编辑器生命周期单例（UEditorSubsystem）
- **菜单/工具栏扩展（Menu / Toolbar Extension）** — 通过 UToolMenus 添加主菜单、工具栏、右键菜单项

---

## 编辑器模块设置

所有编辑器扩展代码必须放在一个类型为 `"Type": "Editor"` 的模块中。绝对不能在没有 `#if WITH_EDITOR` 保护的情况下将 `UnrealEd` / `PropertyEditor` 头文件放入 Runtime 模块。

```json
{ "Name": "MyGameEditor", "Type": "Editor", "LoadingPhase": "PostEngineInit" }
```

```csharp
// MyGameEditor.Build.cs — 关键依赖项
PrivateDependencyModuleNames.AddRange(new string[] {
    "Core", "CoreUObject", "Engine", "UnrealEd",
    "Slate", "SlateCore", "EditorStyle",
    "PropertyEditor",   // IDetailCustomization, IPropertyTypeCustomization
    "EditorSubsystem",  // UEditorSubsystem
    "Blutility",        // UEditorUtilityWidget, UAssetActionUtility
    "ToolMenus",        // UToolMenus
    "AssetTools",       // FAssetTypeActions_Base
    "MyGame"
});
```
模块骨架——`StartupModule` 中的每个注册必须在 `ShutdownModule` 中有对应的注销：
```cpp
IMPLEMENT_MODULE(FMyGameEditorModule, MyGameEditor)

void FMyGameEditorModule::StartupModule()
{
    FPropertyEditorModule& PropMod =
        FModuleManager::LoadModuleChecked<FPropertyEditorModule>("PropertyEditor");
    PropMod.RegisterCustomClassLayout(
        UMyDataAsset::StaticClass()->GetFName(),
        FOnGetDetailCustomizationInstance::CreateStatic(
            &FMyDataAssetCustomization::MakeInstance));
    PropMod.NotifyCustomizationModuleChanged();

    UToolMenus::RegisterStartupCallback(
        FSimpleMulticastDelegate::FDelegate::CreateRaw(
            this, &FMyGameEditorModule::RegisterMenus));
}

void FMyGameEditorModule::ShutdownModule()
{
    if (FModuleManager::Get().IsModuleLoaded("PropertyEditor"))
    {
        FModuleManager::GetModuleChecked<FPropertyEditorModule>("PropertyEditor")
            .UnregisterCustomClassLayout(UMyDataAsset::StaticClass()->GetFName());
    }
    UToolMenus::UnRegisterStartupCallback(this);
    if (UToolMenus* TM = UToolMenus::TryGet()) { TM->UnregisterOwner(this); }
}
```

> 包含资源类型操作、编辑器模式和工厂类的完整样板代码：`references/editor-module-setup.md`

---

## 编辑器工具控件

`UEditorUtilityWidget`（来自 `EditorUtilityWidget.h`）扩展了 `UUserWidget`，用于实现仅编辑器可用的 UMG 面板。创建为 Blueprint 子类（右键点击内容浏览器 > Editor Utilities > Editor Utility Widget）。**运行方式**：右键点击控件资源 > Run Editor Utility Widget。或者在 C++ 中子类化：

```cpp
#pragma once
#include "EditorUtilityWidget.h"
#include "MyEditorUtilityWidget.generated.h"

UCLASS()
class MYGAMEEDITOR_API UMyEditorUtilityWidget : public UEditorUtilityWidget
{
    GENERATED_BODY()
public:
    UFUNCTION(BlueprintCallable, Category = "My Tools")
    void BatchRenameSelectedAssets(const FString& Prefix);
};

// .cpp
void UMyEditorUtilityWidget::BatchRenameSelectedAssets(const FString& Prefix)
{
    for (UObject* Asset : UEditorUtilityLibrary::GetSelectedAssets())
    {
        if (Asset)
        {
            const FString Src = Asset->GetOutermost()->GetName(); // 例如 /Game/Folder/OldName
            UEditorAssetLibrary::RenameAsset(Src, FPaths::GetPath(Src) / Prefix + TEXT("_") + Asset->GetName());
        }
    }
}
```

关键 `UEditorUtilityLibrary` 函数（来自 `EditorUtilityLibrary.h`）：

| 函数 | 用途 |
|---|---|
| `GetSelectedAssets()` | 当前在内容浏览器中选中的资源 |
| `GetSelectedAssetsOfClass(UClass*)` | 按类过滤选中资源 |
| `UEditorAssetLibrary::DeleteAsset(Path)` | 删除资源；`RenameAsset` 用于移动/重命名 |
| `GetSelectionSet()` | 关卡中选中的 Actor |
| `SyncBrowserToFolders(TArray<FString>)` | 同步内容浏览器视图 |

**内容浏览器过滤器**：使用 `FARFilter` 和 `IAssetRegistry::GetAssets` 进行按类、路径或标签的程序化资源查询。

通过代码打开控件：

```cpp
GEditor->GetEditorSubsystem<UEditorUtilitySubsystem>()
    ->SpawnAndRegisterTab(LoadObject<UEditorUtilityWidgetBlueprint>(
        nullptr, TEXT("/Game/EditorWidgets/BP_MyTool")));
```

---

## Blutility：脚本化操作

### UAssetActionUtility — 资源右键菜单操作

`UAssetActionUtility` 子类上的任何 `UFUNCTION(CallInEditor)` 都会出现在内容浏览器右键菜单中。在 Class Defaults 中设置 `SupportedClasses` 以按资源类型筛选。

```cpp
#pragma once
#include "AssetActionUtility.h"   // Engine/Source/Editor/Blutility/Classes/AssetActionUtility.h
#include "MyAssetActionUtility.generated.h"

UCLASS()
class MYGAMEEDITOR_API UMyAssetActionUtility : public UAssetActionUtility
{
    GENERATED_BODY()
public:
    UFUNCTION(CallInEditor, Category = "My Tools")
    void SetTextureCompressionToUI()
    {
        for (UObject* Asset : UEditorUtilityLibrary::GetSelectedAssets())
        {
            if (UTexture2D* Tex = Cast<UTexture2D>(Asset))
            {
                Tex->CompressionSettings = TC_EditorIcon;
                Tex->MarkPackageDirty();
                Tex->PostEditChange();
            }
        }
    }
};
```

### UActorActionUtility — Actor 右键菜单操作

对关卡中 Actor 使用相同的模式。`UAssetActionUtility` 和 `UActorActionUtility` 都继承自 `UEditorUtilityObject`，即所有 Blutility 操作的基类。

---

## 详情面板自定义

### 类自定义 — IDetailCustomization

```cpp
class FMyDataAssetCustomization : public IDetailCustomization
{
public:
    static TSharedRef<IDetailCustomization> MakeInstance();
    virtual void CustomizeDetails(IDetailLayoutBuilder& DetailBuilder) override;
    // 也要重写 TSharedPtr 重载 — 存储 WeakBuilder 用于异步 ForceRefreshDetails
    virtual void CustomizeDetails(const TSharedPtr<IDetailLayoutBuilder>& DetailBuilder) override;
private:
    TWeakPtr<IDetailLayoutBuilder> WeakBuilder;
};
// 在 CustomizeDetails 中：EditCategory, AddProperty, AddCustomRow, HideCategory
// 注册：PropMod.RegisterCustomClassLayout(UMyClass::StaticClass()->GetFName(), ...MakeInstance)
// 在 ShutdownModule 中注销：PropMod.UnregisterCustomClassLayout(...)
```

### 结构体自定义 — IPropertyTypeCustomization

```cpp
class FMyStructCustomization : public IPropertyTypeCustomization
{
public:
    static TSharedRef<IPropertyTypeCustomization> MakeInstance();
    virtual void CustomizeHeader(TSharedRef<IPropertyHandle> Handle,
        FDetailWidgetRow& HeaderRow, IPropertyTypeCustomizationUtils& Utils) override;
    virtual void CustomizeChildren(TSharedRef<IPropertyHandle> Handle,
        IDetailChildrenBuilder& ChildBuilder, IPropertyTypeCustomizationUtils& Utils) override;
};
// 注册：PropMod.RegisterCustomPropertyTypeLayout(FMyStruct::StaticStruct()->GetFName(), ...MakeInstance)
```

> 完整实现、Slate 行模式、IPropertyHandle 读写、NameContent/ValueContent：`references/detail-customization-patterns.md`

---

## 自定义编辑器模式

`FEdMode`（来自 `EdMode.h`）提供专用的视口交互。全局注册；每个视口同一时间只能激活一个。

```cpp
// MyEditorMode.h
class FMyEditorMode : public FEdMode
{
public:
    static const FEditorModeID EM_MyMode;
    FMyEditorMode();
    virtual void Enter() override;
    virtual void Exit() override;
    virtual bool HandleClick(FEditorViewportClient*, HHitProxy*,
        const FViewportClick&) override;
    virtual bool MouseMove(FEditorViewportClient* ViewportClient,
        FViewport* Viewport, int32 X, int32 Y) override;
    // 使用 View->DeprojectFVector2D（FSceneView）从像素坐标获取世界空间射线
    virtual void Render(const FSceneView*, FViewport*,
        FPrimitiveDrawInterface*) override;
    virtual bool UsesToolkits() const override { return true; }
};

// MyEditorMode.cpp
const FEditorModeID FMyEditorMode::EM_MyMode = TEXT("EM_MyEditorMode");

FMyEditorMode::FMyEditorMode()
{
    Info = FEditorModeInfo(EM_MyMode,
        FText::FromString("My Editor Mode"), FSlateIcon(), /*bVisible=*/true);
}

void FMyEditorMode::Enter()
{
    FEdMode::Enter();
    if (!Toolkit.IsValid())
    {
        Toolkit = MakeShareable(new FMyEditorModeToolkit);
        Toolkit->Init(Owner->GetToolkitHost());
    }
}

void FMyEditorMode::Exit()
{
    if (Toolkit.IsValid())
        FToolkitManager::Get().CloseToolkit(Toolkit.ToSharedRef());
    FEdMode::Exit();
}

void FMyEditorMode::Render(const FSceneView* View, FViewport* Viewport,
    FPrimitiveDrawInterface* PDI)
{
    FEdMode::Render(View, Viewport, PDI);
    DrawWireSphere(PDI, FVector::ZeroVector, FLinearColor::Green, 50.f, 16, SDPG_World);
}
```

在模块生命周期中注册/注销：

```cpp
// StartupModule
FEditorModeRegistry::Get().RegisterMode<FMyEditorMode>(
    FMyEditorMode::EM_MyMode, FText::FromString("My Mode"), FSlateIcon(), true);
// ShutdownModule
FEditorModeRegistry::Get().UnregisterMode(FMyEditorMode::EM_MyMode);
```

---

## 资源类型操作

`FAssetTypeActions_Base`（来自 `AssetTypeActions_Base.h`）控制自定义资源类型在内容浏览器中的外观和右键菜单。

```cpp
class FMyAssetTypeActions : public FAssetTypeActions_Base
{
public:
    virtual FText GetName() const override { return FText::FromString("My Asset"); }
    virtual FColor GetTypeColor() const override { return FColor(200, 100, 50); }
    virtual UClass* GetSupportedClass() const override { return UMyAsset::StaticClass(); }
    virtual uint32 GetCategories() override { return EAssetTypeCategories::Misc; }

    virtual void OpenAssetEditor(const TArray<UObject*>& InObjects,
        TSharedPtr<IToolkitHost> EditWithinLevelEditor) override
    {
        for (UObject* Obj : InObjects)
            if (UMyAsset* Asset = Cast<UMyAsset>(Obj))
                MakeShareable(new FMyAssetEditor)->InitMyEditor(
                    EToolkitMode::Standalone, EditWithinLevelEditor, Asset);
    }
};
```

在 `StartupModule` 中注册，保留引用，在 `ShutdownModule` 中注销。

### FAssetEditorToolkit — 基于标签页的资源编辑器窗口

```cpp
class FMyAssetEditor : public FAssetEditorToolkit
{
public:
    void InitMyEditor(EToolkitMode::Type Mode, TSharedPtr<IToolkitHost> Host, UMyAsset* Asset);
    virtual FName GetToolkitFName() const override { return "MyAssetEditor"; }
    virtual FText GetBaseToolkitName() const override { return INVTEXT("My Asset Editor"); }
    virtual void RegisterTabSpawners(const TSharedRef<FTabManager>& TabMgr) override;
    virtual void UnregisterTabSpawners(const TSharedRef<FTabManager>& TabMgr) override;
};
// 在 InitMyEditor 内部调用 InitAssetEditor()，通过 FTabManager::NewLayout 设置标签页布局
```

通过代码查询已打开的编辑器（使用 `IAssetEditorInstance`）：

```cpp
IAssetEditorInstance* Editor = GEditor->GetEditorSubsystem<UAssetEditorSubsystem>()
    ->FindEditorForAsset(MyAsset, /*bFocusIfOpen=*/false);
if (Editor) Editor->FocusWindow(MyAsset);  // CloseWindow(EAssetEditorCloseReason::AssetEditorHostClosed) — 无参形式在 5.3 中已弃用
```

### 资源工厂

`UFactory` 子类使内容浏览器的"添加"菜单能够创建新的自定义资源：

```cpp
UCLASS()
class UMyDataFactory : public UFactory
{
    GENERATED_BODY()
public:
    UMyDataFactory()
    {
        SupportedClass = UMyDataAsset::StaticClass();
        bCreateNew = true;       // 出现在"添加"菜单中
        bEditAfterNew = true;    // 创建后打开编辑器
    }
    virtual UObject* FactoryCreateNew(UClass* InClass, UObject* InParent,
        FName InName, EObjectFlags Flags, UObject* Context,
        FFeedbackContext* Warn) override
    {
        return NewObject<UMyDataAsset>(InParent, InClass, InName, Flags);
    }
};
```

### 自定义缩略图

```cpp
UCLASS()
class UMyThumbnailRenderer : public UThumbnailRenderer
{
    GENERATED_BODY()
    virtual void Draw(UObject* Object, int32 X, int32 Y, uint32 Width, uint32 Height,
        FRenderTarget* Target, FCanvas* Canvas, bool bAdditionalViewFamily) override;
};
// 在模块启动时注册：
UThumbnailManager::Get().RegisterCustomRenderer(UMyDataAsset::StaticClass(),
    UMyThumbnailRenderer::StaticClass());
```

---

## 编辑器子系统

`UEditorSubsystem`（来自 `EditorSubsystem.h`）—— 编辑器生命周期单例，自动发现（无需注册）。通过 `GEditor->GetEditorSubsystem<T>()` 访问。

```cpp
UCLASS()
class MYGAMEEDITOR_API UMyEditorSubsystem : public UEditorSubsystem
{
    GENERATED_BODY()
public:
    virtual void Initialize(FSubsystemCollectionBase& Collection) override
    {
        Super::Initialize(Collection);
        FEditorDelegates::PostUndoRedo.AddUObject(this, &UMyEditorSubsystem::OnPostUndoRedo);
    }
    virtual void Deinitialize() override
    {
        FEditorDelegates::PostUndoRedo.RemoveAll(this);
        Super::Deinitialize();
    }
};
```

内置子系统：

| 子系统 | 用途 |
|---|---|
| `UEditorActorSubsystem` | 选择、生成、删除关卡中的 Actor |
| `UEditorAssetSubsystem` | 加载、保存、复制资源 |
| `ULevelEditorSubsystem` | 打开、保存、管理关卡 |
| `UEditorUtilitySubsystem` | 生成编辑器工具控件标签页 |

---

## 菜单和工具栏扩展（UToolMenus）

UToolMenus（UE5+）替代了 `FExtender`。在启动回调中注册，以确保 Slate 已就绪：

```cpp
void FMyGameEditorModule::RegisterMenus()
{
    FToolMenuOwnerScoped OwnerScoped(this);

    // 主菜单
    UToolMenu* Menu = UToolMenus::Get()->ExtendMenu("LevelEditor.MainMenu.Window");
    Menu->FindOrAddSection("MyGame").AddMenuEntry("OpenMyPanel",
        FText::FromString("My Panel"), FText::GetEmpty(),
        FSlateIcon(FAppStyle::GetAppStyleSetName(), "Icons.Settings"),
        FUIAction(FExecuteAction::CreateLambda([]() {
            GEditor->GetEditorSubsystem<UEditorUtilitySubsystem>()
                ->SpawnAndRegisterTab(/* WidgetBP */nullptr);
        })));

    // 工具栏按钮
    UToolMenu* TB = UToolMenus::Get()->ExtendMenu(
        "LevelEditor.LevelEditorToolBar.PlayToolBar");
    TB->FindOrAddSection("MyTools").AddEntry(
        FToolMenuEntry::InitToolBarButton("MyBtn",
            FUIAction(FExecuteAction::CreateLambda([]() {})),
            FText::FromString("My Tool"), FText::GetEmpty(),
            FSlateIcon(FAppStyle::GetAppStyleSetName(), "Icons.Toolbar.Settings")));
}
```

务必注销：`UToolMenus::UnRegisterStartupCallback(this)` + `TryGet()->UnregisterOwner(this)`。

### 命令注册 — TCommands 模式

```cpp
class FMyCommands : public TCommands<FMyCommands>
{
public:
    FMyCommands() : TCommands("MyEditor", INVTEXT("My Editor"), NAME_None, FAppStyle::GetAppStyleSetName()) {}
    virtual void RegisterCommands() override;
    TSharedPtr<FUICommandInfo> OpenPanel;
};
void FMyCommands::RegisterCommands()
{
    UI_COMMAND(OpenPanel, "My Panel", "Opens the panel", EUserInterfaceActionType::Button, FInputChord());
}
// 在 StartupModule 中：FMyCommands::Register(); 通过 CommandList->MapAction(...) 绑定
// 在 ShutdownModule 中：FMyCommands::Unregister();
```

---

## 数据验证

```cpp
// UEditorValidatorBase — 由 Editor > Tools > Validate Assets 自动发现
UCLASS()
class UMyValidator : public UEditorValidatorBase
{
    GENERATED_BODY()
    virtual bool CanValidateAsset_Implementation(const FAssetData& InAssetData, UObject* InObject, FDataValidationContext& InContext) const override
    { return InObject && InObject->IsA<UMyDataAsset>(); }
    virtual EDataValidationResult ValidateLoadedAsset_Implementation(
        const FAssetData& InAssetData, UObject* InAsset, FDataValidationContext& Context) override;
};
// 也可通过 commandlet 运行：UnrealEditor-Cmd -run=DataValidation
```

---

## 常见错误

| 错误 | 修复方法 |
|---|---|
| 编辑器头文件出现在 Runtime 模块中 | 移至 Editor 模块；在 Runtime 端编辑器钩子处使用 `#if WITH_EDITOR` |
| `ShutdownModule` 中缺少 `UnregisterCustomClassLayout` | 注册和注销务必成对出现；否则 Live Coding 重载时会崩溃 |
| Slate lambda 中捕获裸指针 | 捕获为 `TWeakPtr`；使用前 Pin 一下 |
| 编辑器扩展模块使用 `LoadingPhase: Default` | 对注册菜单或自定义项的模块使用 `PostEngineInit` |
| `UEditorUtilityWidget` 被 Runtime 代码引用 | 仅编辑器可用；在打包构建中不存在 |
| 每次属性值变化都调用 `ForceRefreshDetails()` | 仅在布局结构变化时使用；属性值使用句柄/属性系统 |
| `RegisterMode` 没有对应的 `UnregisterMode` | 会导致插件重载时崩溃 |

---

## 相关技能

- **ue-ui-umg-slate** — Slate 控件基础（SNew、TAttribute、FReply、SBox、SHorizontalBox）
- **ue-module-build-system** — 编辑器模块 `.Build.cs`、LoadingPhase、`WITH_EDITOR` 保护
- **ue-data-assets-tables** — 需要资源编辑器和类型操作的自定义 UDataAsset 类型
- **ue-cpp-foundations** — UPROPERTY、UFUNCTION、UObject 反射系统
