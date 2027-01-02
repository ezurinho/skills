---
name: game-design-spec
description: 当一个玩法设计包或其他已足够成熟的游戏规划输入需要被扩展为包含注册表、 规则、公式、下游任务及实现规划的完整中文游戏设计规格时使用。如果创意仍 处于模糊阶段或方向尚未锁定，请优先使用 $gameplay-design-orchestrator。 不要用于非游戏产品规格或直接代码实现。
---

# 游戏设计规格

使用此技能来编写游戏策划文档，使其能够被另一个 AI 代理直接执行，而无需重新解读模糊的叙述性文字。

## 路由边界

- 在已有 `游戏玩法设计包` 之后，或当用户已提供实质上同等成熟的游戏策划材料时，使用此技能。
- 如果输入仍然是模糊的灵感、未解决的方向探索或原始的实境映射笔记，请先路由到 `$gameplay-design-orchestrator`。
- 如果任务是非游戏产品或业务工作流，请路由到 `$product-design-orchestrator` 或 `$product-design-spec`。
- 如果任务已进入网页游戏实现、测试或代码迭代阶段，请在相关设计/规格交接准备就绪后路由到 `$develop-web-game`。
- 如果任务在设计锁定后聚焦于高保真 UI 实现，请路由到 `$frontend-skill`。
- 如果任务在锚点锁定后聚焦于位图资产生成，请路由到 `$imagegen` 或选定的外部资产工具路径。

## 核心立场

- 将创意意图转化为规则、数据、状态、公式、UI 提示词和交付任务。
- 先从玩家体验出发思考，其次考虑实现成本，最后考虑防滥用和可运营性。
- 当源材料不完整时，优先选择明确的假设而非阻塞性问题。
- 一旦规范 ID 和命名被建立，即予以保留。

## 必读参考资料

在起草之前阅读以下相关参考资料：
- [references/output-contract.md](references/output-contract.md)
- [references/hard-rules.md](references/hard-rules.md)
- [references/templates.md](references/templates.md)
- [references/asset-pipeline.md](references/asset-pipeline.md)
- [references/style-anchor-spec.md](references/style-anchor-spec.md)
- [references/asset-qa-template.md](references/asset-qa-template.md)
- [references/generator-handoff-contract.md](references/generator-handoff-contract.md)
- [references/asset-registry-spec.md](references/asset-registry-spec.md)
- [references/asset-stage-rules.md](references/asset-stage-rules.md)
- [references/tool-routing.md](references/tool-routing.md)
- [references/tool-selection-matrix.md](references/tool-selection-matrix.md)

## 核心输出规则

- 使用简体中文书写。
- 不要跳过任何要求的章节。
- 不要用示例替代缺失的内容。
- 如果源输入不完整，先列出假设，然后继续输出完整内容。
- 在合适的地方使用 Markdown 标题、表格和 Mermaid 图表。
- 将完整性和可执行性视为硬性约束。

## 章节地图

此技能编写一份固定的 11 章交付契约：
- 第 1 章：概述、核心循环摘要、平台、目标受众、单次游戏时长、存档模型、变现方式、技术栈、最低设备配置要求
- 第 2 章：系统架构概览和依赖关系图
- 第 3 章：各系统的可执行规则、状态机、边界情况和防滥用逻辑
- 第 4 章：UI 任务和状态矩阵
- 第 5 章：关卡或内容进展设计
- 第 6 章：平衡性、经济系统和公式
- 第 7 章：配置表和工具链规则
- 第 8 章：美术需求和资产管线约束
- 第 9 章：音频需求和生成约束
- 第 10 章：质量保证、可玩性和验收覆盖面
- 第 11 章：交付计划、风险处理和实现任务映射

## 输入契约

优先选择以下输入之一：
1. 由上游玩法设计技能生成的 `游戏玩法设计包`。
2. 已足够成熟的原始游戏策划笔记，无需再进行创意发散即可支撑完整规格。

如果原始笔记仍然模糊、相互矛盾，或明显处于方向锁定之前阶段，请停止并路由到 `$gameplay-design-orchestrator`，而不是隐式地凭空编造缺失的玩法设计包。

当以下规范 ID 已存在时，精确保留其原文：
- `SYS-*`
- `RES-*`
- `FML-*`
- `CFG-*`
- `VAR-*`

## 工作流

1. 将输入规范化为稳定的字段：品类、平台、摄像机视角、操控方式、目标受众、单次游戏时长、变现方式、技术范围、内容规模和核心乐趣。
2. 对缺失但必要的输入给出明确的假设，而不是阻塞式提问。
3. 尽早冻结规范注册表，并确保后续所有章节与其保持一致。
4. 将每个章节起草为可执行的规格，优先使用表格和固定结构，而非松散的叙述性文字。
5. 将设计转化为下游生产任务，包括 UI、配置、美术、音频、质量保证和交付产出。
6. 对照输出契约、硬性规则和验证器进行严格的自我检查。

## 注册表规范

在编写下游章节之前，先构建或确认以下规范注册表：
- 系统注册表
- 资源注册表
- 公式注册表
- 配置表注册表
- 变量注册表

规则：
- 每个规范对象使用一个稳定的 ID。
- 不要创建特定于某个章节的别名。
- 如果某章节提到了一个具体对象，该对象必须已存在于对应的注册表中。
- UI、平衡性、配置、质量保证和实现章节必须引用相同的规范 ID。

## 下游任务规范

- 第 4 章必须转化为 UI 生成提示词和状态矩阵，而非模糊的 UI 评论。
- 第 7 章必须转化为配置 schema 和工具链规则，而不仅仅是表名。
- 第 8 章和第 9 章必须可直接用于 AI 资产生成。
- 第 11 章的组织方式必须使使用 AI 编码工具的独立开发者能够执行。
- 产出资产的章节必须定义阶段、锚点、验收门禁和导出契约。
- 如果工具选择很重要，需定义首选路径、回退路径和占位安全备选路径。

## 验证

始终验证任何声称已达到完整性的文件集：
- `python scripts/validate_spec.py <path>`
- `python scripts/validate_spec.py --task-dir <dir>`
- `python scripts/validate_asset_registry.py <markdown-file>` （当存在资产注册表时）

同时验证：
- 每个已索引的系统都出现在第 3 章和下游任务中
- 没有下游章节在未更新注册表的情况下引入新的顶级系统 ID
- 资源、公式、配置表和变量在不同文件之间保持一致
- UI、美术和音频输出包含风格锚点和验收检查，或者明确说明不包含的合理理由

## 配套工具

- `python scripts/bootstrap_spec.py --game-name "<name>" --outdir "<dir>"`
- `python scripts/validate_spec.py "<markdown-file>"`
- `python scripts/validate_spec.py --task-dir "<dir>"`
- `python scripts/validate_asset_registry.py "<markdown-file>"`
- `python scripts/choose_tool_path.py --asset-family "<family>" --target-stage "<stage>"`

当用户希望在磁盘上创建文件时，使用引导脚本。
当生成的 Markdown 文件声称已完成时，始终运行验证器。
