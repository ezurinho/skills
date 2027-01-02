---
name: 468917368__yuque-sync
description: 公网语雀（www.yuque.com）文档阅读、知识库同步与 Markdown 写回。当用户发语雀链接说「看一下/读一下这篇语雀文档」「这个语雀链接讲了什么」「总结一下这篇语雀」，或说「同步语雀」「把语雀知识库下载/拉取到本地」「更新语雀文档」「重写这篇讲义」「把这份 Markdown 写回语雀」等时使用。skill 完全自包含（不依赖任何本地仓库文件），走 Playwright + Chrome profile 登录态。**默认 read：只在对话里回答，绝不落盘**；明确要求下载/同步才 sync，明确要求更新/重写才 write。
---

# 公网语雀：阅读、同步与写回（www.yuque.com）

## 铁律：先分清「读 / 同步 / 写回」

| 用户说的是 | 用哪个模式 | 会动什么 |
| --- | --- | --- |
| 看一下 / 读一下 / 讲了什么 / 总结这篇 | **read（默认）** | 只读，**绝不写文件** |
| 同步 / 下载 / 拉取 / 保存到本地 | sync | 只写本地指定目录 |
| 更新语雀 / 重写这篇讲义 / 把 md 写回语雀 | write | **整篇覆盖远端正文**，先确认目标文档 |

- read 的结果只用于在对话里回答（总结、答疑、引用）：不落盘、不留临时 md，也不要把全文倒给用户（除非他要全文）。
- 用户没说「下载/同步/本地」字眼，一律 read；没说「更新/重写/写回」字眼，**绝不 write**。
- write 是破坏性操作：目标 slug 必须就是用户要改的那篇。不确定就先 `read` 一把，把标题/首段念给用户核对。
- 有现成脚本就**不要另写一次性抓取/写入脚本**。

## 清理约定：收尾必做

**最高优先级（write 后必做）**：把内容写入语雀文档**完成并校验通过后**，本轮对话在本地生成的**所有图片和文档都要删除**，不要留在工作区、`/tmp` 或任何历史目录：
- 本轮生成的 Markdown 讲义 / 报告 / 草稿（包括放在工作区里的 `.md`）；
- 本轮生成或重绘的图片（拓扑图、示意图、截图、导出图、上传用副本）；
- 中间产物（SVG、JSON、CSV、校验脚本、`--shot` 截图、`.lake`、临时目录、冒烟测试目录 / mock 示例 md）；
- 上传到语雀图床后的本地图片原件同样删除（语雀已有远端副本）。

**但用户提供的原始文件绝对不能动**：用户附件/引用路径里的 pptx、docx、xlsx、pdf、源码、图片、模板等，本轮生成的任何文件也不能以它们为删除目标；不改名、不移动、不删除，只读使用。写回校验若有缺失（`小节命中 N/N` 未满或失败），先保留产物排查，修好并通过后再清理。

| 产生物 | 何时删 |
| --- | --- |
| 本轮生成的 md 讲义/报告（含工作区产物） | 写回并校验通过后立即删 |
| 本轮生成/重绘的图片、截图及其上传副本 | 写回并校验通过后立即删 |
| 中间 svg/json/脚本、临时目录、`--shot`、`.lake`、测试目录 | 同上 |
| 用户提供的原始文件（附件、引用路径） | **永不删除、不移动、不改名** |
| `read` 模式（不落盘） | 无产物 |
| `sync` 的 `--out` 目录 | 保留（用户指定要的同步结果） |

- **落地方式**：`write` 一定带 `--cleanup <路径...>`，把本轮生成物（生成的 md、图片、临时目录）交给脚本；脚本在写入成功且小节校验通过后自动删除并打印 `🧹 已清理...`。**原始文件绝不放进 `--cleanup`**。
- 不要把「刚生成的文件」误当成需要给用户保留的交付物：语雀链接就是交付物，本地副本按本条删除。
- 删前核对绝对路径确实是本轮生成物（macOS 上 `/tmp` → `/private/tmp`）；删除要逐项精确，禁止 `rm -rf` 通配。
- user 明确说「保留本地文件」时才例外保留，并在汇报里说明。
- 删完在汇报里**说明删了什么、没删什么**，别默默处理。

## 定位

- **自包含**：能力全在本 skill 目录（`SKILL.md` + `scripts/sync_yuque.py` + `scripts/md2lake.py`），不引用外部仓库。
- **认证**：复用 Playwright MCP 的 Chrome profile 登录态（cookie），无需 API token。依赖 python3 + playwright + html2text（缺则 `pip3 install playwright html2text`）。
- **能力**：
  - `read` 读单篇，Markdown 打到 stdout；
  - `sync` 整库拉到本地（source/slug 三级去重、lake→Markdown、codeblock 卡片解码）；
  - `write` 把本地 Markdown 转 lake 后整篇写回指定文档（含发布与结构校验、`--cleanup` 写后清理生成物）。

## 模式一：read 阅读文档（默认，不落盘）

```bash
python3 ~/.agents/skills/yuque-sync/scripts/sync_yuque.py read \
  https://www.yuque.com/owner/repo/docslug
```

- stdout 即完整 Markdown（首行注释带 source/updated/words 元信息）。
- 拿到内容后在对话里回答：按用户的问题组织（总结/答疑/摘录），长文档先给要点。
- 一次性看完即可，**不产生任何文件**。

## 模式二：sync 同步到本地（用户明确要求才用）

1. **前置检查**：
   - `python3 -c "import playwright, html2text"`（缺则 pip3 install）
   - **锁检查**：Chrome profile（默认 `~/Library/Caches/ms-playwright-mcp/mcp-chrome-780a29f`，可用 `YUQUE_CHROME_PROFILE` 覆盖）一次只允许一个进程；本会话开着 Playwright 浏览器就先 `browser_close`。
2. **先预览**（推荐）：
   ```bash
   python3 ~/.agents/skills/yuque-sync/scripts/sync_yuque.py sync \
     --repo https://www.yuque.com/owner/repo \
     --out ./输出目录 --dry-run
   ```
   输出「跳过 X 篇 / 待同步 Y 篇」+ 逐篇动作与路径，先给用户过目。
3. **正式同步**：去掉 `--dry-run`。几十篇约 1-3 分钟——`run_in_background` 或 timeout 设 300000。`--force` 强制重写正文（aliases/tags 保留），仅用户明确要求时用。
4. **登录态失效**：脚本自动弹可见浏览器等待人工登录（最长 5 分钟，提示语走 stderr 不污染 stdout）。
5. **校验**：末行 `🏁 同步完成! 成功/失败/跳过`；抽查 frontmatter 与代码块还原。
6. **汇报**：数量与清单。**不自动 git commit/push**。

## 模式三：write 把 Markdown 整篇写回（明确要求更新/重写才用）

```bash
# 先 dry-run 看转换结果
python3 ~/.agents/skills/yuque-sync/scripts/sync_yuque.py write \
  --md ~/个人知识库/scripts/yuque_lessons/课时05-VRP的使用和基本命令（V1）.md \
  --doc https://www.yuque.com/owner/repo/docslug --dry-run

# 确认目标后正式写（必须带 --yes；--cleanup 传本轮生成的 md/图片/临时目录，校验通过后自动删）
python3 ~/.agents/skills/yuque-sync/scripts/sync_yuque.py write \
  --md ~/个人知识库/scripts/yuque_lessons/课时05-VRP的使用和基本命令（V1）.md \
  --doc https://www.yuque.com/owner/repo/docslug \
  --yes --cleanup ./本轮生成的讲义.md ./本轮生成的图片目录
```

流程：Markdown →（`md2lake`）lake → GET 取 `draft_version` → `PUT /content` → `PUT /publish` → 回读按 `##` 标题命中率校验。

- **不加 `--yes` 直接拒绝执行**；`--dry-run` 只转换、`--no-publish` 只保存。
- 输出里确认三件事：目标标题对不对、`保存 200`、`小节命中 N/N`；有缺失就用 `--shot` 截图核对。
- 写完整篇覆盖，语雀保留历史版本（文档「历史」可回滚）。
- **写后清理**：写入并校验通过后，用 `--cleanup` 删除本轮生成的所有本地图片与文档（**用户原始文件绝不删**，详见「清理约定」），并在汇报中说明删除清单。
- 汇报：目标标题 + 链接 + 字数 + 命中率 + 已清理文件；**不自动 commit**。

## 内部 API（同一登录态）

在已登录的页面上下文 `fetch`：头带 `Accept` / `Content-Type` / `X-Requested-With: XMLHttpRequest`；写操作再加 `x-csrf-token` = cookie 的 `yuque_ctoken`。book_id 从页面 `window.appData.book.id` 取。

| 操作 | 请求 |
| --- | --- |
| 目录树 | `GET /api/books/{book_id}/toc` → `data.toc[]` |
| 读文档 | `GET /api/docs/{slug}?book_id={book_id}` → `data.content`（lake HTML） |
| 保存正文 | `PUT /api/docs/{doc_id}/content`，body：`{id, format:"lake", body_asl, save_type:"user", draft_version}` |
| 发布 | `PUT /api/docs/{doc_id}/publish`，body：`{format:"lake", notify:false}` |
| 新建（未实测） | `POST /api/docs`，body：`{book_id, type:"Doc", format:"markdown", title, body, status:0, insert_to_catalog:true, action:"appendChild"}` |
| 删除（未实测） | `DELETE /api/docs/{doc_id}` |

- `body_asl` 就是整篇 lake；`body_html` 不用传，服务端会渲染。
- `draft_version` 必须是最新值：过期返回 `400 conflict`（响应里带服务端当前 HTML）。脚本会自动刷新重试一次。
- 只改 `PUT /api/docs/{doc_id}` + `format:"markdown"` 是旧笔记里的写法，验收时确认过写不进去，以 `/content` + `body_asl` 为准。

## lake 写法要点（写回时按这个生成）

| 元素 | 写法 | 备注 |
| --- | --- | --- |
| 段落 / 标题 | `<p>` `<h2>` `<h3>` | 大纲由 h2/h3 自动生成 |
| 引用 | `<blockquote><p>…</p></blockquote>` | 首段适合放「一句话总结」 |
| 列表 | `<ul list="u8位hex"><li><p>…</p></li></ul>` | 嵌套 = li 里再套 ul；`<ol>` 同理 |
| 表格 | `<table class="lake-table" style="width:750px"><colgroup><col width="…">…<tbody><tr><td><p>…` | **没有 th**，表头靠 `<p><strong>`；列宽按内容估算，否则长命令断词 |
| 行内代码 | `<code>x</code>` | 渲染成 ne-code；`<card name="inlineCode">` 会显示「该卡片暂时无法显示」 |
| 代码块 | `<card type="inline" name="codeblock" value="data:%7B…%7D">` | `value` = `data:` + URL 编码 JSON；**mode 用 `plain`**，`shell` 会带折叠箭头和配色 |
| 元素 id | 可省略 | 服务端会自动补 `data-lake-id`，编辑器打开正常 |

## 已知坑

- **阅读≠下载、读≠写**：这是本 skill 最重要的行为边界（见开头铁律）。
- **Playwright profile 锁**：两进程同用必报错；先停占用者（含本会话浏览器）。
- **走 `/api/`，不用 `/api/v2/`**（后者对登录态 401）。
- **zone/登录网关**：导航可能挂起；脚本已兜底（commit 级导航 + URL 判断），最终弹窗人工登录。
- **`draft_version` 冲突**：连续写两次就会遇到，必须重新 GET；脚本已重试一次。
- **PUT /content 的 body 里不能带 `id`**：带了会返回 `400 invalid format: markdown, can not save use body field`（服务端误判 format）。脚本已按此修正；自己写脚本时务必只发 `{format, body_asl, draft_version, save_type}`。
- **长度会变**：语雀在查看/编辑时给 lake 补 id，`content` 长度会膨胀（2.8 万 → 10 万级），**不要拿长度当校验**，用标题命中率。
- **断词**：正文全局 `word-break: break-all`，长命令在行尾会断开（`display curre|nt-configuration`），是渲染行为，不是数据坏了。
- **限流**：API 有限速，脚本 0.25s 间隔，别改小。
- **命名去重（sync）**：靠 frontmatter `source:` / `yuque_slug:`；中英文同义标题产生的重复文件人工合并一次后即稳定。

## 配置与示例

```bash
# 阅读（默认，不落盘）
python3 ~/.agents/skills/yuque-sync/scripts/sync_yuque.py read https://www.yuque.com/owner/repo/docslug

# 同步整库（用户明确要求时）
python3 ~/.agents/skills/yuque-sync/scripts/sync_yuque.py sync --repo owner/repo --out ~/目录 --dry-run

# 写回单篇（明确要求更新/重写时，必须带 --yes）
python3 ~/.agents/skills/yuque-sync/scripts/sync_yuque.py write --md 讲义.md \
  --doc https://www.yuque.com/owner/repo/docslug --yes
```

- 脚本本体：`scripts/sync_yuque.py`（read / sync / write），转换器：`scripts/md2lake.py`（Markdown → lake）。
- 本目录是唯一真身：克隆到 `~/.agents/skills/yuque-sync`（需要时可在 `~/.claude/skills/yuque-sync` 建软链）即可使用，见仓库 README 的安装说明。
