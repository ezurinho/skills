---
name: workshop-manage
description: >
  当任务涉及 Converge 需求（REQ-）、docs-repo 文档维护、需求进展 report、
  或登记 branch/MR/commit 时启用。元数据用 scripts/converge_api.py；docs 见 references/tool-git.md。
allowed-tools: [Bash, Read, Write, Grep, Glob]
version: 1.1.0
---

# workshop-manage

Converge 需求工作坊（workshop）的 **agent 侧运维 skill**：两域外联。

| 域 | 存储 | 本 skill 做什么 |
|----|------|-----------------|
| **A. 需求文档** | workspace bare git repo | clone / 编辑 / commit / push `requirements/{REQ_CODE}/` 下 `.md` |
| **B. 需求元数据** | Converge Server HTTP API | 读上下文；写 report、branch / MR / commit |

**不是**：建/关需求、写人类 comment、改 labels / `requirement_agents`、代 Desktop 开 session、直连 Postgres。

设计全文：`docs/plans/2026-08-25-workshop-manage-skill-design.md`

### 开场硬规则（禁止向用户索要已注入的上下文）

Desktop 每次 run 已把 `requirementCode` / `convergeSessionId` 写入 Agno `session_state`；本 skill 正文中的 `{requirementCode}` / `{convergeSessionId}` **会被替换成真实值**（如 `REQ-10`、`sess-REQ-10-…`）。

- **若本指令里已出现** `REQ-…` 与 `sess-…`：**禁止**再问用户「需求编号 / Session id」。
- **开场必做**：直接  
  `python3 skills/workshop-manage/scripts/converge_api.py req get <已解析的 REQ>`  
  再 `workspace get <workspaceId>`。不要先 `pwd` / `ls` 探路；shell 白名单失败**不是**缺上下文的理由。
- **仅当**本指令里仍是未替换的字面量 `{requirementCode}` / `{convergeSessionId}`（或完全没有 `REQ-` / `sess-`）时，才可向用户确认一次。

---

## 1. 环境变量

本地开发：`cp skills/workshop-manage/.env.example skills/workshop-manage/.env` 后填 key。  
`converge_api.py` **启动时自动**读 skill 根 `.env`（不覆盖已有 `os.environ`；不读 `.env.example`）。无需 `source` / 先跑 `load_env.py`。

| 变量 | 必填 | 说明 |
|------|------|------|
| `CONVERGE_API_BASE` | 是 | 默认 `http://127.0.0.1:8080`（见 `.env.example`） |
| `CONVERGE_API_KEY` | 是 | per-user API key（明文）；**仅 env，禁止写入 session / 文档**；本地示例 `dev-local-key-change-me` |

docs working clone：`tmp/converge-docs/<仓库名>`（相对 agent `workspace.base_dir`，通常为仓库根）；`<仓库名>` = `basename(docsRepoPath, .git)`（见 `references/tool-git.md`，不用 env）。  
例：`https://git.lianjia.com/shanghu/team-work` → `tmp/converge-docs/team-work`。

优先级：shell / 宿主已 export → 胜；否则 skill 根 `.env`。调试解析可用 `python3 skills/workshop-manage/scripts/load_env.py`。

**不要**用 env 配 workspace id 或 agent 作者。

- Workspace：`req get {requirementCode}` → `workspaceId` → `workspace get <id>`
- 作者：`--session-id {convergeSessionId}` → `GET /api/sessions/:id/author` → `name` + `platform`（来自 `workspace_agents`）
- Desktop 每次 run 把 `{convergeSessionId}`（`sess-…`）与 `{requirementCode}` 写入 Agno `session_state`；skill 正文用这两个占位符，由 `resolve_in_context` 替换成真值（勿与 Agno `session_id` 混淆）

`converge_api.py` 仅 stdlib；统一用 `python3`（见 §2 `SD`）。

---

## 2. 阶段命令

**先读上下文**；**docs / 元数据按需**。下面命令里的 `{convergeSessionId}` / `{requirementCode}` 在真实 run 中应已是解析后的字面量——**照抄执行，勿再向用户索取**。

注意：

- `--session-id` 必须是 **Converge `sessions.id`**：用指令中已解析的 `sess-…`，不是 Agno UUID
- `--author-agent` / `--author-platform` 仅调试覆盖；默认走 `session author` 反查
- `--doc` / `linkedArtifacts.documents`：相对 `requirements/{requirementCode}/` 的文件名（如 `03-plan.md`），不含目录前缀

```bash
SD=skills/workshop-manage/scripts

# === ① 读上下文（开场必做）===
python3 $SD/converge_api.py req get {requirementCode}                        # 拉需求全量；记下 workspaceId
python3 $SD/converge_api.py workspace get <workspaceId>                      # 取 docsRepoPath / docsRepoBranch / docsRepoState

# 以下按需，勿一上来全拉：
python3 $SD/converge_api.py session get {convergeSessionId}                   # 查 session 元数据
python3 $SD/converge_api.py session author {convergeSessionId}                # 反查作者 name / platform
# 读 docs 清单或正文（git，不走 Converge documents API）：支持 git 读及 GitHub 读
#   Read skills/workshop-manage/references/tool-git.md
#   Read skills/workshop-manage/references/tool-gh.md

# === ② docs 写入（仅当要写/改 docs-repo 时）===
# Read skills/workshop-manage/references/tool-git.md                          # clone / 编辑 / commit / push

# === ③ 元数据写入（按任务选用；写操作均带 --session-id）===
python3 $SD/converge_api.py req report {requirementCode} --content "…" --session-id {convergeSessionId} [--doc FILE]   # 写进展 report
python3 $SD/converge_api.py req branch {requirementCode} --session-id {convergeSessionId} --repo … --name … --sha …   # 登记分支 tip
python3 $SD/converge_api.py req branch-patch {requirementCode} --id N [--sha …]                       # 更新已登记分支
python3 $SD/converge_api.py req mr {requirementCode} --session-id {convergeSessionId} --repo … --iid N --title … --branch …   # 登记 MR
python3 $SD/converge_api.py req mr-patch {requirementCode} --id N [--status …]                        # 更新已登记 MR
python3 $SD/converge_api.py req commit {requirementCode} --session-id {convergeSessionId} --repo … --sha … --message … --timestamp MS   # 登记 commit（同 sha 409 跳过）

# === ④ 校验（可选）===
# 同「按需」读 docs：tool-git.md / tool-gh.md                                  # 确认 push 后远端可读
```

---

## 3. docs 域要点

细节按需 `Read skills/workshop-manage/references/tool-git.md` 或 `skills/workshop-manage/references/tool-gh.md`。

- **读**：git（默认）或 GitHub（`tool-gh.md`，仅托管远程）；**不要**用 `GET .../documents`
- **写**：只走 git（`tool-git.md`）；不要用 `gh` 写 docs
- **强制目录**：`requirements/{REQ_CODE}/`；禁止带 title 变体、在 req 目录下再嵌套子目录
- **文件名推荐**：`01-clarification.md` 等；不强制
- `docsRepoState=uninitialized` → 停止并说明
- commit message 建议：`docs(REQ-234): update plan`

---

## 4. 典型编排

### 4.1 产出调研 / plan 文档

1. `req get` + `workspace get`
2. git pull → 写/改 `.md` → commit → push
3. `req report --session-id … --content "…" --doc <file>`

### 4.2 开发完成登记

1. 代码仓自行 `git push`
2. `req branch / commit / mr`（均带 `--session-id`）
3. `req report --session-id …`

### 4.3 只读诊断

1. `req get`（或 `session get` / `session author`）
2. 汇报 open/closed、docs、MRs 等

---

## 5. 明确不写

| 操作 | 原因 |
|------|------|
| `POST .../requirements` | 人 / Desktop 建需求 |
| `POST .../close` / reopen | 人确认关闭 |
| `POST .../comments` | 人类评论 |
| 改 labels / participants / `requirement_agents` | Desktop 用户维护 |
| `POST .../sessions` | Desktop 开 chat |
| `POST .../docs-notify` | 仅 bare repo hook |
| 直连 Postgres | 一律走 HTTP API |

---

## 6. 错误处理

| 情况 | 处理 |
|------|------|
| 401 | 检查 `CONVERGE_API_KEY` |
| 403 | 检查 workspace 成员 |
| 404 | 确认 REQ / `sess-` id / resource id |
| 409（commit） | 已登记，跳过继续 |
| 缺 `--session-id` | 用本指令中已解析的 `sess-…` 再跑；**不要**因此改问用户要编号 |
| git push 失败 | `pull --rebase`；冲突则 report 让人合并 |
| shell 白名单拒绝（如 `pwd`/`ls`） | 改用允许的 `python3` / `git` 等；**不要**当成「没有 REQ/session」 |
---

## 7. 反模式

- **不要**在指令里已有 `REQ-…` / `sess-…` 时还问用户要需求编号或 Session id
- **不要**因 `pwd`/`ls` 等被拒就停下向用户索要上下文；直接跑 `converge_api.py`
- 不要把 `CONVERGE_API_KEY` 写进 Agno session / `session_state`、chat、或文档
- 不要用 env 配 workspace id / `CONVERGE_AGENT_NAME` / `CONVERGE_AGENT_PLATFORM`
- 不要用 Agno UUID 当 `--session-id`（必须 `sess-…`）
- 不要硬编码 `docsRepoPath` / branch
- 不要用 API 读/写 docs；不要用 `gh` 替代 git 写 docs
- 不要假装 push / 登记成功
