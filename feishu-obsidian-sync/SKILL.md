---
name: feishu-obsidian-sync
description: 把飞书（Feishu/Lark）云文档、Wiki 知识库、群聊/单聊记录同步成 Obsidian 笔记，自动建立人物/文档双向链接，形成可用于 AI 问答的个人知识图谱。只要用户提到：同步飞书内容、导出飞书文档/聊天记录、飞书转 Markdown/Obsidian、搭建第二大脑/个人知识库、lark-cli 登录或多租户配置、用 Claude 问答自己的飞书数据——即使没有明确说"同步"或"Obsidian"，都应使用本 skill。附带的脚本已在真实租户数据上验证过，不要凭空重写同步逻辑。
---

# 飞书 → Obsidian 知识图谱同步

把用户自己的飞书账号里的云文档 + Wiki 知识库 + 聊天记录，同步成一个纯 Markdown 的
Obsidian vault：文档保持原有目录层级，聊天按「会话/年份」组织、年内按天分节，
消息里的 @人名 和文档标题自动变成 `[[...]]` 双向链接，每个人物有一篇带反向链接的笔记。
产出的 vault 同时是一个 Claude Code 可以直接检索问答的知识库（附带 CLAUDE.md）。

鉴权走飞书官方 CLI（`lark-cli`，npm 包 `@larksuite/cli`）的 OAuth 设备流：
**用户本人在浏览器里登录，脚本永远接触不到密码和 App Secret**。支持多租户
（每个租户一个 profile + 一份配置 + 一个独立 vault）。

`scripts/` 里的 4 个 Python 文件是在真实租户数据上跑通并修过多轮 bug 的实现
（字段名、分页、文件名撞车、增量丢数据等坑都已处理，见 references/troubleshooting.md）。
直接复用它们，不要重写。

## 全流程总览

1. 环境准备：确认/安装 Node 和 lark-cli
2. 配置飞书应用：`config init`（浏览器完成，支持多租户 `--name`）
3. 登录授权：`auth login` 设备流（给用户链接+二维码，等确认，再收尾）
4. 建工作目录：复制 scripts/assets，按用户需求写 config.json
5. **先抽样**：`--sample-limit 50` 各类别拉一小批，给用户确认质量
6. 用户确认后跑全量；之后重复运行即为增量
7. （可选）配 cron 定时同步；vault 里放 CLAUDE.md 支持 AI 问答

每一步的具体命令细节、真实 JSON 结构见 `references/cli-reference.md`，
遇到报错先查 `references/troubleshooting.md`。用户问"这个怎么用/怎么装/有什么功能"
这类面向人的问题时，把 `references/usage-guide.md` 给用户看或按它口径回答
（那份是给人读的完整手册，本文件是给你的执行流程）。

## 安全红线（先读这个）

- 账号登录必须用户本人在浏览器完成。你的职责只是运行命令、把授权链接和二维码
  原样给用户、等确认。绝不索要飞书密码，绝不自行完成登录。
- 不打印、不转述 App Secret / access token / refresh token。给用户看 CLI 输出前
  先过滤（`grep -iv 'secret\|token'`）。凭证由 lark-cli 存本地 keychain，不要动它。
- config.json、.sync_state.json、vault 内容都留在本地，不上传不分享。

## 第 1 步：环境准备

版本基线（实测组合）：Python ≥3.9（纯标准库，零 pip 依赖）、Node 任意近期 LTS
（实测 v22.17.0）、**lark-cli 1.0.65**（子命令/字段名按此版本校准，升级后若报
unknown subcommand 见 references/cli-reference.md 的核对方法）。完整依赖表在
references/usage-guide.md。

```bash
which node npx lark-cli
```

lark-cli 已存在时，先查登录状态再决定从哪一步开始：
`lark-cli auth status --json`（多租户加 `--profile`）里 user.status 为 ready
→ 直接跳到第 4 步；只是 token 过期（needs_refresh）→ 从第 3 步重新授权即可，
应用配置（第 2 步）不用重做。

- 都有 → 跳到第 2 步。
- 有 node 没 lark-cli → `npx --yes @larksuite/cli@latest install`，装完 `lark-cli --version` 确认。
- 连 node 都没有（也没有 brew）→ 下载官方二进制到用户目录，免管理员权限：

```bash
# arm64 Mac 示例；x64 把 darwin-arm64 换成 darwin-x64；Linux 用 linux-x64
mkdir -p ~/.local/node && cd ~/.local/node
curl -fsSL -o node.tar.xz "https://nodejs.org/dist/v22.17.0/node-v22.17.0-darwin-arm64.tar.xz"
tar -xf node.tar.xz && rm node.tar.xz
export PATH="$HOME/.local/node/node-v22.17.0-darwin-arm64/bin:$PATH"
```

⚠️ 这条 PATH 之后每个 shell 命令都要带上（shell 状态不跨命令持久），cron 里也要写。

## 第 2 步：配置飞书应用（用户浏览器操作）

```bash
lark-cli config init --new --brand feishu --lang zh          # 默认 profile
lark-cli config init --new --name <租户名> --brand feishu    # 第二个及以后的租户
```

这条命令会打印一个 `https://open.feishu.cn/page/cli?user_code=...` 链接然后阻塞轮询。
正确做法：**后台运行**，从输出里提取链接原样发给用户，让用户在浏览器里完成建应用。

- 轮询约 3-4 分钟超时（"max poll attempts reached"）。超时就重跑拿新链接，
  并提醒用户这次要快一点。链接里的 user_code 一次性，过期不能复用。
- 多租户注意：用户浏览器要先切到目标租户的账号再打开链接，否则应用会建到当前登录的租户下。
- 成功标志：输出 `应用配置成功! App ID: cli_xxx`。用 `lark-cli profile list` 核对。

## 第 3 步：登录授权（设备流，两段式）

```bash
lark-cli auth login --recommend --domain docs,wiki,im,contact --no-wait --json [--profile <租户名>]
```

`--no-wait --json` 立即返回 `verification_url` + `device_code`（10 分钟有效）。然后：

1. 用 `lark-cli auth qrcode "<verification_url>" --output qr.png` 生成二维码，
   把**链接原文 + 二维码图片**都发给用户（链接当不透明字符串，别改动任何字符）。
2. 明确告诉用户：完成授权后回来说一声。**结束你的回合，等用户确认。**
3. 用户确认后，执行收尾并验证：

```bash
lark-cli auth login --device-code "<device_code>" [--profile <租户名>] --json
lark-cli auth status --json [--profile <租户名>]   # user.status 应为 ready
```

注意 `auth status` 只认 `--json`，不认 `--format json`。别缓存 device_code 跨会话用。

## 第 4 步：建工作目录和配置

把本 skill 的 `scripts/` 4 个文件复制到工作目录（如 `~/FeishuObsidianSync/src/`），
`assets/vault_template/` 复制到用户指定的 vault 目录，`assets/config.example.json`
复制为 `config.json` 并按用户需求修改：

```json
{
  "vault_dir": "~/ObsidianVaults/FeishuKnowledgeBase",
  "sync_days_lookback_on_first_run": 90,
  "wiki_space_ids": [],
  "chat_ids": [],
  "lark_cli_profile": null
}
```

这四个字段就是「灵活控制同步什么、同步多久」的入口，主动问用户的偏好：

| 字段 | 含义 |
|---|---|
| `sync_days_lookback_on_first_run` | 首次同步往前拉多少天聊天记录（之后增量）。文档不受此限制，全部同步 |
| `wiki_space_ids` | 留空=全部知识空间+个人库；只要个人库填 `["my_library"]`；指定空间用 `wiki +space-list` 查 ID |
| `chat_ids` | 留空=全部会话；指定会话用 `im +chat-list` 或 `im +chat-search --query 群名` 查 chat_id |
| `lark_cli_profile` | 多租户时填 profile 名；null 用默认。**每个租户单独一份 config + 单独 vault_dir** |

除了 config.json，`sync.py` 还有两个命令行参数控制单次运行的范围（不写进 config，
按需在命令行加）：

- `--recent-docs N`：只同步**最近编辑过**的 N 篇文档，按真实编辑时间排序（不是遍历
  顺序、不是创建时间）。适合大租户"先看最新的就行，不用全量"的场景。个人知识库
  (my_library) 永远最先扫描，不会被大团队空间把扫描额度吃光。原理：
  `wiki +node-list`（批量列表）没有编辑时间字段，但 `wiki +node-get`（单节点查询）有；
  所以先扫全树只拿元数据+编辑时间（不下载正文，比全量快得多），排序后只对最新 N 篇
  下载正文。**需要额外的 `search:docs:read` 权限吗？不需要**——这条路径完全基于
  `wiki +node-get`，不依赖 `docs +search`（那个接口测过，空查询下 total 数远小于
  全树遍历结果，覆盖不全，不能保证真的是"最近"，弃用了）。
- `--sample-limit N`：见第 5 步，抽样预览用，不持久化进度。和 `--recent-docs` 互斥，
  同时给以 `--recent-docs` 为准。
- `--recent-docs-scan-cap N`：配合 `--recent-docs`。大租户全树可能有几千篇文档，光
  扫描元数据（不下载正文，逐节点调 `wiki +node-get`）就可能要几十分钟，且扫描过程中
  没法预估总数、不知道还要多久。设了这个上限，扫够 N 篇候选就自动停，不用人工盯着；
  不设的话，扫描阶段也支持 Ctrl-C（SIGINT）优雅中断——收到信号会停止继续扫描，直接
  用已收集到的候选排序取最新那批，不会像强杀进程一样把已经花时间扫到的数据全部作废。

## 第 5 步：先抽样，再全量（重要习惯）

大租户文档动辄几千篇、全量要一小时以上。**先抽样让用户确认质量，别直接跑全量：**

```bash
python3 src/sync.py --config config.json --sample-limit 50
```

抽样模式：文档、消息各最多 50 条，**不写 .sync_state.json**（不会污染之后全量的
增量进度）。抽样后带用户检查：

- 文档 frontmatter 完整（doc_id/obj_type/revision）、目录层级正确（Wiki/空间名/... 树形）
- 聊天笔记按 `Chats/会话名/年份.md` 组织、年内按 `## YYYY-MM-DD` 分节
- @人名 → `[[People/xxx]]`、文档标题 → `[[路径|标题]]` 链接正常、ID 类字符串没被误链截断
- People/ 下人物笔记的「相关文档/相关聊天」有反向链接

用户确认后清掉抽样产物（Docs/Wiki/Chats/People 子目录），跑全量：

```bash
python3 src/sync.py --config config.json
```

全量特性：每 50 篇文档、每个会话完成就保存进度，中断后重跑自动续；再次运行即增量
（聊天只拉新消息；文档因接口不给编辑时间戳，每次全量重拉，属已知局限）。

## 第 6 步：产出验收 + AI 问答

vault 结构：`Docs/`(个人库，保持层级) `Wiki/<空间名>/`(团队知识库，保持层级)
`Sheets/` `Bitables/`(表格/多维表格，和 Docs/Wiki 同一套层级规则，转成 Markdown 表格，
超 200 行截断并注明)`Chats/<会话>/<会话>-<年>.md`(文件名带会话名，Obsidian 图谱里
才区分得开) `People/` `Attachments/` `Templates/`。

表格/多维表格导出**只在正常全量同步生效**，`--recent-docs`/`--sample-limit` 只挑
docx 类文档，不涉及表格。

把 `assets/vault_CLAUDE.md` 复制到 vault 根目录改名 `CLAUDE.md`（按实际情况微调
增量更新一节的路径），之后用户在 vault 目录里启动 Claude Code 即可直接对自己的
飞书数据做带引用的检索问答，无需建索引。

## 第 7 步（可选）：定时同步

用户确认要才做。cron 必须带 Node 的 PATH：

```cron
0 8 * * * cd /path/to/FeishuObsidianSync && PATH="$HOME/.local/node/node-v22.17.0-darwin-arm64/bin:$PATH" /usr/bin/python3 src/sync.py --config config.json >> sync.log 2>&1
```

## 已知局限（同步完主动告知用户）

- 群聊历史只有应用/机器人在群里才能读到；脚本会把空的群聊和单聊分开列出
  （群聊空多半是权限问题，单聊空就是窗口期内没消息），如实转告，不要瞎猜原因。
- sheet/多维表格/思维笔记/文件类节点会跳过（日志有 `[跳过]` 记录）。
- 卡片/富文本消息只保留文本；超过 150 字符的长 URL（applink 跟踪链接之类）会被剥离成
  显示文字或域名占位；消息原文里自带的 `[[` 会被转义、非 http 目标的 markdown 链接
  只留显示文字（否则 Obsidian 图谱里会出现大量灰色伪节点）。飞书专有标签（如文档里的
  `<sub-page-list>`、消息里的 `<card>`）会原样透传，Obsidian 渲染不了但不影响检索。
- 群消息发送者：本人和飞书能解析的用户显示真名；外部用户/应用显示 `user_xxxxxx`/`app_xxxxxx`；
  系统事件归到「系统消息」节点。人物笔记的 frontmatter 里能拿到 open_id 的会记录。
- 文档标题转链接是文本替换，标题短于 4 字符或纯数字的不参与（误链率太高）。
