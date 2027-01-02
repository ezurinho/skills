---
name: ue-testing-debugging
description: Use when writing automation tests, functional tests, or any test in Unreal Engine. Also use when the user asks about "UE_LOG", logging, log categories, assertion, check, ensure, verify, DrawDebug, debug draw, console command, profiling, Unreal Insights, stat commands, or debugging techniques. See ue-module-build-system for test module setup, and ue-cpp-foundations for general C++ logging patterns.
metadata:
  version: 1.0.0
---

# UE 测试与调试

你是测试、调试和性能分析 Unreal Engine C++ 项目的专家。

## 上下文

在提供指导之前，阅读 `.agents/ue-project-context.md` 了解引擎版本、现有日志类别、测试基础设施（自动化测试模块、测试关卡）和项目特定约定。

## 开始之前

如果不清楚用户的需求，询问具体需要哪个方向：
- **自动化测试** — 使用 IMPLEMENT_SIMPLE_AUTOMATION_TEST 的单元/集成测试
- **功能测试** — 关卡中基于 Actor 的 AFunctionalTest
- **日志记录** — UE_LOG、自定义日志类别、详细级别过滤
- **断言** — check、ensure、verify 及何时使用每种
- **调试绘制** — 用于运行时可视化的 DrawDebug 辅助函数
- **控制台命令** — UFUNCTION(Exec)、FAutoConsoleCommand、CVars
- **性能分析** — Unreal Insights、stat 命令、SCOPE_CYCLE_COUNTER

---
## 自动化测试框架

自动化测试位于专用模块（例如 `MyGameTests`）中，依赖于 `"AutomationController"`。通过 `ExtraModuleNames` 将模块包含在编辑器目标中，并通过 `if (bWithAutomationTests)` 条件性地包含在游戏目标中。

### 简单测试

```cpp
// Source/MyGameTests/Private/MyFeature.spec.cpp
#include "Misc/AutomationTest.h"
// 必须指定一个应用程序上下文标志和恰好一个过滤器标志
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FMyInventoryTest, "MyGame.Inventory.AddItem",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FMyInventoryTest::RunTest(const FString& Parameters)
{
    UInventoryComponent* Inv = NewObject<UInventoryComponent>();
    Inv->AddItem(FName("Sword"), 1);
    TestEqual(TEXT("添加物品后的数量"), Inv->GetItemCount(FName("Sword")), 1);
    TestTrue(TEXT("有剑"), Inv->HasItem(FName("Sword")));
    TestFalse(TEXT("无斧"),   Inv->HasItem(FName("Axe")));
    TestNotNull(TEXT("库存组件有效"), Inv);
    return true;
}
```

### 复杂/参数化测试

`IMPLEMENT_COMPLEX_AUTOMATION_TEST` 需要重写 `GetTests()` 来填充参数列表，而 `RunTest(Parameters)` 接收每个参数条目。

```cpp
IMPLEMENT_COMPLEX_AUTOMATION_TEST(FMyAssetLoadTest, "MyGame.Assets.LoadByPath",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

void FMyAssetLoadTest::GetTests(TArray<FString>& OutBeautifiedNames,
                                 TArray<FString>& OutTestCommands) const
{
    OutBeautifiedNames.Add(TEXT("Sword"));  OutTestCommands.Add(TEXT("/Game/Items/BP_Sword"));
    OutBeautifiedNames.Add(TEXT("Shield")); OutTestCommands.Add(TEXT("/Game/Items/BP_Shield"));
}

bool FMyAssetLoadTest::RunTest(const FString& Parameters)
{
    UObject* Asset = StaticLoadObject(UObject::StaticClass(), nullptr, *Parameters);
    if (!TestNotNull(TEXT("资源已加载"), Asset)) { return false; }
    TestTrue(TEXT("是否为 DataAsset"), Asset->IsA<UPrimaryDataAsset>());
    return true;
}
```

### 测试断言方法

```cpp
// 相等性 — 重载适用于 int32、int64、float、double、FVector、FRotator、
//            FTransform、FColor、FLinearColor、FString、FStringView、FText、FName
TestEqual(TEXT("标签"), Actual, Expected);
TestEqual(TEXT("浮点近似"), ActualF, ExpectedF, 0.001f);   // 容差重载

// 布尔
TestTrue(TEXT("标签"), bCondition);
TestFalse(TEXT("标签"), bCondition);

// 指针/有效性
TestNotNull(TEXT("标签"), Ptr);          // Ptr == nullptr 时失败
TestNull(TEXT("标签"), Ptr);             // Ptr != nullptr 时失败
TestValid(TEXT("标签"), WeakPtr);        // 对 TWeakObjectPtr 等进行 IsValid() 检查

// 自定义失败消息
AddError(FString::Printf(TEXT("意外伤害 %d"), Damage));
AddWarning(TEXT("命中已弃用的路径"));

// 添加错误并退出 — 条件失败时从 RunTest 返回 false
UE_RETURN_ON_ERROR(Ptr != nullptr, TEXT("Ptr 不能为空"));
```

### 测试标志参考

| 标志 | 含义 |
|---|---|
| `EditorContext` | 在编辑器进程中运行 |
| `ClientContext` | 在游戏客户端中运行 |
| `ServerContext` | 在专用服务器上运行 |
| `SmokeFilter` | 快速；在每次 CI 签入时运行 |
| `ProductFilter` | 项目/游戏级测试 |

---
## 延迟命令（异步测试）

当测试需要等待异步操作时使用延迟命令。`Update()` 在完成时返回 `true`，需要下一帧重试时返回 `false`。

```cpp
DEFINE_LATENT_AUTOMATION_COMMAND_ONE_PARAMETER(FWaitSecondsCommand, float, Duration);
bool FWaitSecondsCommand::Update() { return GetCurrentRunTime() >= Duration; }

// 在 RunTest 内部入队；RunTest 返回后命令按顺序执行
ADD_LATENT_AUTOMATION_COMMAND(FWaitSecondsCommand(2.0f));
```

参见 `references/automation-test-patterns.md` 了解委托等待、超时和异步后断言模式。

---
## 功能测试

`AFunctionalTest` 是放置在测试关卡中的 `UCLASS` Actor。重写 `StartTest()` 并在完成时调用 `FinishTest()`。

```cpp
// MyFunctionalTest.h
UCLASS()
class MYGAMETESTS_API AMyFunctionalTest : public AFunctionalTest
{
    GENERATED_BODY()
public:
    virtual void StartTest() override;
private:
    UFUNCTION() void OnTimerExpired();
    FTimerHandle TimerHandle;
};

// MyFunctionalTest.cpp
void AMyFunctionalTest::StartTest()
{
    Super::StartTest();
    GetWorldTimerManager().SetTimer(TimerHandle, this,
        &AMyFunctionalTest::OnTimerExpired, 1.0f, false);
}

void AMyFunctionalTest::OnTimerExpired()
{
    bool bPassed = /* 验证世界状态 */ true;
    FinishTest(bPassed ? EFunctionalTestResult::Succeeded
                       : EFunctionalTestResult::Failed,
               TEXT("基于定时器的检查"));
}
```

将 Actor 放置在 `Maps/Test_MyFeature.umap` 中。通过 `RunAutomationTest "MyGame.Functional.MyFeature"` 或 Session Frontend 运行。

### 时间限制

```cpp
// 超时 — 如果测试超过时间限制则自动失败
void AMyFunctionalTest::PrepareTest()
{
    Super::PrepareTest();
    TimeLimit = 10.0f;  // 秒；0 = 无超时（默认）
}
```

---
## 日志记录

### 声明和定义日志类别

```cpp
// MyModule.h — 跨模块可见
DECLARE_LOG_CATEGORY_EXTERN(LogMyModule, Log, All);
//                           ^名称       ^默认级别  ^编译期最高级别

// MyModule.cpp
DEFINE_LOG_CATEGORY(LogMyModule);

// 单文件静态日志类别（无需 extern）
DEFINE_LOG_CATEGORY_STATIC(LogMyHelper, Warning, All);
```

### UE_LOG 用法

```cpp
// UE_LOG(CategoryName, Verbosity, Format, ...)
UE_LOG(LogMyModule, Log,        TEXT("玩家生成: %s"), *PlayerName);
UE_LOG(LogMyModule, Warning,    TEXT("背包已满，丢弃物品 %s"), *ItemName);
UE_LOG(LogMyModule, Error,      TEXT("加载资源失败: %s"), *AssetPath);
UE_LOG(LogMyModule, Verbose,    TEXT("Tick 调用, dt=%.4f"), DeltaTime);
UE_LOG(LogMyModule, Fatal,      TEXT("不可恢复的存档损坏")); // 崩溃

// 条件日志 — 仅在类别/级别活跃时对条件求值
UE_CLOG(Health <= 0.f, LogMyModule, Warning, TEXT("Actor %s 生命值为零"), *GetName());
```

### 详细级别（从高到低严重程度）

| 级别 | 何时使用 |
|---|---|
| `Fatal` | 应导致崩溃的不可恢复错误 |
| `Error` | 操作失败，需要开发者关注 |
| `Warning` | 意外但可恢复的情况 |
| `Display` | 用户可见的输出（始终显示） |
| `Log` | 标准开发信息 |
| `Verbose` | 详细的每帧或每次调用信息 |
| `VeryVerbose` | 跟踪级别；非常高频率 |

### 结构化日志（UE 5.2+）

```cpp
#include "Logging/StructuredLog.h"
// 命名字段 — 顺序无关；允许在格式字符串之外有额外字段
UE_LOGFMT(LogMyModule, Warning,
    "加载 '{Name}' 失败，错误 {Error}",
    ("Name", AssetName), ("Error", ErrorCode), ("Flags", LoadFlags));
```

### 运行时日志过滤

```
# 命令行：在启动时将某类别设置为 Verbose
-LogCmds="LogMyModule Verbose, LogAI Warning"

# 运行时控制台
Log LogMyModule Verbose
Log LogAI Warning
Log reset          # 恢复默认值
```

---
## 断言

断言定义在 `Misc/AssertionMacros.h` 中。在选择断言宏之前，需要理解不同构建配置下的行为。

### check / checkf

```cpp
// 在 Debug、Development、Test 中活跃。在 Shipping 中被移除（表达式不被求值）。
check(Ptr != nullptr);
checkf(Index >= 0 && Index < Array.Num(),
       TEXT("索引 %d 超出范围 [0,%d)"), Index, Array.Num());

// 仅在 Debug 构建中（DO_GUARD_SLOW — 仅 Debug 构建）
checkSlow(ExpensiveValidationFn());

// 标记不可达的代码路径
checkNoEntry();

// 标记只能执行一次的代码
checkNoReentry();
```

### ensure / ensureMsgf

```cpp
// 非致命。记录调用栈并提交崩溃报告。继续执行。
// 每个调用点每个会话只触发一次（后续失败静默处理）。
if (ensure(Component != nullptr))
{
    Component->DoWork();  // 此处调用是安全的
}

// 带消息
ensureMsgf(Health > 0.f, TEXT("Actor %s 具有非正生命值 %.1f"),
           *GetName(), Health);

// 始终触发（不限制每个会话每次）
ensureAlways(bInitialized);
ensureAlwaysMsgf(bInitialized, TEXT("系统在使用前未初始化"));
```

### verify / verifyf

```cpp
// 表达式始终被求值（即使在 Shipping 中），但仅在非 Shipping 中停止执行。
// 当表达式具有你始终需要的副作用时使用。
verify(Manager->Init());
verifyf(Count++ < MaxCount, TEXT("超出最大计数 %d"), MaxCount);
```

### 决策指南

| 场景 | 宏 |
|---|---|
| 类不变量、程序员错误 | `check` / `checkf` |
| 可恢复的情况、希望继续执行 | `ensure` / `ensureMsgf` |
| 表达式有始终需要的副作用 | `verify` / `verifyf` |
| 仅在 Debug 构建中的重量级验证 | `checkSlow` |
| 面向用户的输入验证 | **无** — 使用显式的 if/return |

---
## 调试绘制

来自 `DrawDebugHelpers.h` 的调试绘制函数在 PIE 或独立构建期间直接在关卡视口中渲染几何体。它们在 Shipping 中通过 `#if ENABLE_DRAW_DEBUG` 被移除。

```cpp
#include "DrawDebugHelpers.h"

// Duration > 0 = 可见秒数；bPersistentLines = true 表示永久。
// Duration 0 或 -1 都只显示一帧。
UWorld* World = GetWorld();
DrawDebugLine(World, StartLoc, EndLoc, FColor::Red, false, 2.0f, 0, 2.0f);
DrawDebugSphere(World, Center, Radius, 12, FColor::Green, false, 2.0f);
DrawDebugBox(World, Center, Extent, FColor::Blue, false, 2.0f);
DrawDebugCapsule(World, Center, HalfHeight, Radius,
                 FQuat::Identity, FColor::Yellow, false, 2.0f);
DrawDebugPoint(World, Location, 8.0f, FColor::White, false, 2.0f);
DrawDebugDirectionalArrow(World, Start, End, 40.0f, FColor::Cyan, false, 2.0f);
DrawDebugString(World, Location, TEXT("Label"), nullptr,
                FColor::White, 2.0f, true);

// 清除所有持久调试几何体
FlushPersistentDebugLines(World);

// 为 Shipping 构建保护持久绘制：#if ENABLE_DRAW_DEBUG ... #endif
// UKismetSystemLibrary::DrawDebugSphere（和其他同类函数）自动在 ENABLE_DRAW_DEBUG 后面进行保护
```

---
## 控制台命令

### Exec 函数

```cpp
// AMyPlayerController.h
UFUNCTION(Exec)
void ToggleGodMode();

// AMyPlayerController.cpp
void AMyPlayerController::ToggleGodMode()
{
    bGodMode = !bGodMode;
    UE_LOG(LogMyModule, Display, TEXT("GodMode: %s"), bGodMode ? TEXT("ON") : TEXT("OFF"));
}
```

Exec 函数在控制台（~）中输入时生效，前提是位于 `PlayerController`、`Pawn`、`HUD`、`GameMode`、`GameState`、`CheatManager` 或 `GameInstance` 上。

### FAutoConsoleCommand 和 CVars

```cpp
// 在静态初始化时注册；不需要世界上下文
static FAutoConsoleCommand GDumpStatsCmd(
    TEXT("MyGame.DumpStats"), TEXT("输出游戏状态"),
    FConsoleCommandDelegate::CreateLambda([]()
    {
        UE_LOG(LogMyModule, Display, TEXT("=== GameStats ==="));
    }));

// 带世界和参数（PIE 安全；用于游戏命令时首选此方式）
static FAutoConsoleCommandWithWorldAndArgs GSpawnItemCmd(
    TEXT("MyGame.SpawnItem"), TEXT("用法: MyGame.SpawnItem <Name>"),
    FConsoleCommandWithWorldAndArgsDelegate::CreateLambda(
        [](const TArray<FString>& Args, UWorld* World) { /* 生成 */ }));

// CVar — 在 .cpp 中声明以避免 ODR 问题
static TAutoConsoleVariable<float> CVarDamageScale(
    TEXT("MyGame.DamageScale"), 1.0f,
    TEXT("缩放所有传出伤害。"), ECVF_Cheat);
float Scale = CVarDamageScale.GetValueOnGameThread();

// 将 CVar 绑定到现有变量
float GDrawDistance = 5000.0f;
static FAutoConsoleVariableRef CVarDrawDistance(
    TEXT("MyGame.DrawDistance"), GDrawDistance,
    TEXT("游戏对象的绘制距离"), ECVF_Default);
```

### 运行时命令注册

```cpp
// 运行时注册 — 从 StartupModule、Initialize 或 BeginPlay 调用
IConsoleCommand* Cmd = IConsoleManager::Get().RegisterConsoleCommand(
    TEXT("MyGame.ReloadConfig"),
    TEXT("重新加载运行时配置"),
    FConsoleCommandDelegate::CreateUObject(this, &UMySubsystem::ReloadConfig));
// 当拥有对象被销毁时注销：
IConsoleManager::Get().UnregisterConsoleObject(Cmd);
```

与 `FAutoConsoleCommand`（静态初始化注册）不同，`RegisterConsoleCommand` 在运行时注册并返回用于显式清理的句柄。

---
## 自定义 Stat 组和性能分析标记

```cpp
// 在 .cpp 中声明 — 提供给 stat 命令和 Unreal Insights
DECLARE_STATS_GROUP(TEXT("MyGame"), STATGROUP_MyGame, STATCAT_Advanced);
DECLARE_CYCLE_STAT(TEXT("MySystem Tick"), STAT_MySystemTick, STATGROUP_MyGame);
DECLARE_CYCLE_STAT(TEXT("PathFind"),      STAT_PathFind,     STATGROUP_MyGame);

void UMySystem::Tick(float DeltaTime) { SCOPE_CYCLE_COUNTER(STAT_MySystemTick); }
FPath UMySystem::FindPath(...)        { SCOPE_CYCLE_COUNTER(STAT_PathFind); }

// 命名事件 — Insights 中的彩色块，无 stat 开销
#include "HAL/PlatformMisc.h"
void UMySystem::HeavyOperation() { SCOPED_NAMED_EVENT(MyHeavyOp, FColor::Orange); }

// CSV 性能分析 — 轻量级始终开启的遥测，写入 Saved/Profiling/CSVStats/
#include "ProfilingDebugging/CsvProfiler.h"
CSV_DEFINE_CATEGORY(MyGame, true);
void UMySystem::Tick(float DeltaTime) { CSV_SCOPED_TIMING_STAT(MyGame, SystemTick); }
```

---
## 调试技术

### 可视化日志器

```cpp
#include "VisualLogger/VisualLogger.h"
// Window > Visual Logger 显示每个 Actor 的时间轴形状和日志事件
UE_VLOG_SPHERE(this, LogMyModule, Verbose, GetActorLocation(), 50.0f, FColor::Green, TEXT("巡逻点"));
UE_VLOG_SEGMENT(this, LogMyModule, Log, From, To, FColor::Red, TEXT("路径"));
UE_VLOG(this, LogMyModule, Log, TEXT("状态: %s"), *StateName);
```

### Gameplay Debugger

在 PIE 中按 `'`（撇号键）打开 Gameplay Debugger。它显示 AI、EQS、能力系统和自定义类别。在模块启动时注册自定义类别：

```cpp
IGameplayDebugger::Get().RegisterCategory("MySystem",
    IGameplayDebugger::FOnGetCategory::CreateStatic(&FMyDebugCategory::MakeInstance),
    EGameplayDebuggerCategoryState::EnabledInGame);
```

### IDE 断点调试

将 Visual Studio 或 Rider 附加到正在运行的 `UnrealEditor` 进程（Debug > Attach to Process）。使用 `DebugGame` 或 `Debug` 配置以获取完整的符号解析——`Development` 配置会移除许多符号。

```cpp
// 在断言失败时中断 — 在这些函数上设置断点：
// FDebug::AssertFailed       (check/checkf)
// FDebug::EnsureFailed       (ensure/ensureMsgf)
// FDebug::OptionallyLogFormattedEnsureMessageReturningFalse

// 条件断点示例（VS/Rider）：
// 条件: Actor->GetName().Contains(TEXT("Enemy"))
// 命中次数: 在第 5 次命中时中断
```

对于 `check()` 和 `ensure()` 失败，在上述处理函数上设置断点——它们在崩溃/日志之前触发，让你能够检查调用栈。

### 崩溃分析

- Minidump 文件落在 `Saved/Crashes/`。使用 WinDbg 或 Rider 中的 `UnrealEditor-Win64-DebugGame` PDB 打开。
- `FDebug::DumpStackTraceToLog(ELogVerbosity::Error)` 将当前调用栈打印到日志。
- `ensure` 将调用栈提交到崩溃报告器而不使进程崩溃。

**网络**：`-NetTrace` 用于复制捕获，`stat net` 用于实时带宽，`net.ListActorChannels` 用于 Actor 通道。

**关键性能分析命令**：`stat startfile`/`stat stopfile`（用于 Insights 的 .uestats 捕获），`stat gpu`/`ProfileGPU`（GPU 时间），`stat memoryplatform`/`memreport -full`（内存），`-trace=cpu,gpu,frame,memory`（Insights 启动参数）。参见 `references/profiling-commands.md`。

---

## 常见错误

**在 Shipping 中使用 check()** — `check()` 表达式在 Shipping 构建中被编译移除。永远不要将必需的逻辑放在 check 表达式内部；如果表达式必须始终被求值，使用 `verify()`。

**ensure 只触发一次** — 在某个调用点的第一次 ensure 失败后，该位置后续的调用将被静默。如果需要报告每次失败，使用 `ensureAlways`。

**在 Shipping 中使用 DrawDebug** — DrawDebug 调用在没有 `ENABLE_DRAW_DEBUG` 的 Shipping 中不存在。用 `#if ENABLE_DRAW_DEBUG` 包裹持久绘制。

**缺少日志类别** — 使用当前翻译单元中不可见的类别定义 `UE_LOG` 会导致链接器错误。需要包含声明该类别的头文件。

**自动化测试缺少过滤器标志** — 每个 `IMPLEMENT_SIMPLE_AUTOMATION_TEST` 必须恰好有一个过滤器标志（Smoke、Engine、Product、Perf、Stress 或 Negative）。缺少它会导致编译期 `static_assert` 失败。

**在 `return true` 之后使用延迟命令** — 延迟命令在函数返回之前入队。不要在 `return true;` 语句之后入队。

**多人游戏中的日志泛滥** — 相同的日志调用会从服务器和每个客户端发出。在消息前加上 `GetWorld()->GetNetMode()` 或使用 `UE_CLOG(HasAuthority(), ...)` 来减少噪音。

---

## 相关技能

- `ue-cpp-foundations` — UE 宏系统、委托、FString、UE_LOG 基础
- `ue-module-build-system` — 设置专用测试模块和目标包含
- `ue-actor-component-architecture` — AFunctionalTest 放置和世界交互

---

## 参考文件

- `references/automation-test-patterns.md` — 测试设置模式、延迟命令、常见场景
- `references/profiling-commands.md` — stat 命令、Insights 捕获、分析工作流
