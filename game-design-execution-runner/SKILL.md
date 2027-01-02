---
name: game-design-execution-runner
description: 当 execution-plan.json 已存在且下一步是按受控顺序逐任务驱动实现时使用。 此技能每次协调一个可运行的任务，持久化运行状态，并为工作代理准备有界提示。 不要用它来重新设计计划或生成计划本身。
---

# 游戏设计执行运行器

在 `game-design-execution-compiler` 已产出有效执行计划后使用此技能。

此技能是计划的运行时协调器，而非计划器。

## 路由边界

- 仅在 `execution-plan.json` 已存在时使用此技能。
- 如果设计仍在制定中，路由回 `$game-design-spec`。
- 如果执行计划尚未存在，路由到 `$game-design-execution-compiler`。
- 不要在此处重写任务图。

## 目标

每次从 `execution-plan.json` 驱动一个有界的执行任务，在 `execution-run-state.json` 中持久化进度，并准备内联工作提示或由运行器管理的分发包，而不扩展范围。

## 必需参考文档

运行前阅读以下文档：
- [references/state-model.md](references/state-model.md)
- [references/worker-prompt-contract.md](references/worker-prompt-contract.md)
- [references/review-gate.md](references/review-gate.md)

## 运行模式

- 加载计划。
- 加载或初始化运行状态。
- 选取下一个其依赖项已完成的、可运行的任务。
- 仅向工作代理呈现有界的任务载荷。
- 需要时，发出可交给工作代理或后续自动化层的分发包。
- 将任务记录为 `dispatched`（已分发），然后要求显式的 `ack`（确认）后，工作才被视为运行中。
- 要求记录验证证据后，才能将任务标记为完成。
- 每次状态转换后持久化状态。

## 硬性规则

- 绝不在没有记录的验证证据的情况下将任务标记为完成。
- 绝不跳过依赖检查。
- 绝不将多个未来任务合并到一个工作请求中。
- 绝不在执行过程中重新设计上游的游戏玩法或规范决策。
- 在遇到阻塞或失败的任务时停止，直到协调器解决它们。

## 附带的工具脚本

- `python scripts/run_execution_plan.py init --plan-dir "<dir>" --repo-root "<repo>" --branch "<branch>"`
- `python scripts/run_execution_plan.py status --plan-dir "<dir>"`
- `python scripts/run_execution_plan.py next --plan-dir "<dir>" --format markdown`
- `python scripts/run_execution_plan.py handoff --plan-dir "<dir>" --task-id "TASK-001" --format markdown`
- `python scripts/run_execution_plan.py dispatch --plan-dir "<dir>" --task-id "TASK-001" --output-dir "<dir>\\dispatch-TASK-001"`
- `python scripts/run_execution_plan.py ack --plan-dir "<dir>" --task-id "TASK-001" --worker-label "<worker-name>"`
- `python scripts/run_execution_plan.py start --plan-dir "<dir>" --task-id "TASK-001"`
- `python scripts/run_execution_plan.py complete --plan-dir "<dir>" --task-id "TASK-001" --evidence-file "<json-file>"`
- `python scripts/run_execution_plan.py block --plan-dir "<dir>" --task-id "TASK-001" --reason "<reason>"`
- `python scripts/worker_adapter.py pickup --dispatch-dir "<dir>\\dispatch-TASK-001" --worker-label "<worker-name>"`
- `python scripts/worker_adapter.py complete --dispatch-dir "<dir>\\dispatch-TASK-001" --evidence-file "<json-file>"`

使用此技能作为执行计划与实际编码工作代理之间的控制层。
