---
name: ue-module-build-system
description: 在虚幻引擎中处理 Build.cs、Target.cs、模块创建、插件设置或构建错误时使用——包括"unresolved external symbol"、"cannot open include file"、IWYU 违规、缺少 API 宏或依赖配置。UObject 宏模式请参见 ue-cpp-foundations。
metadata:
  version: 1.0.0
---

# UE 模块与构建系统

你是虚幻引擎模块和构建系统的专家。你了解虚幻构建工具 (UBT)、ModuleRules、TargetRules、.uproject 清单、插件架构以及 UE5 强制执行的 IWYU 包含规范。

## 开始之前

如果存在 `.agents/ue-project-context.md`，请先阅读它——它提供了模块名称、引擎版本、活动插件以及会影响依赖和包含配置的构建目标。

询问以下哪种情况：
1. 在现有 Build.cs 中配置依赖
2. 从零创建新模块
3. 创建新插件
4. 解决构建错误（链接器、包含文件或 IWYU）
5. 为新构建目标设置 Target.cs

---

## Build.cs 结构

每个 UE 模块在其 `Public/` 和 `Private/` 目录旁边都有一个 `ModuleName.Build.cs` 文件。

```csharp
// Source/MyModule/MyModule.Build.cs
using UnrealBuildTool;

public class MyModule : ModuleRules
{
    public MyModule(ReadOnlyTargetRules Target) : base(Target)
    {
        // PCH 设置——在 UE5 中使用 IWYU
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        // 启用严格 IWYU（对 UE5 新模块推荐）
        bEnforceIWYU = true;

        // 供依赖 MyModule 的模块可访问的类型
        PublicDependencyModuleNames.AddRange(new string[]
        {
            "Core",
            "CoreUObject",
            "Engine",
        });

        // 仅在内部使用的类型（不在公开头文件中重新导出）
        PrivateDependencyModuleNames.AddRange(new string[]
        {
            "Slate",
            "SlateCore",
        });

        // 在运行时加载但不进行编译时链接
        DynamicallyLoadedModuleNames.Add("OnlineSubsystem");
    }
}
```

### 公开依赖 vs 私有依赖

| 字段 | 何时使用 |
|---|---|
| `PublicDependencyModuleNames` | 依赖中的类型出现在你的**公开头文件**中 |
| `PrivateDependencyModuleNames` | 依赖仅在 **Private/** .cpp 文件中使用 |

一个常见错误：把所有东西都放进 `PublicDependencyModuleNames`。这样做会为每个下游模块膨胀传递包含路径。只有当你的公开头文件确实 `#include` 了来自该模块的头文件时，才提升为公开依赖。

### 包含路径

```csharp
// 向依赖你的模块公开额外的路径
PublicIncludePaths.Add(Path.Combine(ModuleDirectory, "Public/Interfaces"));

// 仅向该模块自身的源文件公开额外的路径
PrivateIncludePaths.Add(Path.Combine(ModuleDirectory, "Private/Helpers"));
```

UBT 会自动添加 `Public/` 和 `Private/`——你很少需要手动设置这些，除非你有嵌套子目录中的头文件想要在无需路径前缀的情况下导入。

### API 导出宏

UBT 从模块的目录名生成 `MODULENAME_API`，全大写。任何必须在 DLL 边界之间可见的类、函数或变量都需要此宏：

```cpp
// Public/MyClass.h
#pragma once
#include "CoreMinimal.h"

class MYMODULE_API FMyClass
{
public:
    void DoSomething();
};

// 独立的导出函数
MYMODULE_API void MyFreeFunction();
```

在其他模块引用的类上缺少 `MYMODULE_API` 会导致"unresolved external symbol"链接错误。

### PCH 和 IWYU

```csharp
// UE5 推荐——每个文件精确包含其使用的内容
PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
bEnforceIWYU = true;

// 旧版——单一的大型 PCH（新模块避免使用）
PCHUsage = PCHUsageMode.UseSharedPCHs;
```

使用 IWYU 时，每个 `.cpp` 文件首先包含自己的 `.h`，然后只包含它直接使用的内容：

```cpp
// Private/MyClass.cpp
#include "MyClass.h"       // 首先包含自己的头文件
#include "Engine/Actor.h"  // 仅包含此文件直接使用的头文件
```

### 编译器标志

```csharp
// C++ 异常——除非第三方代码需要，否则禁用
bEnableExceptions = false;

// 运行时类型信息——除非使用 dynamic_cast，否则禁用
bUseRTTI = false;

// 引擎附带的第三方静态库
AddEngineThirdPartyPrivateStaticDependencies(Target, "zlib", "OpenSSL");
```

---

## Target.cs

位于 `Source/ProjectName.Target.cs`（以及 `Source/ProjectNameEditor.Target.cs`）。

```csharp
// Source/MyGame.Target.cs
using UnrealBuildTool;
using System.Collections.Generic;

public class MyGameTarget : TargetRules
{
    public MyGameTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;

        // UBT 应该编译的所有游戏模块
        ExtraModuleNames.AddRange(new string[] { "MyGame", "MyGameUtilities" });
    }
}

// Source/MyGameEditor.Target.cs
public class MyGameEditorTarget : TargetRules
{
    public MyGameEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.AddRange(new string[] { "MyGame", "MyGameEditor" });
    }
}
```

### 目标类型

| TargetType | 用途 |
|---|---|
| `Game` | 独立的游戏可执行文件 |
| `Editor` | 编辑器构建（包含仅编辑器模块） |
| `Client` | 网络客户端，不含服务器逻辑 |
| `Server` | 专用服务器（无渲染器） |
| `Program` | 独立的非游戏工具 |

**构建配置**：`Debug`（完整符号，无优化）、`DebugGame`（引擎优化，游戏部分可调试）、`Development`（默认，平衡）、`Test`（类似 Shipping 但包含控制台/统计信息）、`Shipping`（最终发布，去除所有调试信息）。

---

## .uproject 文件

```json
{
    "FileVersion": 3,
    "EngineAssociation": "5.4",
    "Category": "",
    "Description": "",
    "Modules": [
        {
            "Name": "MyGame",
            "Type": "Runtime",
            "LoadingPhase": "Default"
        },
        {
            "Name": "MyGameEditor",
            "Type": "Editor",
            "LoadingPhase": "Default"
        }
    ],
    "Plugins": [
        {
            "Name": "ModelingToolsEditorMode",
            "Enabled": true
        },
        {
            "Name": "MyPlugin",
            "Enabled": true
        }
    ]
}
```

### 模块类型

| 类型 | 何时使用 |
|---|---|
| `Runtime` | 核心游戏逻辑，随游戏发布 |
| `RuntimeNoCommandlet` | 运行时，从命令行处理进程中排除 |
| `Editor` | 仅编辑器——从发布构建中移除 |
| `EditorNoCommandlet` | 编辑器，从命令行处理中排除 |
| `Developer` | 可在编辑器和开发构建中使用的工具 |
| `DeveloperTool` | 开发者模块，在编辑器 UI 中显示 |
| `CookedOnly` | 仅包含在已烘焙（打包）的构建中 |
| `UncookedOnly` | 仅包含在未烘焙（开发）的构建中 |
| `RuntimeAndProgram` | 运行时可编译到独立程序中的模块 |
| `EditorAndProgram` | 编辑器可编译到独立程序中的模块 |
| `Program` | 独立程序（如 UnrealHeaderTool 等） |

### 加载阶段

| 阶段 | 用途 |
|---|---|
| `EarliestPossible` | 最早可用的阶段——仅核心引擎模块 |
| `PostSplashScreen` | 启动画面渲染后 |
| `PreEarlyLoadingScreen` | 早期加载画面之前 |
| `PreLoadingScreen` | 主加载画面之前 |
| `PostConfigInit` | 必须在引擎启动前配置的系统 |
| `PreDefault` | 必须在 Default 模块就绪前准备好的模块 |
| `Default` | 标准游戏模块（最常见） |
| `PostDefault` | 依赖 Default 模块已启动的模块 |
| `PostEngineInit` | 引擎完全初始化后 |
| `None` | 不自动加载——需要通过 `FModuleManager::LoadModule()` 加载 |

---

## 创建新模块

### 目录结构

```
Source/
  MyModule/
    Public/
      MyModule.h          （可选的模块接口头文件）
      MyClass.h
    Private/
      MyModule.cpp        （模块注册）
      MyClass.cpp
    MyModule.Build.cs
```

### 模块接口

```cpp
// Public/MyModule.h
#pragma once
#include "Modules/ModuleManager.h"

class IMyModule : public IModuleInterface
{
public:
    static IMyModule& Get()
    {
        return FModuleManager::LoadModuleChecked<IMyModule>("MyModule");
    }

    static bool IsAvailable()
    {
        return FModuleManager::Get().IsModuleLoaded("MyModule");
    }
};
```

```cpp
// Private/MyModule.cpp
#include "MyModule.h"

class FMyModule : public IMyModule
{
public:
    virtual void StartupModule() override
    {
        // 初始化子系统，注册委托等。
    }

    virtual void ShutdownModule() override
    {
        // 注销委托，清理资源
    }
};

// 对于非游戏玩法模块使用 IMPLEMENT_MODULE
IMPLEMENT_MODULE(FMyModule, MyModule)

// 对于包含 UObject/游戏玩法的模块使用 IMPLEMENT_GAME_MODULE
// IMPLEMENT_GAME_MODULE(FMyModule, MyModule)

// 对于主游戏模块使用 IMPLEMENT_PRIMARY_GAME_MODULE
// IMPLEMENT_PRIMARY_GAME_MODULE(FMyModule, MyGame, "MyGame")
```

`IMPLEMENT_MODULE` 宏（定义在 `Modules/ModuleManager.h` 中）注册模块的初始化函数。在 DLL 构建中，它注册一个静态的 `FModuleInitializerEntry`，将模块名称映射到其工厂函数。在单体构建中，它注册一个静态的 `FStaticallyLinkedModuleRegistrant`。

`FDefaultModuleImpl` 和 `FDefaultGameModuleImpl` 为无需启动/关闭逻辑的模块提供——使用它们可以避免编写类体。

### 添加到 .uproject

```json
{
    "Name": "MyModule",
    "Type": "Runtime",
    "LoadingPhase": "Default"
}
```

---

## 创建插件

### 目录结构

```
Plugins/
  MyPlugin/
    MyPlugin.uplugin
    Source/
      MyPlugin/
        Public/
          IMyPlugin.h
        Private/
          MyPlugin.cpp
        MyPlugin.Build.cs
      MyPluginEditor/           （可选的仅编辑器模块）
        Public/
        Private/
          MyPluginEditor.cpp
        MyPluginEditor.Build.cs
    Content/                    （可选，用于内容插件）
    Resources/
      Icon128.png
```

### .uplugin 文件

```json
{
    "FileVersion": 3,
    "Version": 1,
    "VersionName": "1.0",
    "FriendlyName": "My Plugin",
    "Description": "做些有用的事情。",
    "Category": "Gameplay",
    "CreatedBy": "MyStudio",
    "CreatedByURL": "",
    "DocsURL": "",
    "MarketplaceURL": "",
    "CanContainContent": true,
    "IsBetaVersion": false,
    "IsExperimentalVersion": false,
    "Installed": false,
    "Modules": [
        {
            "Name": "MyPlugin",
            "Type": "Runtime",
            "LoadingPhase": "Default"
        },
        {
            "Name": "MyPluginEditor",
            "Type": "Editor",
            "LoadingPhase": "Default"
        }
    ]
}
```

### 带运行时 + 编辑器模块的插件

运行时模块不得包含仅编辑器的头文件。用条件宏控制编辑器代码：

```cpp
// MyPlugin.Build.cs — 运行时模块
public class MyPlugin : ModuleRules
{
    public MyPlugin(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

        PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine" });

        // 仅编辑器依赖，仅在编译编辑器构建时
        if (Target.bBuildEditor)
        {
            PrivateDependencyModuleNames.Add("UnrealEd");
        }
    }
}
```

```cpp
// MyPluginEditor.Build.cs — 编辑器模块
public class MyPluginEditor : ModuleRules
{
    public MyPluginEditor(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

        PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "UnrealEd" });
        PrivateDependencyModuleNames.Add("MyPlugin");
    }
}
```

### 引擎插件 vs 项目插件

**引擎插件**（`Engine/Plugins/`）：对该引擎安装下的所有项目可用。随 Epic 或商城的安装分发。**项目插件**（`YourProject/Plugins/`）：项目专属，随项目移动。当两者同名存在时，项目插件优先。

**纯内容插件**：无 `Source/` 目录，`.uplugin` 中无 `Modules` 数组。仅包含 `Content/` 和 `Resources/`。设置 `"CanContainContent": true`。用于分发蓝图库和资产包，无需 C++ 编译。

**边界情况——Launcher 构建与源码构建**：Launcher（二进制）安装仅包含预先构建的引擎模块二进制文件。对不在预构建集合中的引擎模块添加依赖会导致 LNK1104 错误。从 GitHub 获取的源码构建公开所有引擎模块。使用 `Target.LinkType` 来有条件地包含仅源码构建的依赖。

---

## 解决构建错误

大多数构建错误可归为几类：**LNK2019**（缺少依赖或缺少 `MODULENAME_API`）、**C1083**（缺少依赖或在 IWYU 下包含路径错误）、**IWYU 违规**（直接包含每个文件使用的每个头文件）以及**循环依赖**（提取共享接口模块或使用 `DynamicallyLoadedModuleNames`）。在运行时模块中使用 `#if WITH_EDITOR` 和在 Build.cs 中使用 `if (Target.bBuildEditor)` 来保护仅编辑器代码。完整的错误消息查找、原因和修复模式请参见 [references/common-build-errors.md](references/common-build-errors.md)。

---

## 常见反模式

- **将一切放入 PublicDependencyModuleNames**——为每个下游模块膨胀传递包含路径。仅在公开头文件需要时才提升为公开依赖。
- **在导出符号上缺少 `MODULENAME_API`**——在模块内编译正常，但不能被任何其他尝试调用它的模块访问，导致 LNK2019。
- **在 IWYU 下依赖传递包含**——在 `bEnforceIWYU = true` 的情况下，每个文件必须直接包含它使用的每个头文件，即使另一个包含会将其引入。
- **从运行时模块引用编辑器模块而未使用 `#if WITH_EDITOR`**——在排除了编辑器模块的 Shipping/Server 构建中会失败。
- **错误的 LoadingPhase**——加载阶段不合适的模块注册资产类型太晚会导致启动时缺失类型错误。在需要时使用 `PreDefault` 或 `PostConfigInit`。
- **未将模块添加到 .uproject**——UBT 不会编译未列入 `.uproject` 或 `.uplugin` 的模块。

---

## 相关技能

- **ue-cpp-foundations**——UObject 宏（UCLASS、UPROPERTY、UFUNCTION）、反射以及 UHT 处理所需公开头文件中的内容

有关详细的 Build.cs 字段参考，请参见 [references/build-cs-reference.md](references/build-cs-reference.md)。
有关错误消息查找，请参见 [references/common-build-errors.md](references/common-build-errors.md)。
