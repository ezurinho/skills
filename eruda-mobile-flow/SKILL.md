---
name: eruda-mobile-flow
description: 真机多终端 H5/WebView 流程自动化主职能：init 操作路径与期望、/eruda-run 多机执行、自省与 eruda-data 落盘。SSR 登录/注册分流场景见 ssr-auth-branch（仅手机号探测 vs 期望分支不一致则中断）。 用户给 pagePath 或场景时，仅在需要反查 URL 时参阅 routing-rules（非扫描、非本 Skill 核心）。 须先 eruda-mcp-workflow 已连接；API/布局/性能失败分流 inspect / performance。
---

# 移动端流程自动化（eruda-mobile-flow）

套件：[eruda-mcp-skills](https://github.com/liuxsen/eruda-mcp-skills)，与 **eruda-mcp-workflow**、**eruda-mobile-inspect**、**eruda-mobile-performance** 一并安装。

**主职能：** `path.md` + `flow.json` + `expected.json` → **真机 MCP 执行** → **自省** → `eruda-data` 总结。  
**落盘：** 默认写在 **被测仓** `<repo>/.eruda/flows/<slug>/` 与 `<repo>/.eruda/eruda-data/`（见 [output-layout.md](references/output-layout.md)）；init 时 **追加目标仓 `.gitignore`**。  
**非主职能：** 路由表维护、全站嗅探、项目 playbook（需要时见 [references/routing-rules.md](references/routing-rules.md) 的**框架注册规则**）。

## 何时使用

| 用户意图 | 模式 |
| --- | --- |
| 第一次为某仓某页建操作稿 | **`/eruda-init`**（单页或单场景） |
| SSR 从手机号走登录/注册分流 | **`/eruda-init`** scenario `ssr-auth-phone`（见 [ssr-auth-branch.md](references/ssr-auth-branch.md)） |
| 改步骤/期望后重跑 | 编辑 `flow.json` + **`/eruda-run`** |
| 多台真机同一脚本 | **`/eruda-run`** + 多 `sessionId` |
| 跑完要 pass/fail、卡点、建议 | **自省**（[references/self-reflect.md](references/self-reflect.md)） |
| 无脚本、临时走一页 | **Ad-hoc run**（仍落 `eruda-data`） |

## 固定流程（四步 · 核心）

```
1 绑定代码仓库 → 2 init 操作路径（按页/场景）→ 3 使用者可改 → 4 执行 + 自省 + 总结
```

| 步 | 动作 | 禁止 |
| --- | --- | --- |
| 1 | 在 **目标仓** 建 `.eruda/flows/repos.json`（+ `repos.local.json.example`）；skills 内 `flows/repos.json` 仅本机索引时可登记 `path` 指目标仓 | 密钥、真实手机号进 Git |
| 2 | 用户给 **pagePath 或 scenario**；对照**用户仓**源码写 **`<repo>/.eruda/flows/<slug>/`** 三件套；**追加 `.gitignore`**（`eruda-data`、`repos.local.json`、`test-data.local.json`） | init 不跑真机；一次一页/一场景 |
| 3 | 人改 `flow.json` / `path.md` / 本机 `test-data.local.json` | — |
| 4 | MCP 逐步执行；产物 **`<repo>/.eruda/eruda-data/...`** | 无 connected 不得写 pass |

**路由反查（可选）：** 仅当 path 不明或要确认 URL↔文件时，读 [routing-rules.md](references/routing-rules.md)，在**用户仓库**内对照；锚点只写进当次 `path.md`。

详细 schema：[references/output-layout.md](references/output-layout.md)、[references/flow-schema.md](references/flow-schema.md)。

---

## 前置条件（执行相）

1. **eruda-mcp-workflow**：`list_sessions`（建议带 `projectId` / `projectIds` 与 init 记录的 slug 一致）→ 至少一台 `connected: true`
2. 多终端：对用户给出的 **sessionId 列表** 各跑一遍（或全部 connected）
3. 每轮 run 前可选：用户同意后 `clear_session_events`
4. 跳转：`run_command` `navigate`（`defaultBaseUrl` + `pagePath` + query）

---

## `/eruda-init` — 初始化单页或单场景

### 输入（缺一 blocking 问一项）

- **目标仓绝对路径**（优先）或 **repoId**（skills 本地 `flows/repos.json` 反查 `path`）
- **relay projectId**（与 H5 `eruda.init({ bridge: { projectId } })` 一致，稳定 slug，如 `indonesia-ssr`）— 写入 `path.md` / `README.md`，供 `list_sessions` 与 Dashboard 多项目筛选；未填则 blocking 一项
- **pagePath** 或 **scenario** slug（可跨多 path，写在 `flow.json`）
- 可选：Wiki / TAPD（只进 `path.md` 溯源；**Case 以用户仓源码为准**）

**SSR 登录/注册**（scenario 如 `ssr-auth-phone`）额外输入：

| 用户给出 | Agent 行为 |
| --- | --- |
| **仅手机号** | init/run 不写 `expectedBranch`；跑至分流检查点后继续能自动化的步；**结束时**在 `summary.md` 与用户回复写明 **实测路径**（`login-password` / `register-otp` 等） |
| **手机号 + 期望已注册/新号**（`expectedBranch`: `login` \| `register`） | 在 check 接口之后断言分流；**不一致则立刻停跑**并提示换号或改期望（详见 [ssr-auth-branch.md](references/ssr-auth-branch.md)） |
| 仅 `pagePath` 未给手机号 | blocking 问测试手机号一项 |

init 时对照用户仓 `pages/login/*` 写 `path.md` 分流表与 `wait_network`（如 `register/check`）；流目录在 **目标仓** `.eruda/flows/`，**勿**把产品 flow 提交进 skills 包。

### 动作

1. 在目标仓创建 **`.eruda/README.md`**（若无）及 **`.eruda/flows/repos.json`**；提供 `repos.local.json.example`。
2. **检查 `.gitignore`**：若无 Eruda 段则追加（见 [output-layout.md](references/output-layout.md)）。
3. **pagePath 不清楚** → 按 [routing-rules.md](references/routing-rules.md) 在用户仓反查一页；结果写入 **`path.md` 锚点行**，不建共享路由笔记。
4. **对照用户仓源码**：目标 SFC、composable、校验常量；写入 `path.md` 路径表与期望。
5. 创建 **`<repo>/.eruda/flows/<slug>/`**（含 `test-data.local.json.example`）：

| 文件 | 作用 |
| --- | --- |
| `path.md` | 溯源、In/Out、路径表、期望 |
| `flow.json` | 机器可读步骤 |
| `expected.json` | 逐步断言 |
| `README.md` | session 准备、人工步说明 |

6. 可选空壳：

```bash
node skills/eruda-mobile-flow/scripts/init-flow-dir.mjs \
  --repo-id <repoId> --project-id <relaySlug> --slug <slug> --page-path "<pagePath>" \
  --target-repo <abs-path-to-product-repo>
```

7. Agent 填首版 `flow.json`：`navigate` → `inspect` / `tap` → `wait_*` → 断言；`stepId` 对齐 path.md
8. 摘要：阻断步、未自动化项 → 建议 **`/eruda-run`**

SSR 登录分流参考实现：**indonesia-ssr** `.eruda/flows/ssr-auth-phone/`。

**禁止：** init 阶段 `run_command` 跑业务；不建 `eruda-data`。

---

## `/eruda-run` — 自动化执行 + 自省

### 输入

- **目标仓** `.eruda/flows/<slug>/`（或本机 `flows/<repoId>/<slug>/`）且 `flow.json` 非空
- 运行前读取同目录或父级 **`test-data.local.json`**（手机号、`expectedBranch`）
- **sessionId**（一个或多个）；省略则所有 connected
- 可选：`--from-step` / `--to-step`

### 运行根目录

```text
eruda-data/<yyyy-mm-dd>/<hh-mm>/<slug>/
  meta.json
  sessions/<sessionId>/steps/<stepId>.json
  grading.json
  summary.md
  exceptions.json
```

相对 **被测仓** `.eruda/`（或本机 `eruda-mcp-skills/eruda-data/`）；见 [output-layout.md](references/output-layout.md)。

### 执行要点

1. 读 `flow.json` → MCP 映射（`navigate` / `inspect` / `wait_events` / `wait_network` / `script` / `human`）
2. **一步一 MCP：** 每个 `stepId` 至多一次工具调用；`script` 的等待放在页内同步 `while`+`sleep`，**禁止** Agent 外环 `pollUntil` / 长 `shell sleep` / 现场拆步重试（真机快、对话慢的主因）
3. `script` 用 `params.timeoutMs` 传给 `execute_script`；禁止 `async`/返回 Promise 的 IIFE
4. **SSR 分流场景**：check 后若 `expectedBranch` 与实测不符 → fail 本步、`auth_branch_mismatch`、**不继续**；无 `expectedBranch` 则记录分支并在 **`summary.md` 首段输出实测路径**
5. 每步后 `grade-step.mjs` + `expected.json`；失败写 `exceptions.json`，默认停后续阻断步
6. 失败分流：API → **mobile-inspect**；慢/错 → **mobile-performance**；布局 → inspect Style
7. 结束：`summarize-run.mjs` / `grade-run.mjs`

多终端：每 session 独立子目录；disconnected → `meta.sessionsSkipped`。

---

## 自省

见 [self-reflect.md](references/self-reflect.md)。结论以 `grading.json` 为准。

---

## 与其他 Skill

| Skill | 关系 |
| --- | --- |
| **eruda-mcp-workflow** | run 前 connected |
| **eruda-mobile-inspect** / **performance** | 失败步补证据 |
| **tt-path / tt-run** | 同源「路径表+期望」思想；本 Skill 真机 MCP + `eruda-data` |
| [ssr-auth-branch.md](references/ssr-auth-branch.md) | SSR 登录/注册 init 分流表、探测模式与期望不一致中断 |

---

## 禁止

- 在 **eruda-mcp-skills** 提交具体业务 flow（应落在 **目标仓 `.eruda/flows/`**）或项目路由清单
- 无 connected 写 pass
- 路由扫描 CLI、全站路由 dump
- init 一次全站

---

## 快速命令

```bash
node skills/eruda-mobile-flow/scripts/init-flow-dir.mjs \
  --repo-id <repoId> --project-id <relaySlug> --slug <slug> --page-path "<pagePath>" \
  --target-repo <abs-path-to-product-repo>

node skills/eruda-mobile-flow/scripts/grade-run.mjs \
  --run-dir <product-repo>/.eruda/eruda-data/<yyyy-mm-dd>/<hh-mm>/<slug>
```

维护者 evals：`evals/evals.json`。