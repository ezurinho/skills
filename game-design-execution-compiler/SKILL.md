---
name: game-design-execution-compiler
description: 当一个成熟的 game-design-spec 或等效的游戏玩法包需要被编译为代理可执行的任务图时使用。 输出一个 execution-plan.json 加一个可供人工审阅的 execution-plan.md。 不要用于上游游戏玩法构思或直接的代码实现。
---

# 游戏设计执行编译器

使用此技能将成熟的游戏规划产物转换为紧凑的执行计划，使自主编程代理无需重新推导任务顺序、范围或验收逻辑即可直接消费。

## 路由边界

- 当 `game-design-spec` 已存在时使用此技能。这是常规路径。
- 允许使用成熟的 `Gameplay Design Package`，但前提是它已包含足够的编码就绪细节和规范 ID，可以在无需猜测的情况下推导出实现工作。
- 如果输入仍然是上游的游戏玩法构思、未解决的方向锁定或不完整的包组装，则路由回 `$gameplay-design-orchestrator`。
- 如果输入仍在结构化规范起草阶段，则先路由到 `$game-design-spec`。
- 不要使用此技能直接编写实现代码。

## 核心输出

精确产出两个文件：

1. `execution-plan.json`
2. `execution-plan.md`

JSON 文件是面向机器的唯一事实来源。
Markdown 文件是供人工审阅的表面，用于检查任务规模、依赖顺序和执行边界。

## 必需参考文档

在编译前阅读以下文档：
- [references/output-schema.md](references/output-schema.md)
- [references/hard-rules.md](references/hard-rules.md)

## 核心立场

- 尊重已锁定的设计。不要重写游戏玩法方向、系统边界或规范 ID。
- 将实现工作编译为小型、依赖感知的任务。
- 优先使用显式的依赖边，而非模糊的优先级标签。
- 每个任务必须是可验证的。
- 每个任务必须足够小，以适应一次专注的代理迭代。

## 输入契约

首选输入：
1. 一个成熟的 `game-design-spec`。
2. 一个已包含编码就绪结构和稳定规范 ID 的 `Gameplay Design Package`。

当规范 ID 已存在时，精确保留它们：
- `SYS-*`
- `RES-*`
- `FML-*`
- `CFG-*`
- `VAR-*`

## 工作流程

1. 确定真正的执行事实来源，优先选择规范而非上游包笔记。
2. 提取与实现相关的系统工作、UI 工作、逻辑工作、配置工作、QA 工作、资源工作和交付工作。
3. 将工作拆分为每个都有一个明确主要交付物的任务。
4. 使用 `depends_on` 添加显式的依赖顺序。
5. 通过 `source_refs` 和 `canonical_ids` 将每个任务关联回来源。
6. 编写严格的验收标准和验证步骤。
7. 同时产出 `execution-plan.json` 和 `execution-plan.md`。
8. 在声明完成之前验证输出。

## 任务规则

- 一个任务必须适应一次专注的代理迭代。
- 一个任务必须有一个明确的主要目标。
- 一个任务不得静默地重新设计上游决策。
- UI 任务必须包含浏览器验证。
- 逻辑任务必须包含类型检查，并在有意义时包含测试。
- 如果一个任务涉及具体的系统、资源、公式、配置表或变量，请包含规范 ID。
- 如果一个任务依赖于另一个任务的输出，请显式列出该依赖。
- 如果任务的某个部分仍然涵盖多个独立子系统，请再次拆分。

## 附带的工具脚本

- `python scripts/bootstrap_execution_plan.py --game-name "<name>" --outdir "<dir>"`
- `python scripts/validate_execution_plan.py --plan-dir "<dir>"`
- `python scripts/validate_execution_plan.py "<json-file>" --markdown "<markdown-file>"`

使用引导脚本在磁盘上创建起始文件。
当计划声称完成时，使用验证器进行检查。
