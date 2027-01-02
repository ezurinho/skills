---
name: oooojsw__WFS
description: "\"持续运行 WFS Prompt\"模式定义：不改造 Codex 源码，复用已验证的 codex-persistent-run session 闭环，让 AI 在每轮末尾自己真实调用 shell 工具运行 scripts/wait-for-signal.ps1。 WFS Prompt session 只能写入 C:\\Users\\ZhuanZ\\.codex\\.codex-wfs-prompt-sessions\\session-wfs-prompt-*.txt；禁止写到旧 .codex-sessions 或 native .codex-wfs-sessions。 每次新建或认领 session 后，必须通过 scripts\\start-ui.ps1 检查并真实启动 E:\\project\\codexplus=20x？\\codex-persistent-run-wfs-prompt\\ui\\app.py；该脚本默认使用 pythonw.exe，禁止弹出 python.exe 黑色控制台窗口。 加载本 skill 后必须先完整读取当前 SKILL.md 全文、同目录 template.txt 全文和 scripts/wait-for-signal.ps1 全文；禁止只读前几十行、前 100 行、摘要、截断输出、Select-Object -First 或 -TotalCount。 如果读取输出出现 \"... +N lines\"、truncated 或任何截断迹象，必须继续读取剩余内容直到完整。 用户说“持续运行 WFS Prompt”时执行任务、新任务进入时选择未认领 WFS Prompt session 或新建会话文件；加载后第一动作必须认领或新建控制文件，认领成功前禁止执行任务和等待脚本。 认领 session 后必须通过 scripts/start-ui.ps1 检查并启动本 skill 文件夹下的 ui/app.py；禁止打开旧 sleep skill 的 UI，禁止把 UI 启动写成聊天文本或可选计划，禁止直接用 python.exe 造成黑色控制台窗口。 每次 wait-for-signal.ps1 返回后必须完整读取自己认领的 session txt 全文，包括参数区、说明区、命令支持区、任务区和尾部；禁止只读任务区、只读前几行、只读摘要或读取其他 session 文件。 每轮最后必须通过 shell 工具真实执行 scripts/wait-for-signal.ps1，禁止把等待命令写成聊天文本、代码块、计划或说明。"
---

# Codex 持续运行 WFS Prompt 机制

这是“不改造 Codex 源码”的 WFS 试跑版本。

本 skill 直接套用已实践过的 `codex-persistent-run` 闭环，只把最后的等待动作从 `Start-Sleep -Seconds N` 替换为真实 shell 工具调用：

```text
powershell -NoProfile -ExecutionPolicy Bypass -File "<skill_dir>\scripts\wait-for-signal.ps1" ...
```

## 定位

- **Prompt 版**：AI 自己在末尾调用 shell 工具，运行本地 `scripts/wait-for-signal.ps1`。优点是不用改 Codex；缺点是不稳定，依赖模型遵守 skill。
- **Native 兜底版**：以后 Codex 客户端在 `run_turn()` break 前自动合成 `wait_for_signal` 工具调用。它的作用是给 AI 不能自治时托底，不是本版本的前提。
- **本版本目标**：先验证“AI 末尾自治工具调用 + session 文件 + UI signal/status”的体验能不能跑通。

## 读取门禁（必须完整读取）

**加载本 Skill 后，必须完整读取当前 `SKILL.md` 全文、同目录 `template.txt` 全文，以及 `scripts/wait-for-signal.ps1` 全文。**

强制要求：

- 只能在完整读取上述三个文件后执行持续运行 WFS Prompt 流程。
- 禁止只读前几十行、前 100 行、摘要或工具截断输出。
- 如果使用 PowerShell，读取命令必须是不带 `-TotalCount` 的 `Get-Content -LiteralPath "<path>" -Encoding UTF8`。
- 禁止使用 `Select-Object -First` / `Select-Object -TotalCount` 来代替全文读取。
- 如果工具输出显示 `... +N lines`、`truncated` 或任何截断迹象，视为没有完成读取，必须换方式继续读取剩余内容直到完整。
- 只有完整掌握下面所有章节后，才允许认领 session、执行任务或真实调用 `wait-for-signal.ps1`。

## 核心规则（铁律）

**加载本 Skill 后的第一项流程动作必须是去 `~/.codex/.codex-wfs-prompt-sessions/` 文件夹做认领或者新建检查。不得先回答任务、修改项目或执行等待脚本。**

需要注意：

- 新建 session 时必须通过复制本 skill 目录下的 `template.txt` 原文件来创建。
- 禁止手写模板内容。
- 禁止把模板内容读出来后拼接、补写或改写成新 session。
- 禁止使用旧 sleep skill 的 `.codex-sessions`。
- 禁止使用 native WFS skill 的 `.codex-wfs-sessions`。

**每轮工作的最后一个动作必须是通过 shell 工具真实执行 `scripts/wait-for-signal.ps1`。**

正确模式：

```text
前面可以回答用户、执行任务、更新 session 参数
最后结尾必须是一次 shell 工具调用
shell 命令运行 scripts\wait-for-signal.ps1
```

错误模式：

- 把 `wait-for-signal.ps1` 写成聊天文本。
- 把等待命令放在 Markdown 代码块里但不真实运行。
- 只告诉用户“我会等待”。
- 把返回 JSON 当成自己伪造的工具结果。
- 放后台执行。
- 脚本返回后直接 final 结束，而没有继续回读 session。
- 用直接 `Start-Sleep` 替代末尾等待脚本。

关键点：

- `wait-for-signal.ps1` 必须通过当前可用的 shell/terminal 工具真实运行。
- 该 shell 工具调用必须是进入等待前的最后一个工具调用。
- 不放后台，不用 `Start-Job` / `Start-Process` / 计划任务替代。
- `wait-for-signal.ps1` 返回后，必须立即完整回读自己的 session 文件全文，检查参数区、说明区、命令支持区、任务区和尾部。
- 未达到总次数且停止状态不是“是”时，必须继续下一轮真实 shell 等待。
- 如果只是输出文字而没有真实调用 shell 工具执行 `wait-for-signal.ps1`，视为失败。

## UI 启动铁律

**认领或新建 session 后，必须真实启动本 skill 文件夹下的 UI：**

```text
E:\project\codexplus=20x？\codex-persistent-run-wfs-prompt\ui\app.py
```

强制要求：

- UI 启动不是可选项。
- 不能打开旧 `codex-persistent-run` 的 sleep UI。
- 不能只说“我会打开 UI”。
- 不能只写启动命令文本，必须真实执行 `scripts\start-ui.ps1`；该脚本使用 `pythonw.exe` 启动 UI，不显示 `python.exe` 黑色控制台窗口。
- 禁止直接执行 `python "<skill_dir>\ui\app.py"` 作为默认 UI 启动方式。
- 如果发现同一路径 UI 已经运行，可以复用；如果 UI 没有可见窗口而用户要求打开工具，应重新拉起为可见窗口。
- UI 只负责管理 session/signal/status；它不能代替末尾真实工具调用。

## 文件路径

### 会话文件目录

```text
~/.codex/.codex-wfs-prompt-sessions/
├── session-wfs-prompt-数据分析.txt
├── session-wfs-prompt-监控哨.txt
├── 未认领-wfs-prompt-001.txt
└── 未认领-wfs-prompt-002.txt
```

Windows 实际路径：

```text
C:\Users\<用户名>\.codex\.codex-wfs-prompt-sessions\
```

只看文件名就能判断：

- `session-wfs-prompt-` 开头：已被某个会话认领。
- `未认领-wfs-prompt-` 开头：无人认领，第一个发现的新会话可以直接改名拿走。
- 没有任何空余未认领文件时，需要新建一个 txt 文件；新建时必须直接复制本 skill 目录下的 `template.txt` 原文件到目标 session 文件路径。

### 你的控制文件

只读取和编辑你自己对应的那个 `session-wfs-prompt-*.txt` 文件。

它是你与用户通信的唯一 WFS Prompt 通道，也是你存储最大等待、轮询间隔、总次数、当前次数、停止状态、任务和状态的唯一位置。

### 外部唤醒状态

```text
~/.codex/persistent-run-wfs-prompt/signal.json
```

UI 或外部脚本写入这里唤醒 `wait-for-signal.ps1`。这是固定运行态路径，不写入 session 参数区。

### 等待心跳状态

```text
~/.codex/persistent-run-wfs-prompt/status.json
```

`wait-for-signal.ps1` 等待期间写入这里，UI 用它显示真实等待状态。这是固定运行态路径，不写入 session 参数区。

### 模板文件路径

```text
./template.txt
```

当没有任何空余的会话给你用时，首次创建新 session 文件必须使用文件复制操作，把本 skill 目录下的 `template.txt` 复制成新的 `session-wfs-prompt-*.txt`。

## 首次运行检测与创建流程

**每次加载此 skill 时，严格按以下顺序执行。**

### 强制认领门禁

任何新会话、新任务或重新加载本 skill 的场景，都必须先完成 session 文件认领。

认领完成前：

- 禁止执行任务。
- 禁止进入等待脚本。
- 禁止只读任务区后直接行动。

按以下算法执行，不得省略：

1. 检查 `~/.codex/.codex-wfs-prompt-sessions/` 是否存在，不存在则创建。
2. 扫描该目录下所有 `*.txt` 文件。
3. 如果存在用户指定的未认领文件，优先认领该文件。
4. 如果没有用户指定文件，但存在 `未认领-wfs-prompt-*.txt`，选择最合适的未认领文件。
5. 认领时先把它改名为 `session-wfs-prompt-简短任务名.txt`，再完整读取。
6. 如果没有未认领文件，新建 `session-wfs-prompt-简短任务名.txt`，创建方式只能是复制本目录 `template.txt`。
7. 读取认领后的 session 文件全文。
8. 只有认领完成后，才能执行任务或进入等待脚本。

严禁行为：

- 读取 `未认领-wfs-prompt-*.txt` 中的任务后直接执行，却不先改名。
- 把新任务复制到另一个文件，导致原未认领文件继续残留。
- 仅凭任务内容相同就认为已经认领。
- 多个会话共用同一个 `session-wfs-prompt-*.txt`。
- 认领失败后仍执行任务或进入等待。

## 模板文件创建规则

新建 session 文件时，模板来源只能是本 skill 目录下的 `template.txt` 文件本身。

强制要求：

- 必须用文件复制操作创建新 session 文件，例如 PowerShell 使用：

```powershell
Copy-Item -LiteralPath "<skill_dir>\template.txt" -Destination "<session_path>"
```

- 禁止把模板内容读出来后用 `Set-Content`、重定向、字符串拼接、here-string、脚本常量等方式重写。
- 禁止在 `SKILL.md` 内复刻模板正文作为新建来源；模板唯一来源是 `template.txt`。
- 复制完成后，才能读取新 session 文件并按“持续运行 WFS Prompt”流程启动。

## WFS Session Manager UI 自动启动

每次加载此 skill 时，在完成首次运行检测与创建流程后，必须额外检查并启动管理界面：

```text
./ui/app.py
```

检查流程：

1. 检测 `ui/app.py` 是否存在。
2. 检测依赖 `watchdog` 是否已安装。
3. 如果未安装，执行 `pip install watchdog`。
4. 检查是否已有指向当前 skill 绝对路径的 `python app.py` 或 `pythonw app.py` 进程。
5. 如果存在 `ui/app.py` 且没有运行，Windows 使用启动脚本：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "<skill_dir>\scripts\start-ui.ps1" -SkillDir "<skill_dir>"
```

注意：

- UI 启动是独立的，不影响 WFS Prompt 等待流程。
- UI 进程不会代替 AI 的末尾 shell 工具调用。
- 本 skill 每次启动时都必须至少检查一次对应 UI 是否在运行。
- 启动路径必须是当前 WFS Prompt skill 的 `ui/app.py`，不是全局旧 sleep skill 的 `ui/app.py`。
- 用户关闭 UI 窗口是正常的；下一次加载本 skill 或用户要求时再重新打开。

## 末尾等待命令

每轮任务完成后，最后必须通过 shell 工具真实执行本脚本。

Windows PowerShell 命令模板：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "<skill_dir>\scripts\wait-for-signal.ps1" `
  -WatchFile "C:\Users\ZhuanZ\.codex\persistent-run-wfs-prompt\signal.json" `
  -StatusFile "C:\Users\ZhuanZ\.codex\persistent-run-wfs-prompt\status.json" `
  -MaxWaitMs <最大等待毫秒> `
  -PollMs <轮询间隔毫秒> `
  -SessionFile "<session-wfs-prompt-*.txt>" `
  -Reason "persistent-run-wfs-prompt"
```

参数换算：

- `最大等待: 24小时` -> `-MaxWaitMs 86400000`
- `最大等待: 30分钟` -> `-MaxWaitMs 1800000`
- `轮询间隔: 500毫秒` -> `-PollMs 500`
- `轮询间隔: 2秒` -> `-PollMs 2000`

实际调用时必须是 shell 工具调用，不是聊天文本。

## 持续运行 WFS Prompt 流程

```text
① 先执行强制认领门禁，再完整读取自己的 session txt 文件全文
   ↳ 检查最大等待、轮询间隔、总次数、当前次数、停止状态、任务是否有变更
   ↳ 检查命令支持区是否有停止/重读/立即检查/新任务

② 如果停止状态是“是”，停止 WFS Prompt，不再进入等待

③ 执行任务 / 回答问题 / 汇报状态
   ↳ 可以在等待前详细回答
   ↳ 但最后必须通过 shell 工具真实执行 wait-for-signal.ps1

④ 用 shell 工具真实执行 wait-for-signal.ps1
   ↳ MaxWaitMs、PollMs、SessionFile 来自当前 session 文件
   ↳ WatchFile 固定使用 C:\Users\ZhuanZ\.codex\persistent-run-wfs-prompt\signal.json
   ↳ StatusFile 固定使用 C:\Users\ZhuanZ\.codex\persistent-run-wfs-prompt\status.json
   ↳ 脚本同时监听 signal.json 和当前 SessionFile，手动修改 txt 也会释放等待

⑤ wait-for-signal.ps1 返回 JSON
   ↳ 返回 JSON 内必须包含 session_text，也就是当前 session 文件全文
   ↳ 优先使用 session_text 判断参数区、命令支持区和任务区
   ↳ 更新当前次数或按 session 最新参数判断
   ↳ 当前次数 < 总次数 且停止状态不是“是”？回到 ①
   ↳ 否则结束 WFS Prompt
```

关键闭环：

```text
完整读 session -> 执行任务 -> 真实 shell 等待 -> 返回 JSON -> 完整读同一个 session -> 下一轮
```

不能变成：

```text
完整读 session -> 执行任务 -> 口头说会等待 -> final 结束
```

也不能变成：

```text
完整读 session -> 执行任务 -> 真实等待一次 -> 返回后 final 结束
```

## signal 文件协议

推荐 JSON：

```json
{
  "seq": 1,
  "action": "resume",
  "message": "继续检查任务",
  "updated_at": "2026-06-12T12:00:00+08:00"
}
```

支持动作：

- `resume`：继续执行。
- `check`：醒来后检查 session 和任务状态。
- `reload`：醒来后重新读取配置/session。
- `new_task`：醒来后优先处理新任务。
- `stop`：停止 WFS Prompt 循环。

UI 写 signal 时必须原子写：先写 `.tmp`，再 rename。

## 等待脚本返回后的处理

`wait-for-signal.ps1` 返回 JSON，例如：

```json
{"status":"released","reason":"signal_changed","action":"resume","elapsed_ms":512,"session_text":"最大等待: 24小时\n..."}
```

处理规则：

- `signal_changed` / `signal_created` / `raw_changed`：完整重读 session，按 action 和任务区执行。
- `session_changed` / `session_created` / `session_deleted` / `session_too_large`：说明当前 session txt 被外部编辑、创建、删除或异常变大，必须立即完整重读 session；如果读不到 session，停止本 WFS Prompt 循环并报告。
- `timeout`：完整重读 session；如果没有停止且次数未到，继续下一轮。
- `signal_too_large`：不要把整个 signal 当任务，完整重读 session。
- `action=stop`：停止 WFS Prompt 循环，允许给用户确认；确认后不得再次等待。

注意：Prompt 版脚本无法直接监听 Codex UI pending input/mailbox。用户输入通常会中断当前 turn，或等脚本结束后由 Codex 处理。Native 版后续才负责更细的 pending input/mailbox 集成。因此当前 Prompt 版 session 参数区不暴露“监听用户输入”和“监听mailbox”字段，避免误导。

## 参数变更

下一次等待脚本返回后，必须完整读文件并自动检测新参数。

- 最大等待变了 -> 下一次等待用新 MaxWaitMs。
- 轮询间隔变了 -> 下一次等待用新 PollMs。
- 总次数变了 -> 按新次数判断。
- 停止状态变了 -> 按最新停止状态判断。
- 任务内容变了 -> 执行新任务，任务完成后继续真实运行等待脚本。

Session 参数是实时状态，不得沿用上一轮缓存。

## 停止语义

只有以下情况才能停止 WFS Prompt，不再执行下一次等待脚本：

- 用户明确说“停止持续运行 WFS Prompt”。
- session 文件里 `停止状态: 是`。
- `signal.json` 中 `action=stop`。
- 当前次数已达到总次数。

需要注意：

- 用户说“停止换一个任务”，通常指当前任务停止，不等于“停止持续运行 WFS Prompt”。
- 用户换任务后，仍然要在任务完成后继续真实运行 `wait-for-signal.ps1`。
- 只有明确停止 WFS Prompt，才能结束等待闭环。

## 强制完整重读

每次等待脚本返回后，结果 JSON 必须包含自己认领的 `session-wfs-prompt-*.txt` 全文，字段名为 `session_text`。

如果 `session_text` 存在：

- 必须优先使用 `session_text` 判断参数区、命令支持区、任务区和尾部。
- 禁止无视 `session_text`，只看 reason/action 就继续等待。
- 禁止再自由选择只读某几行。

如果 `session_text_error` 存在或 `session_text` 缺失，才需要重新完整读取 session 文件全文。

必须读取：

- 参数区。
- 命令支持区。
- 两个任务区标记之间的完整任务正文。
- 尾部说明。

禁止：

- 只读 `signal.json`。
- 只读 `status.json`。
- 只读任务区。
- 读取其他 session 文件代替自己的文件。
- 沿用上一轮缓存参数。

## 禁止误解

以下行为全部错误：

- 在最终回复里写等待命令，但没有调用 shell 工具。
- 说“我已经开始等待”或“我会继续等待”，但没有看到实际 shell 工具调用。
- 把等待命令放在代码块、日志、说明、示例、计划中。
- 只执行一次等待，返回后不回读 session 文件。
- 返回后把持续运行 WFS Prompt 当作已完成任务停止。

正确动作只有一个：每轮结束时调用 shell 工具，命令体真实运行 `scripts\wait-for-signal.ps1`。
