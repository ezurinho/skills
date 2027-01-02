---
name: HillYoungs__agent-scope-dev-skill
description: "[MANDATORY] AgentScope Java 2.0 智能体框架开发指南。**所有涉及 AgentScope 框架的工作必须使用此 skill**，包括但不限于：构建 Java agent 应用、开发 ReActAgent/HarnessAgent、集成 LLM 模型、实现 MCP 工具、配置沙箱/工作区/文件系统、多 agent 编排、生产级多副本部署、技能系统、Plan Mode、Channel 路由等。 Use when: ANY work related to AgentScope Java framework — building agents, integrating models, configuring sandbox/workspace/filesystem, multi-agent orchestration, production deployment, skill system, Plan Mode, Channel routing, or referencing AgentScope source code. TRIGGER: any mention of \"AgentScope\", \"agentscope\", \"agent-scope\", \"agentscope-java\", AgentScope project files, or any task inside an AgentScope project."
license: MIT
metadata:
  version: "2.0.0"
  category: agent-framework
  sources:
    - AgentScope Java 2.0 Official Documentation (https://agentscope-ai.github.io/agentscope-java/)
    - AgentScope GitHub (https://github.com/agentscope-ai/agentscope-java)
    - Local Source Code (source-code/agentscope-java-main/)
---

# AgentScope Java 2.0 开发指南

AgentScope Java 2.0 是面向**企业级、分布式、生产环境**的智能体框架，提供与模型能力相匹配的核心 Harness 抽象，可支持长期、稳定、安全可控的智能体任务执行。

> **环境要求**: JDK 17+, Maven 3.9+

---

## 快速导航

| 场景 | 入口 |
|------|------|
| 初次使用 | [快速开始](#快速开始) |
| 构建基础 Agent | [Agent 开发](#agent-开发) |
| 工程化部署 | [HarnessAgent](#harnessagent-工程化底座) |
| 模型接入 | [模型集成](#模型集成) |
| 工具开发 | [Tool 与 MCP](#tool-与-mcp) |
| 权限管控 | [权限系统](#权限系统) |
| 上生产环境 | [生产部署](#生产部署) |
| 源码查询 | [Reference Search 工作流](#reference-search-工作流核心规则) |
| 本地源码目录 | [源码目录结构速查](#源码目录结构速查) |

---

## 官方仓库与在线资源

> 在进行任何 AgentScope 开发工作时，**始终优先查阅以下官方资源**：

| 资源 | 链接 | 用途 |
|------|------|------|
| **GitHub 主仓库** | [https://github.com/agentscope-ai/agentscope-java](https://github.com/agentscope-ai/agentscope-java) | 源码阅读、Issue 追踪、最新特性、示例代码 |
| **官方文档** | [https://agentscope-ai.github.io/agentscope-java/](https://agentscope-ai.github.io/agentscope-java/) | 完整 API 文档、架构说明、最佳实践 |
| **GitHub Issues** | [https://github.com/agentscope-ai/agentscope-java/issues](https://github.com/agentscope-ai/agentscope-java/issues) | 已知问题、讨论、Roadmap |
| **GitHub Releases** | [https://github.com/agentscope-ai/agentscope-java/releases](https://github.com/agentscope-ai/agentscope-java/releases) | 版本发布说明、Changelog |
| **Maven Central** | `io.agentscope:agentscope-harness` | 最新版本坐标、依赖管理 |

### 本地参考文件

本 skill 包含以下本地资源，**所有查询必须同时检查**：

| 资源 | 路径 | 内容 | 用途 |
|------|------|------|------|
| **离线文档** | `references/` | 架构说明、API 细节、配置选项、最佳实践 | 快速了解概念和用法 |
| **框架源码（核心）** | `source-code/agentscope-java-main/agentscope-core/` | 核心框架源码：`ReActAgent`、`HarnessAgent`、`Msg`、`Middleware`、`Toolkit`、`AgentState` 等 | **验证真实实现、检查 API 签名、理解内部逻辑** |
| **框架源码（扩展）** | `source-code/agentscope-java-main/agentscope-extensions/` | 模型扩展（OpenAI/DashScope/Anthropic/Gemini/Ollama）、Channel（钉钉/飞书/GitHub）、Mem、COS 等 | 查看扩展模块的真实实现 |
| **示例代码** | `source-code/agentscope-java-main/agentscope-examples/` | 完整示例项目：`agentscope-builder`、`agentscope-codingagent`、`agentscope-dataagent`、`agentscope-paw` | 参考真实用法和最佳实践 |
| **单元测试** | `agentscope-core/src/test/` 及各模块 `src/test/` | 各模块的单元测试 | 验证 API 行为、查看典型用法 |
| **文档示例** | `source-code/agentscope-java-main/agentscope-examples/documentation/` | 文档配套的完整可运行示例 | 对照文档验证代码 |

> **原则**：`references/` 提供概念指导，`source-code/` 提供真实实现验证。**回答任何 AgentScope 问题时，必须同时引用两者，确保给出的信息与源码一致。**

---

## 快速开始

### Maven 依赖

```xml
<!-- HarnessAgent 推荐入口 -->
<dependency>
    <groupId>io.agentscope</groupId>
    <artifactId>agentscope-harness</artifactId>
    <version>${agentscope.version}</version>
</dependency>

<!-- 模型扩展（按需选择） -->
<dependency>
    <groupId>io.agentscope</groupId>
    <artifactId>agentscope-extensions-model-dashscope</artifactId>
    <version>${agentscope.version}</version>
</dependency>
```

### 第一个 HarnessAgent

```java
import io.agentscope.core.agent.RuntimeContext;
import io.agentscope.core.message.UserMessage;
import io.agentscope.harness.agent.HarnessAgent;
import io.agentscope.harness.agent.memory.compaction.CompactionConfig;
import java.nio.file.Paths;

public class FirstAgent {
    public static void main(String[] args) {
        HarnessAgent agent = HarnessAgent.builder()
                .name("note-taker")
                .sysPrompt("你是一个帮助用户做笔记的助手。")
                .model("dashscope:qwen-plus")  // ModelRegistry 自动解析
                .workspace(Paths.get(".agentscope/workspace"))
                .compaction(CompactionConfig.builder()
                        .triggerMessages(30)
                        .keepMessages(10)
                        .build())
                .build();

        RuntimeContext ctx = RuntimeContext.builder()
                .sessionId("demo-session")
                .userId("alice")
                .build();

        agent.call(new UserMessage("我叫天宇，今天准备一个关于 ReAct 的技术分享。"), ctx).block();
        agent.call(new UserMessage("我叫什么？我今天要干什么？"), ctx).block();
    }
}
```

运行后会生成：
```
.agentscope/workspace/                     ← 工作区
├── AGENTS.md                              ← Agent 人格文件
└── agents/note-taker/
    └── sessions/                          ← 对话日志

~/.agentscope/state/note-taker/            ← AgentState 持久化
└── alice/demo-session/
    └── agent_state.json
```

### 模型 ID 格式

```
<provider>:<model-name>
```

| Provider | ID 前缀 | 环境变量 |
|----------|---------|----------|
| DashScope | `dashscope:qwen-plus` | `DASHSCOPE_API_KEY` |
| OpenAI | `openai:gpt-4.1-mini` | `OPENAI_API_KEY` |
| Anthropic | `anthropic:claude-sonnet-4-5` | `ANTHROPIC_API_KEY` |
| Gemini | `gemini:gemini-2.0-flash` | `GEMINI_API_KEY` |
| Ollama | `ollama:llama3` | `OLLAMA_BASE_URL` |

---

## 核心架构

### ReActAgent vs HarnessAgent

| 维度 | ReActAgent | HarnessAgent | 源码路径 |
|------|-----------|-------------|----------|
| 定位 | 核心推理循环 | 工程化底座（包装 ReActAgent） | — |
| 适用场景 | 简单对话、单次推理 | 长期运行、复杂任务、生产部署 | — |
| 工作区 | 无 | 有（AGENTS.md / MEMORY.md / skills/ 等） | — |
| 会话持久化 | 需手动配置 stateStore | 默认开启 | — |
| 记忆压缩 | 无 | 内置 CompactionMiddleware | — |
| 子 Agent | 无 | 支持声明 + 运行时 spawn | — |
| 沙箱隔离 | 无 | 支持 Docker/K8s/E2B 等 | — |
| Plan Mode | 无 | 支持只读规划 + HITL | — |
| 技能系统 | 需手动配置 | 内置 DynamicSkillMiddleware | — |
| Maven 依赖 | `agentscope-core` | `agentscope-harness` | — |
| 源码位置 | `agentscope-core/.../core/ReActAgent.java` | `agentscope-harness/.../harness/agent/HarnessAgent.java` | — |

### 能力叠加架构

HarnessAgent 的能力是通过 Middleware 叠加在 ReActAgent 核心推理循环上的：

```
onAgent/
└── ReAct loop（每一轮）/
    ├── onReasoning/
    │   ├── onSystemPrompt（组装 system prompt：AGENTS.md + MEMORY.md + skills）
    │   └── onModelCall（模型 API 调用，含重试 + 备用模型）
    └── onActing（每次工具调用，含权限检查 + 沙箱执行）
```

### 无状态引擎设计

Agent 实例本身只持有不可变配置，所有 per-session 可变数据放在 `AgentState` 中，以 `(userId, sessionId)` 为索引：

- 单实例可服务多用户并发
- 不同 `(userId, sessionId)` 完全并行
- 相同 `(userId, sessionId)` 串行化 FIFO
- 每次 call() 自动加载/保存 AgentState

---

## Agent 开发

### 配置参数

| 参数 | 类型 | 默认值 | 说明 | 源码路径 |
|------|------|--------|------|----------|
| `name` | `String` | 必填 | Agent 标识符 | — |
| `sysPrompt` | `String` | 必填 | 基础系统提示词 | — |
| `model` | `Model` | 必填 | LLM 模型实例或 ModelRegistry ID | `agentscope-core/.../core/model/Model.java` |
| `toolkit` | `Toolkit` | `new Toolkit()` | 工具集管理 | `agentscope-core/.../core/tool/Toolkit.java` |
| `middlewares` | `List<MiddlewareBase>` | `List.of()` | Middleware 链 | `agentscope-core/.../core/middleware/MiddlewareBase.java` |
| `stateStore` | `AgentStateStore` | null | 状态持久化后端 | `agentscope-core/.../core/state/AgentStateStore.java` |
| `maxIters` | `int` | 10 | ReAct 循环最大迭代次数 | — |
| `maxRetries` | `int` | 0 | 模型调用重试次数 | — |
| `fallbackModel` | `Model` | null | 备用模型 | `agentscope-core/.../core/model/Model.java` |

### 三种调用方式

```java
// 1. call - 阻塞等待最终结果
Msg result = agent.call(List.of(new UserMessage("你好")), ctx).block();

// 2. streamEvents - 流式获取中间事件
agent.streamEvents(new UserMessage("总结一下"))
    .doOnNext(event -> {
        if (event instanceof TextBlockDeltaEvent delta) {
            System.out.print(delta.getDelta());
        } else if (event instanceof ToolCallStartEvent tc) {
            System.out.println("\n[tool] " + tc.getToolCallName());
        }
    })
    .blockLast();

// 3. observe - 注入消息不触发推理
agent.observe(otherAgentMsg).block();
```

### 结构化输出

```java
public record WeatherResponse(String location, String temperature, String condition) {}

Msg result = agent.call(List.of(new UserMessage("旧金山天气如何？")),
        WeatherResponse.class).block();
WeatherResponse weather = result.getStructuredData(WeatherResponse.class);
```

### RuntimeContext

per-call 元数据袋，用于传递会话身份和上下文：

```java
RuntimeContext ctx = RuntimeContext.builder()
    .userId("alice")
    .sessionId("session-001")
    .put("request_id", "req-abc-123")
    .put(UserContext.class, new UserContext("alice", "en"))  // 类型化属性
    .build();
```

### 中断执行

```java
// 中断指定 session 的 in-flight call
agent.interrupt("alice", "session-001");
agent.interrupt("alice", "session-001", new UserMessage("用户已取消操作"));
```

---

## 消息与事件

### 消息结构

`Msg` 是对话轮次的基本单元，内容以类型化 `ContentBlock` 列表表示：

| 块类型 | 说明 | 允许 Role | 源码路径 |
|--------|------|-----------|----------|
| `TextBlock` | 纯文本 | USER/ASSISTANT/SYSTEM | `agentscope-core/.../core/message/TextBlock.java` |
| `DataBlock` | 二进制数据（base64/URL） | USER/ASSISTANT | `agentscope-core/.../core/message/DataBlock.java` |
| `ThinkingBlock` | 模型推理过程 | ASSISTANT | `agentscope-core/.../core/message/ThinkingBlock.java` |
| `ToolUseBlock` | 工具调用 | ASSISTANT | `agentscope-core/.../core/message/ToolUseBlock.java` |
| `ToolResultBlock` | 工具执行结果 | ASSISTANT | `agentscope-core/.../core/message/ToolResultBlock.java` |
| `HintBlock` | 注入指令 | ASSISTANT | `agentscope-core/.../core/message/HintBlock.java` |

Role 子类：`UserMessage` / `AssistantMessage` / `SystemMessage` / `ToolResultMessage`

### 事件类型

所有事件继承 `AgentEvent`，遵循 start → delta → end 模式：

| 类别 | 事件 | 说明 | 源码路径 |
|------|------|------|----------|
| 生命周期 | `AgentStartEvent` / `AgentEndEvent` | 回复开始/结束 | `agentscope-core/.../core/event/AgentStartEvent.java` |
| 文本 | `TextBlockStartEvent` / `Delta` / `EndEvent` | 流式文本 | `agentscope-core/.../core/event/TextBlockStartEvent.java` |
| 思考 | `ThinkingBlockStartEvent` / `Delta` / `EndEvent` | 思维链 | `agentscope-core/.../core/event/ThinkingBlockStartEvent.java` |
| 数据 | `DataBlockStartEvent` / `Delta` / `EndEvent` | 二进制数据 | `agentscope-core/.../core/event/DataBlockStartEvent.java` |
| 工具调用 | `ToolCallStartEvent` / `Delta` / `EndEvent` | 工具调用生命周期 | `agentscope-core/.../core/event/ToolCallStartEvent.java` |
| 工具结果 | `ToolResultStartEvent` / `TextDelta` / `DataDelta` / `EndEvent` | 工具执行结果 | `agentscope-core/.../core/event/ToolResultStartEvent.java` |
| 模型 | `ModelCallStartEvent` / `ModelCallEndEvent` | 模型 API 调用 | `agentscope-core/.../core/event/ModelCallStartEvent.java` |
| 人机交互 | `RequireUserConfirmEvent` / `RequireExternalExecutionEvent` | 暂停等待人工 | `agentscope-core/.../core/event/RequireUserConfirmEvent.java` |
| 子 Agent | `SubagentExposedEvent` | 子 Agent 暴露给用户 | `agentscope-core/.../core/event/SubagentExposedEvent.java` |

---

## 模型集成

### 模型扩展模块

| 提供商 | Maven artifact | 包名 |
|--------|---------------|------|
| OpenAI | `agentscope-extensions-model-openai` | `io.agentscope.extensions.model.openai` |
| DashScope | `agentscope-extensions-model-dashscope` | `io.agentscope.extensions.model.dashscope` |
| Gemini | `agentscope-extensions-model-gemini` | `io.agentscope.extensions.model.gemini` |
| Anthropic | `agentscope-extensions-model-anthropic` | `io.agentscope.extensions.model.anthropic` |
| Ollama | `agentscope-extensions-model-ollama` | `io.agentscope.extensions.model.ollama` |

### Model 创建方式

**方式一：字符串 ID（推荐）**
```java
ReActAgent.builder().model("dashscope:qwen-plus").build();
```

**方式二：显式 Builder**
```java
DashScopeChatModel model = DashScopeChatModel.builder()
    .apiKey(System.getenv("DASHSCOPE_API_KEY"))
    .modelName("qwen-plus")
    .stream(true)
    .formatter(new DashScopeChatFormatter())
    .build();
ReActAgent.builder().model(model).build();
```

**方式三：Spring Boot Starter**
```yaml
agentscope:
  model:
    provider: openai
  openai:
    api-key: ${OPENAI_API_KEY}
    model-name: gpt-4.1-mini
    stream: true
```

### Formatter

| 类型 | 场景 |
|------|------|
| `ChatFormatter`（默认） | 标准单 agent 对话 |
| `MultiAgentFormatter` | 多 agent 场景（辩论、moderator） |

### 自定义模型提供商

实现 `CredentialBase` + `ChatModelBase`，可选注册到 `ModelRegistry`。

---

## Middleware 系统

### 五个 Hook 位置

| 位置 | 类型 | 说明 | 源码路径 |
|------|------|------|----------|
| `onAgent` | 洋葱 | 包裹完整 reply 流程 | `agentscope-core/.../core/middleware/MiddlewareBase.java` |
| `onReasoning` | 洋葱 | 包裹一轮 ReAct 推理 | `agentscope-core/.../core/middleware/MiddlewareBase.java` |
| `onActing` | 洋葱 | 包裹一次工具调用执行 | `agentscope-core/.../core/middleware/MiddlewareBase.java` |
| `onModelCall` | 洋葱 | 包裹底层 ChatModel API 调用 | `agentscope-core/.../core/middleware/MiddlewareBase.java` |
| `onSystemPrompt` | 变换式 | 串行变换 system prompt | `agentscope-core/.../core/middleware/MiddlewareBase.java` |

### 内置 Middleware

| Middleware | 功能 | 启用方式 | 源码路径 |
|-----------|------|----------|----------|
| `OtelTracingMiddleware` | OpenTelemetry 追踪 | `middlewares(List.of(new OtelTracingMiddleware()))` | `agentscope-core/.../core/tracing/OtelTracingMiddleware.java` |
| `TaskReminderMiddleware` | 任务提醒注入 | `enableTaskList(true)` | `agentscope-core/.../core/middleware/TaskReminderMiddleware.java` |

### 自定义 Middleware

```java
public class TimingMiddleware implements MiddlewareBase {
    @Override
    public Flux<AgentEvent> onModelCall(Agent agent, RuntimeContext ctx,
            ModelCallInput input, Function<ModelCallInput, Flux<AgentEvent>> next) {
        long start = System.nanoTime();
        return next.apply(input)
            .doFinally(sig -> {
                long ms = (System.nanoTime() - start) / 1_000_000;
                System.out.println("[timing] " + agent.getName() + ": " + ms + "ms");
            });
    }
}
```

### 执行顺序

Onion Hook：列表中第一个 middleware 最外层
```
[mw1, mw2] → mw1_pre → mw2_pre → 内部逻辑 → mw2_post → mw1_post
```

System Prompt Hook：从左到右串行接力
```
[mw1, mw2] → originalPrompt → mw1 → mw2 → final
```

---

## Tool 与 MCP

### Tool 架构三层概念

- **Tool**: 实现 `AgentTool` 接口或带 `@Tool` 注解的方法
- **Toolkit**: 容器，注册 tool / MCP / skill，管理 JSON Schema
- **Tool Group**: 命名工具集合，可按需激活/停用

### 注解式 Tool（推荐）

```java
public class SimpleTools {
    @Tool(
        name = "get_current_time",
        description = "Returns the current time in a given IANA timezone.",
        readOnly = true,
        concurrencySafe = true)
    public String getCurrentTime(
            @ToolParam(name = "timezone", description = "IANA timezone, e.g. Asia/Shanghai")
                    String timezone) {
        return LocalDateTime.now(ZoneId.of(timezone))
                .format(DateTimeFormatter.ISO_LOCAL_DATE_TIME);
    }
}

Toolkit toolkit = new Toolkit();
toolkit.registerTool(new SimpleTools());
```

### 继承 ToolBase

```java
public class WebSearchTool extends ToolBase {
    public WebSearchTool() {
        super(ToolBase.builder()
            .name("WebSearch")
            .description("Search the web.")
            .inputSchema(Map.of(...))
            .readOnly(true).concurrencySafe(true));
    }
    @Override
    public Mono<ToolResultBlock> callAsync(ToolCallParam param) { ... }
}
```

### 接收 RuntimeContext

```java
public record UserContext(String username, String locale) {}

@Tool(name = "greet", description = "Greet the user")
public String greet(
        @ToolParam(name = "greeting") String greeting,
        UserContext userCtx) {  // ← 框架自动注入
    return greeting + ", " + userCtx.username() + "!";
}
```

### MCP 集成

支持三种连接方式：

```java
// STDIO
McpClientWrapper fs = McpClientBuilder.stdio()
    .name("filesystem")
    .command("mcp-server-filesystem")
    .args("--root", "/my/project")
    .build();

// Streamable HTTP
McpClientWrapper weather = McpClientBuilder.streamableHttp()
    .name("weather")
    .url("https://api.weather.com/mcp")
    .header("Authorization", "Bearer xxx")
    .build();

// SSE
McpClientWrapper search = McpClientBuilder.sse()
    .name("search")
    .url("https://api.search.com/mcp/sse")
    .build();

Toolkit toolkit = new Toolkit();
toolkit.registerMcpClient(fs).block();
```

### Tool Group 与 Meta Tool

```java
// 定义 Tool Group
ToolGroup database = new ToolGroup("database", "Database tools",
        ToolGroupScope.SESSION, false);
database.addTool("db_query");
toolkit.registerToolGroup(database);

// 启用 meta tool（允许模型运行时切换 group）
ReActAgent agent = ReActAgent.builder()
    .toolkit(toolkit)
    .enableMetaTool(true)
    .build();
```

---

## 权限系统

### 三种决策

| 决策 | 含义 | 源码路径 |
|------|------|----------|
| ALLOW | 放行执行 | `agentscope-core/.../core/permission/PermissionMode.java` |
| DENY | 拒绝执行 | `agentscope-core/.../core/permission/PermissionMode.java` |
| ASK | 询问用户确认 | `agentscope-core/.../core/permission/PermissionMode.java` |

### Permission Mode

| Mode | 行为 | 场景 | 源码路径 |
|------|------|------|----------|
| `DEFAULT` | 所有操作需规则或确认 | 最安全 | `agentscope-core/.../core/permission/PermissionMode.java` |
| `ACCEPT_EDITS` | 自动放行工作目录内文件操作 | 活跃开发 | `agentscope-core/.../core/permission/PermissionMode.java` |
| `EXPLORE` | 只读 | 代码探索 | `agentscope-core/.../core/permission/PermissionMode.java` |
| `BYPASS` | 放行一切（deny/ask 仍生效） | 完全可信沙箱 | `agentscope-core/.../core/permission/PermissionMode.java` |
| `DONT_ASK` | ASK 转为 DENY | 无人值守 | `agentscope-core/.../core/permission/PermissionMode.java` |

### 配置示例

```java
PermissionContextState permCtx = PermissionContextState.builder()
    .mode(PermissionMode.DEFAULT)
    .addAllowRule("safe_read",
        new PermissionRule("safe_read", null, PermissionBehavior.ALLOW, "policy"))
    .addAskRule("dangerous_delete",
        new PermissionRule("dangerous_delete", null, PermissionBehavior.ASK, "policy"))
    .addDenyRule("drop_table",
        new PermissionRule("drop_table", null, PermissionBehavior.DENY, "policy"))
    .build();

ReActAgent agent = ReActAgent.builder()
    .permissionContext(permCtx)
    .build();
```

### HITL 工作流

```java
// 1. 订阅 RequireUserConfirmEvent
agent.streamEvents(msg)
    .doOnNext(event -> {
        if (event instanceof RequireUserConfirmEvent confirm) {
            confirm.getToolCalls().forEach(tc ->
                System.out.println("工具: " + tc.getName()));
        }
    })
    .blockLast();

// 2. 构建确认结果恢复 Agent
List<ConfirmResult> results = confirmEvent.getToolCalls().stream()
    .map(tc -> new ConfirmResult(true, tc))
    .toList();
UserMessage resumeMsg = UserMessage.builder()
    .metadata(Map.of(Msg.METADATA_CONFIRM_RESULTS, results))
    .build();
Msg result = agent.call(List.of(resumeMsg), ctx).block();
```

---

## Context 与 AgentState

### 无状态引擎数据流

```
call(msgs, RuntimeContext(userId, sessionId))
  │
  ├─ per-session 门: 同(uid, sid)串行, 不同并行
  │
  ▼
  从缓存或 stateStore 加载 AgentState → 注入 RuntimeContext
  │
  ▼
  推理循环（中间件改写 contextMutable()）
  │
  ▼
  保存 AgentState → stateStore.save(uid, sid, "agent_state", state)
  │
  ▼
  返回结果
```

### AgentStateStore 实现

| 实现 | 模块 | 适用 | 源码路径 |
|------|------|------|----------|
| `InMemoryAgentStateStore` | core | 测试 | `agentscope-core/.../core/state/InMemoryAgentStateStore.java` |
| `JsonFileAgentStateStore` | core | 单机开发（Harness 默认） | `agentscope-core/.../core/state/JsonFileAgentStateStore.java` |
| `RedisAgentStateStore` | extensions-redis | **多副本生产首选** | `agentscope-extensions-redis/.../redis/state/RedisAgentStateStore.java` |
| `MysqlAgentStateStore` | extensions-mysql | 审计/报表场景 | `agentscope-extensions-mysql/.../mysql/state/MysqlAgentStateStore.java` |

### AgentState 字段

| 字段 | 说明 |
|------|------|
| `getContext()` | 对话历史 |
| `getSummary()` | 压缩摘要 |
| `getPermissionContext()` | 权限规则 |
| `getPlanModeContext()` | Plan Mode 状态 |
| `getTasksContext()` | todo_write 任务清单 |
| `getToolContext()` | 工具组激活状态 |

---

## HarnessAgent 工程化底座

### Builder 入口速查

| 能力 | Builder 方法 | 文档 | 源码路径 |
|------|-------------|------|----------|
| 工作区 | `.workspace(path)` | [Workspace](./references/11-workspace.md) | — |
| 状态持久化 | 默认开启；`.stateStore(...)` | [Context](./references/08-context.md) | — |
| 记忆 | 默认开启；`.memory(...)` | [Memory](./references/12-memory.md) | — |
| 对话压缩 | `.compaction(...)` | [Compaction](./references/13-compaction.md) | — |
| 大结果卸载 | `.toolResultEviction(...)` | [Compaction](./references/13-compaction.md) | — |
| 子 Agent | `.subagent(...)` | [Subagent](./references/15-subagent.md) | — |
| 文件系统 | `.filesystem(...)` | [Filesystem](./references/14-filesystem.md) | — |
| 沙箱 | `.filesystem(new DockerFilesystemSpec()...)` | [Sandbox](./references/18-sandbox.md) | — |
| Plan Mode | `.enablePlanMode()` | [Plan Mode](./references/17-plan-mode.md) | — |
| 技能 | `.skillRepository(...)` | [Skill](./references/16-skill.md) | — |
| Channel | `agent.channel(ChatUiChannel.create())` | [Channel](./references/19-channel.md) | — |
| MCP 白名单 | `workspace/tools.json` | [Workspace](./references/11-workspace.md) | — |

### 关闭子系统

| 方法 | 关闭内容 | 源码路径 |
|------|---------|----------|
| `disableWorkspaceContext()` | System prompt 注入 | — |
| `disableMemoryHooks()` | 记忆 flush + 后台维护 | — |
| `disableMemoryTools()` | 记忆检索工具 | — |
| `disableSubagents()` | 子 agent 子系统 | — |
| `disableDynamicSkills()` | 每轮合并技能 | — |
| `disableToolsConfig()` | 不读 tools.json | — |
| `disableSessionPersistence()` | AgentState 自动持久化 | — |

---

## 工作区（Workspace）

### 目录布局

```
.agentscope/workspace/
├── AGENTS.md                    ← 人格 + 行为约定（最核心）
├── MEMORY.md                    ← 长期记忆（跨 session 累积）
├── tools.json                   ← MCP server + 工具白名单
├── memory/                      ← 每天追加的事实流水账
│   └── YYYY-MM-DD.md
├── knowledge/                   ← 领域知识
│   ├── KNOWLEDGE.md
│   └── ...
├── skills/                      ← 技能目录
│   └── <skill-name>/SKILL.md
├── subagents/                   ← 子 agent 声明
│   └── <agent-id>.md
├── plans/                       ← Plan Mode 计划文件
│   └── PLAN.md
└── agents/<agentId>/
    ├── sessions/                ← 永不压缩的对话日志
    └── tasks/                   ← 子任务记录
```

### tools.json

```json
{
  "allow": ["read_file", "grep_files", "execute"],
  "deny":  ["write_file"],
  "mcpServers": {
    "amap": {
      "transport": "streamableHttp",
      "url": "https://mcp.amap.com/mcp?key=${AMAP_API_KEY}"
    }
  }
}
```

### IsolationScope（多租户隔离）

| Scope | 含义 | 典型场景 |
|-------|------|----------|
| `SESSION` | 每个 sessionId 独立 | 一次性沙箱 |
| `USER`（默认） | 同 userId 跨 session 共享 | 多用户 SaaS |
| `AGENT` | 所有用户/会话共享 | 公共知识库 |
| `GLOBAL` | 全局共享 | 慎用 |

---

## 记忆系统（Memory）

### 两层记忆

| 层 | 文件 | 说明 |
|----|------|------|
| 第一层 | `memory/YYYY-MM-DD.md` | 每天追加，原始未去重 |
| 第二层 | `MEMORY.md` | 周期性 LLM 合并去重，每轮注入 system prompt |

### 三处 LLM 调用

| # | 操作 | 定制入口 | 默认 Prompt |
|---|------|---------|-------------|
| 1 | Flush（对话→日流水账） | `.memory(MemoryConfig.builder().flushPrompt(...))` | `DEFAULT_FLUSH_PROMPT` |
| 2 | Consolidation（日流水账→MEMORY.md） | `.memory(MemoryConfig.builder().consolidationPrompt(...))` | `DEFAULT_CONSOLIDATION_PROMPT` |
| 3 | Compaction Summary（对话摘要） | `.compaction(CompactionConfig.builder().summaryPrompt(...))` | `DEFAULT_SUMMARY_PROMPT` |

### CompactionConfig

```java
.compaction(CompactionConfig.builder()
    .triggerMessages(50)       // 消息条数到 50 触发
    .keepMessages(20)          // 保留最近 20 条
    .triggerTokens(80_000)     // 或 token 估算到 80K 触发
    .flushBeforeCompact(true)  // 压缩前先 flush 到日流水账
    .offloadBeforeCompact(true)// 压缩前保存原始消息到 JSONL
    .truncateArgs(CompactionConfig.TruncateArgsConfig.builder()
        .maxArgLength(2000).build())
    .build())
```

### 大工具结果卸载

```java
.toolResultEviction(ToolResultEvictionConfig.defaults())
// 默认 80K 字符触发，上下文留首尾各 ~2K + read_file 路径
```

### 记忆工具

| 工具 | 说明 |
|------|------|
| `memory_search` | 关键词检索 MEMORY.md + memory/*.md |
| `memory_get` | 读指定行范围 |

---

## 文件系统（Filesystem）

### 三种模式

| 模式 | 配置 | Shell | 场景 |
|------|------|-------|------|
| 本机 + shell | 默认 或 `LocalFilesystemSpec` | ✅ 宿主 sh -c | 开发/信任环境 |
| 共享存储 | `RemoteFilesystemSpec` | ❌ | 多副本共享 |
| 沙箱 | `DockerFilesystemSpec` 等 | ✅ 沙箱内 | 不可信代码隔离 |

### 本机模式配置

```java
.filesystem(new LocalFilesystemSpec()
    .project(Paths.get("/my/project"))
    .projectWritable(true)         // 代码文件写项目目录
    .mode(LocalFsMode.ROOTED)      // 路径限制
    .inheritEnv(true)
    .executeTimeoutSeconds(300))
```

### 路径策略（LocalFsMode）

| 模式 | 行为 |
|------|------|
| `ROOTED`（默认） | 仅允许 workspace + project + additionalRoots |
| `SANDBOXED` | 强制锚定到 workspace 根 |
| `UNRESTRICTED` | 不做限制（仅测试） |

---

## 沙箱（Sandbox）

### 沙箱后端

| 后端 | 适合 | 源码路径 |
|------|------|----------|
| **Docker** | 本地开发/单机 | ⚠️ 不在本地源码中（`agentscope-harness` 模块） |
| **Kubernetes** | 自建 K8s 集群 | ⚠️ 不在本地源码中（`agentscope-harness` 模块） |
| **Daytona** | 通用托管沙箱 HTTP API | ⚠️ 不在本地源码中（`agentscope-harness` 模块） |
| **E2B** | 通用托管沙箱 + 平台原生快照 | ⚠️ 不在本地源码中（`agentscope-harness` 模块） |
| **AgentRun** | 阿里云托管沙箱 | ⚠️ 不在本地源码中（`agentscope-harness` 模块） |

### Docker 沙箱示例

```java
.filesystem(new DockerFilesystemSpec()
    .image("ubuntu:24.04")
    .isolationScope(IsolationScope.SESSION)
    .memorySizeBytes(512 * 1024 * 1024L)
    .cpuCount(2L)
    .snapshotSpec(new LocalSnapshotSpec("/data/snapshots"))
    .workspaceProjectionRoots(List.of("AGENTS.md", "skills", "subagents", "knowledge"))
    .exposedPorts(8080, 3000))
```

### 快照策略

| 实现 | 说明 | 源码路径 |
|------|------|----------|
| `NoopSnapshotSpec` | 不快照（默认） | `agentscope-harness/.../harness/agent/sandbox/snapshot/NoopSnapshotSpec.java` |
| `LocalSnapshotSpec` | 本地磁盘 | `agentscope-harness/.../harness/agent/sandbox/snapshot/LocalSnapshotSpec.java` |
| `RedisSnapshotSpec` | Redis | `agentscope-extensions-redis/.../redis/snapshot/RedisSnapshotSpec.java` |
| `OssSnapshotSpec` | OSS/S3 | `agentscope-extensions-oss/.../oss/OssSnapshotSpec.java` |
| `JdbcSnapshotSpec` | JDBC BLOB | `agentscope-extensions-mysql/.../mysql/snapshot/JdbcSnapshotSpec.java` |

### 跨调用恢复机制

1. 容器还在 + 工作区还在 → 直接复用
2. 容器没了 → 从快照重新起
3. 没快照 → 冷启动全量初始化

### 并发控制

```java
// 分布式锁确保同一 scope 的串行化
.executionGuard(RedisSandboxExecutionGuard.builder(jedis)
    .leaseTtl(Duration.ofMinutes(30)).build())
```

---

## 技能系统（Skill）

### 四层合成优先级（低→高）

| 优先级 | 来源 | 配置 |
|--------|------|------|
| 1 | 项目全局目录 | `.projectGlobalSkillsDir(Path)` |
| 2 | 技能市场 | `.skillRepository(...)` |
| 3 | 工作区共用 | `workspace/skills/` |
| 4 | 用户隔离 | `<userId>/skills/` |

### Skill 目录结构

```
code-reviewer/
├── SKILL.md              # YAML frontmatter + 给 agent 的指令
├── references/
│   └── style-guide.md    # 可选参考文档
└── scripts/
    └── run-checks.sh     # 可选脚本
```

### 技能市场后端

| Repository | 模块 | 场景 | 源码路径 |
|-----------|------|------|----------|
| `GitSkillRepository` | `agentscope-extensions-skill-git-repository` | 小团队 | `agentscope-extensions-skills/.../skill/git-repository/GitSkillRepository.java` |
| `MysqlSkillRepository` | `agentscope-extensions-skill-mysql-repository` | 平台治理 | `agentscope-extensions-skills/.../skill/mysql-repository/MysqlSkillRepository.java` |
| `NacosSkillRepository` | `agentscope-extensions-nacos-skill` | 在线下发 | `agentscope-extensions-nacos/.../nacos/skill/NacosSkillRepository.java` |
| `ClasspathSkillRepository` | core | 内置能力 | `agentscope-core/.../core/skill/repository/ClasspathSkillRepository.java` |

### 自学习闭环

```java
// 1. 允许 agent 自建 skill
.enableSkillManageTool(SkillManageConfig.defaults())

// 2. 加审核闸门
.enableSkillPromotionGate(
    new LocalApprovalGate(LocalApprovalGate.defaultPrompter()),
    new CompositeFilter(...))

// 3. 后台整理
.enableSkillCurator(SkillCuratorConfig.builder()
    .staleAfterDays(30)
    .archiveAfterDays(90)
    .build())
```

---

## 子 Agent（Subagent）

### 声明方式

**工作区文件** `workspace/subagents/reviewer.md`:
```markdown
---
description: 代码审查专家。当用户需要 review PR、找代码问题时使用。
workspace:
  mode: isolated            # isolated（默认）| shared
model: qwen3-max            # 可选，默认继承父
tools: [read_file, grep_files]
---

你是一个专注代码评审的子 agent。
```

**编程式声明**:
```java
.subagent(SubagentDeclaration.builder()
    .name("reviewer")
    .description("代码审查专家")
    .model("qwen3-max")
    .tools(List.of("read_file", "grep_files"))
    .build())
```

### 调用方式

主 agent 在推理时自动使用工具调用：
```
agent_spawn agent_id="reviewer" task="review 这次 PR"
```

### ISOLATED vs SHARED

| 模式 | 工作区隔离 |
|------|-----------|
| `ISOLATED`（默认） | 独立工作区 |
| `SHARED` | 与父共享工作区 |

---

## Plan Mode

### 三个工具

| 工具 | 作用 |
|------|------|
| `plan_enter` | 进入 Plan Mode |
| `plan_write` | 写计划到 `plans/PLAN.md` |
| `plan_exit` | 退出 → 执行阶段（HITL 确认） |

### 工作流

```
plan_enter → 只读调查 → plan_write → plan_exit → HITL 确认 → 执行阶段
```

### 开启方式

```java
HarnessAgent agent = HarnessAgent.builder()
    .enablePlanMode()
    .planFileDirectory("plans")
    .allowShellInPlanMode()   // 可选：plan 阶段放开 shell
    .build();
```

### Plan 阶段限制

- 仅允许只读工具 + `plan_enter` / `plan_write` / `plan_exit` / `todo_write`
- 其他工具调用被拒绝（返回拒绝提示给模型）
- 退出需 HITL 确认

---

## Channel 路由

### 快速开始

```java
HarnessAgent agent = HarnessAgent.builder()
    .name("assistant")
    .model("dashscope:qwen-plus")
    .build();

ChatUiChannel chat = agent.channel(ChatUiChannel.create());

// 每个 userId 自动获得独立 session
Msg reply = chat.send(SendOptions.userId("user-1"), "你好！").block();
```

### 多 Agent 路由

```java
GatewayBootstrap gw = GatewayBootstrap.builder()
    .agent("sales", salesAgent)
    .agent("support", supportAgent)
    .mainAgent("sales")
    .build();

ChatUiChannel chat = gw.chatUiChannel();
chat.send(SendOptions.userId("user-1").withAgentId("support"), "账单问题").block();
```

### 内置 Channel 适配器

| 平台 | 扩展模块 | 源码路径 |
|------|---------|----------|
| 钉钉 | `agentscope-extensions-channel-dingtalk` | `agentscope-extensions/agentscope-extensions-channel/agentscope-extensions-channel-dingtalk/` |
| 飞书/Lark | `agentscope-extensions-channel-feishu` | `agentscope-extensions/agentscope-extensions-channel/agentscope-extensions-channel-feishu/` |
| GitHub | `agentscope-extensions-channel-github` | `agentscope-extensions/agentscope-extensions-channel/agentscope-extensions-channel-github/` |
| GitLab | `agentscope-extensions-channel-gitlab` | `agentscope-extensions/agentscope-extensions-channel/agentscope-extensions-channel-gitlab/` |
| 企业微信 | `agentscope-extensions-channel-wecom` | `agentscope-extensions/agentscope-extensions-channel/agentscope-extensions-channel-wecom/` |

---

## 生产部署

### 单机 → 分布式的组件替换

| 维度 | 单机默认 | 分布式生产 | 源码路径 |
|------|---------|-----------|----------|
| 一键配置 | 不需要 | **`.distributedStore(RedisDistributedStore.fromJedis(jedis))`** | — |
| AgentStateStore | `JsonFileAgentStateStore`（本地 JSON） | 自动由 distributedStore 注入 | `agentscope-core/.../core/state/JsonFileAgentStateStore.java` |
| Filesystem | `LocalFilesystemSpec` | `RemoteFilesystemSpec` 或 `SandboxFilesystemSpec` | ⚠️ 不在本地源码中（`agentscope-harness` 模块） |
| Sandbox 快照 | `LocalSnapshotSpec` | 自动由 distributedStore 注入 | ⚠️ 不在本地源码中（`agentscope-harness` 模块） |
| 执行锁 | 无 | 自动由 distributedStore 注入 | ⚠️ 不在本地源码中（`agentscope-harness` 模块） |
| Skill 来源 | `workspace/skills/` | `MysqlSkillRepository` / `NacosSkillRepository` | ⚠️ 不在本地源码中（`agentscope-extensions-*` 模块未下载） |
| 观测 | 无 | `OtelTracingMiddleware` | `agentscope-core/.../core/tracing/OtelTracingMiddleware.java` |

### DistributedStore 能力矩阵

| 能力 | Redis | OSS | MySQL |
|------|:-----:|:---:|:-----:|
| AgentStateStore | ✅ | ✅ | ✅ |
| BaseStore | ✅ | ✅ | ✅ |
| SandboxSnapshotSpec | ✅ | ✅ | ✅ |
| SandboxExecutionGuard | ✅ | ❌ | ✅ |

### 生产 Builder 模板

```java
DistributedStore store = RedisDistributedStore.fromJedis(
    new JedisPooled(System.getenv("REDIS_URI")));

HarnessAgent agent = HarnessAgent.builder()
    .name("coding-assistant")
    .model("dashscope:qwen-plus")
    .workspace(Paths.get("/var/agentscope/workspace"))
    .distributedStore(store)
    .filesystem(new DockerFilesystemSpec()
        .image("python:3.12-slim")
        .isolationScope(IsolationScope.USER))
    .compaction(CompactionConfig.builder()
        .triggerMessages(50).keepMessages(20).build())
    .toolResultEviction(ToolResultEvictionConfig.defaults())
    .skillRepository(MysqlSkillRepository.builder(dataSource)
        .writeable(false).build())
    .middlewares(List.of(new OtelTracingMiddleware()))
    .build();
```

### 常见坑位

1. **忘记传 RuntimeContext** → 不传 sessionId 时共享 `defaultSessionId` 状态，造成串台
2. **`java.nio.Files` 写工作区** → 沙箱/Remote 模式下写到错的位置，永远走 `agent.getWorkspaceManager()`
3. **`tools.json` 的 `allow` 过滤内置工具** → 白名单务必包含 `read_file` / `memory_search` / `agent_spawn` 等
4. **`IsolationScope` 上线后别改** → 改 Namespace = 丢失所有历史数据
5. **本地 AgentStateStore + 分布式 Filesystem** → build() 直接抛 `IllegalStateException`

### V1 → V2 迁移要点

| V1 | V2 |
|----|----|
| `.memory(Memory)` | `.stateStore(AgentStateStore)` |
| Hook | Middleware（5 stage） |
| `PlanNotebook` | `HarnessAgent.enablePlanMode()` |
| `SkillBox` | `SkillRepository` |
| `Event` / `EventType` | `AgentEvent` / `AgentEventType` |
| `AgentMetaState` | `AgentState` |

---

## 快速参考卡片

### Maven 依赖速查

| 功能 | Artifact | 源码路径 |
|------|----------|----------|
| 核心 + Harness | `agentscope-harness` | ⚠️ 不在本地源码中（`agentscope-harness` 模块未下载） |
| 裸 ReActAgent | `agentscope-core` | `agentscope-core/` |
| DashScope 模型 | `agentscope-extensions-model-dashscope` | `agentscope-extensions/.../agentscope-extensions-model-dashscope/` |
| OpenAI 模型 | `agentscope-extensions-model-openai` | `agentscope-extensions/.../agentscope-extensions-model-openai/` |
| Redis 分布式状态 | `agentscope-extensions-redis` | ⚠️ 不在本地源码中（模块未下载） |
| MySQL 状态 | `agentscope-extensions-mysql` | ⚠️ 不在本地源码中（模块未下载） |
| OSS 存储 | `agentscope-extensions-oss` | ⚠️ 不在本地源码中（模块未下载） |
| Git 技能仓库 | `agentscope-extensions-skill-git-repository` | ⚠️ 不在本地源码中（模块未下载） |
| MySQL 技能仓库 | `agentscope-extensions-skill-mysql-repository` | ⚠️ 不在本地源码中（模块未下载） |
| Nacos 技能仓库 | `agentscope-extensions-nacos-skill` | ⚠️ 不在本地源码中（模块未下载） |

### 关键类所在包

| 类/接口 | 包 | 源码路径 |
|---------|-----|----------|
| `Agent` / `ReActAgent` | `io.agentscope.core.agent` | `agentscope-core/.../core/agent/Agent.java` / `agentscope-core/.../core/ReActAgent.java` |
| `HarnessAgent` | `io.agentscope.harness.agent` | ⚠️ 不在本地源码中（`agentscope-harness` 模块未下载） |
| `RuntimeContext` | `io.agentscope.core.agent` | `agentscope-core/.../core/agent/RuntimeContext.java` |
| `Msg` / `UserMessage` / `AssistantMessage` | `io.agentscope.core.message` | `agentscope-core/.../core/message/Msg.java` |
| `AgentEvent` / `AgentEventType` | `io.agentscope.core.event` | `agentscope-core/.../core/event/AgentEvent.java` |
| `MiddlewareBase` | `io.agentscope.core.middleware` | `agentscope-core/.../core/middleware/MiddlewareBase.java` |
| `Toolkit` / `ToolBase` | `io.agentscope.core.tool` | `agentscope-core/.../core/tool/Toolkit.java` |
| `AgentState` / `AgentStateStore` | `io.agentscope.core.state` | `agentscope-core/.../core/state/AgentState.java` |
| `PermissionContextState` / `PermissionMode` | `io.agentscope.core.permission` | `agentscope-core/.../core/permission/PermissionContextState.java` |
| `ChatModelBase` / `ModelRegistry` | `io.agentscope.core.model` | `agentscope-core/.../core/model/ChatModelBase.java` |
| `CompactionConfig` | `io.agentscope.harness.agent.memory.compaction` | `agentscope-harness/.../harness/agent/memory/compaction/CompactionConfig.java` |
| `MemoryConfig` | `io.agentscope.harness.agent.memory` | `agentscope-harness/.../harness/agent/memory/MemoryConfig.java` |
| `ToolResultEvictionConfig` | `io.agentscope.harness.agent.memory.compaction` | `agentscope-harness/.../harness/agent/memory/compaction/ToolResultEvictionConfig.java` |
| `LocalFilesystemSpec` / `DockerFilesystemSpec` | `io.agentscope.harness.agent` | `agentscope-harness/.../harness/agent/filesystem/spec/LocalFilesystemSpec.java` |
| `DistributedStore` | `io.agentscope.harness.agent` | `agentscope-harness/.../harness/agent/DistributedStore.java` |

---

> 完整的参考文档（原始 Markdown 文件）可在 `references/` 目录下找到，涵盖了架构、API 细节、配置选项和高级用法。
>
> **完整框架源码**位于 `source-code/agentscope-java-main/` 目录，共 1217 个 Java 文件，涵盖核心框架、扩展模块和示例代码。
> **回答任何 AgentScope 问题时，必须同时查阅 `references/` 文档和 `source-code/` 源码，以源码为最终权威。**

---

## Reference Search 工作流（核心规则）

### 基本原则

**回答 AgentScope 相关问题之前，必须做到"三查"：**

1. **查文档** → `references/` 目录下的离线 Markdown 文档
2. **查源码** → `source-code/agentscope-java-main/` 下的真实 Java 源码
3. **查在线** → GitHub 在线仓库、官方文档站

**以源码为准**：当文档与源码不一致时，**以源码为最终权威**。文档可能有滞后，源码是真实的。

### 源码目录结构速查

```
source-code/agentscope-java-main/
├── agentscope-core/                          ← 核心框架（最重要的模块）
│   ├── src/main/java/io/agentscope/core/
│   │   ├── agent/                            ← Agent 接口、ReActAgent、HarnessAgent
│   │   ├── message/                          ← Msg、UserMessage、AssistantMessage、ContentBlock
│   │   ├── event/                            ← AgentEvent 体系
│   │   ├── middleware/                       ← MiddlewareBase、5 个 Hook 位置
│   │   ├── model/                            ← ChatModelBase、ModelRegistry
│   │   ├── tool/                             ← Toolkit、ToolBase、@Tool 注解
│   │   ├── permission/                       ← PermissionContextState、PermissionMode
│   │   ├── state/                            ← AgentState、AgentStateStore
│   │   ├── memory/                           ← Memory 相关
│   │   ├── skill/                            ← Skill 系统
│   │   ├── workspace/                        ← Workspace 管理
│   │   ├── formatter/                        ← ChatFormatter、MultiAgentFormatter
│   │   ├── credential/                       ← 认证凭据
│   │   ├── hook/                             ← Hook 机制（V1 兼容）
│   │   ├── rag/                              ← RAG 支持
│   │   ├── util/                             ← 工具类
│   │   ├── tracing/                          ← 链路追踪
│   │   ├── interruption/                     ← 中断机制
│   │   ├── shutdown/                         ← 优雅关闭
│   │   └── exception/                        ← 异常体系
│   └── src/test/java/                        ← 单元测试
│
├── agentscope-extensions/                    ← 扩展模块
│   ├── agentscope-extensions-model/          ← LLM 模型适配
│   │   ├── agentscope-extensions-model-openai/
│   │   ├── agentscope-extensions-model-dashscope/
│   │   ├── agentscope-extensions-model-anthropic/
│   │   ├── agentscope-extensions-model-gemini/
│   │   └── agentscope-extensions-model-ollama/
│   ├── agentscope-extensions-channel/        ← 渠道适配
│   │   ├── agentscope-extensions-channel-dingtalk/
│   │   ├── agentscope-extensions-channel-feishu/
│   │   ├── agentscope-extensions-channel-github/
│   │   ├── agentscope-extensions-channel-gitlab/
│   │   └── agentscope-extensions-channel-wecom/
│   ├── agentscope-extensions-mem/            ← 记忆扩展
│   │   ├── agentscope-extensions-mem0/
│   │   ├── agentscope-extensions-memory-bailian/
│   │   └── agentscope-extensions-reme/
│   ├── agentscope-extensions-cos/            ← 对象存储
│   └── agentscope-extensions-higress/        ← Higress 集成
│
├── agentscope-examples/                      ← 示例项目
│   ├── agents/                               ← 完整 Agent 示例
│   │   ├── agentscope-builder/               ← Builder 模式示例
│   │   ├── agentscope-codingagent/           ← 编码 Agent 示例
│   │   ├── agentscope-dataagent/             ← 数据 Agent 示例
│   │   └── agentscope-paw/                   ← PAW Agent 示例
│   └── documentation/                        ← 文档配套代码
│       └── src/main/java/                    ← 文档中的代码示例
│
├── agentscope-distribution/                  ← 打包分发
│   ├── agentscope-all/                       ← 全量包
│   └── agentscope-bom/                       ← BOM 依赖管理
│
├── agentscope-dependencies-bom/              ← 依赖版本管理
└── pom.xml                                   ← 根 POM
```

### 并行搜索策略（MANDATORY）

对于任何 AgentScope 技术问题，**必须同时执行以下搜索**：

```yaml
parallel:
  - task: 搜索本地 references/ 文档
    source: references/ 目录下对应主题的 .md 文件
    method: 用 grep 或 read 工具搜索对应关键词
    priority: 快速理解概念、架构和用法

  - task: 搜索本地源码（PRIMARY — 最权威）
    source: source-code/agentscope-java-main/
    method: |
      用 grep 或 codegraph 搜索以下内容：
      1. 对应类/接口的 Java 源码实现
      2. 方法签名、注解、参数、返回值类型
      3. 单元测试 (src/test/) 中的实际调用方式
      4. 示例代码中的真实用法
      5. 注释和 Javadoc 中的说明
    priority: 验证真实实现、确认 API 签名、理解内部逻辑

  - task: 搜索 GitHub 在线仓库
    source: https://github.com/agentscope-ai/agentscope-java
    method: |
      1. 用 librarian agent 搜索 GitHub 仓库最新源码
      2. 搜索 GitHub Issues 中的相关讨论和已知问题
      3. 搜索 GitHub Releases / CHANGELOG 获取版本变更
    priority: 获取最新未下载的变更、Issue 讨论、版本更新

  - task: 搜索官方文档
    source: https://agentscope-ai.github.io/agentscope-java/
    method: 使用 websearch 或 webfetch 获取最新文档内容
    priority: 确认最新 API 签名、配置项、版本兼容性
```

### 搜索场景对照表

| 场景 | 优先搜索来源 | 说明 |
|------|------------|------|
| 理解 API 用法 | 本地 `references/` → **源码对应类** → 单元测试 | 先看文档概念，再看源码实现，最后看测试用例用法 |
| 确认 API 签名 | **源码对应类/接口** → 官方文档 | 源码是真实签名，文档可能滞后 |
| 理解内部机制 | **源码对应类** → 调试追踪 | 直接读源码中的实现逻辑 |
| 写代码参考 | **源码示例** → `agentscope-examples/` → 单元测试 | 示例代码和测试是最佳参考 |
| 疑难 Bug | **源码 (git grep)** → 单元测试 → GitHub Issues | 本地搜索源码定位问题，再查 Issue 确认 |
| 配置项/参数 | **源码中对应类的 Builder/Javadoc** → 官方文档 | 从源码的 `builder()` 方法看所有配置项 |
| 扩展模块集成 | `agentscope-extensions/` 对应模块源码 → 本地 `references/integration/` | 扩展模块源码是最真实的集成指南 |
| 最新版本特性 | GitHub Releases → GitHub 源码 main 分支 | 本地源码可能不是最新 |
| V1 → V2 迁移 | GitHub CHANGELOG → 本地 `references/change-log.md` | 在线 changelog 最完整 |

### 源码查询方法（MANDATORY 操作指南）

当回答 AgentScope 问题时，必须按以下步骤查询源码：

```yaml
step_1_定位目标类:
  - 从 references/ 文档或用户描述中确定要查的类名（如 HarnessAgent、ReActAgent）
  - 用 grep 在 source-code/ 中搜索类定义:
    grep pattern: "class HarnessAgent" 或 "interface Agent"
    path: source-code/agentscope-java-main/

step_2_读取源码:
  - 找到对应 .java 文件后，read 关键部分：
    - 类声明（extends/implements）
    - Builder 内部类（所有配置参数）
    - 核心方法签名
    - Javadoc 注释

step_3_验证单元测试:
  - 在 src/test/ 目录下搜索对应测试类
  - 看测试用例如何调用该方法

step_4_交叉验证:
  - 将源码中的信息与 references/ 文档对比
  - 如有不一致，以源码为准并标注差异
```

### 搜索检查清单（MANDATORY）

每次回答 AgentScope 问题前，确认以下检查项：

- [ ] 已查询本地 `references/` 对应文档
- [ ] **已查询本地 `source-code/` 中对应 Java 源码**（核心步骤）
- [ ] 已查看源码的 Javadoc 注释
- [ ] 已查看对应单元测试（`src/test/`）
- [ ] 已查看示例代码（`agentscope-examples/`）
- [ ] 已对比文档与源码的一致性（如有差异以源码为准）
- [ ] 已搜索 GitHub 在线仓库获取最新信息
- [ ] 已搜索 GitHub Issues 确认已知问题
