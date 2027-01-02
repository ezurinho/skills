---
name: web-article-archiver
description: |
  将单篇网页文章（知乎回答/专栏、微信公众号、B站专栏、飞书文档、一般博客）完整归档为 Obsidian Markdown，图片本地化到 Attachments 并以 WikiLink 注入正文。
  触发词：「下载这篇文章」「归档这篇文章」「输出到 X 目录」「这个链接输出到」「抓取这个回答」。
  适用场景：给定一个文章 URL 和一个目标目录，产出符合仓库规范的单篇 MD 文件（含 YAML Frontmatter、图片本地化、结构与原文一致）。
  不适用：批量列表抓取（用 xueqiu-post-archiver / bili-dynamic-archiver）、PDF 转换、直播转录提炼（用 live-knowledge-distiller）。
  局限：依赖用户已登录的 Chrome + Playwriter MCP 扩展；不负责 git commit/push（见「提交纪律」）。
metadata:
  craft:
    type: skill
---

# 网页文章归档器

把任意网页文章**忠实**归档为 Obsidian Markdown。核心信念：**结构与原文一致比文笔漂亮重要，图片位置正确比图片清晰重要。**

## 职责边界

| ✅ 做 | ❌ 不做 |
|------|--------|
| 单篇文章抓取 → 结构化 MD → 图片本地化 → 目录落位 → 校验 | 批量列表抓取（走专用归档器） |
| 保留原文一字不改（仅做不改变内容的排版） | 改写、摘要、删减、修正原文错字 |
| 剔除页面壳层（导航、点赞按钮、扫码关注、广告） | 编造原文没有的内容或图片 |
| 交付前跑校验脚本 | `git commit` / `git push`（等用户明确指令） |

## 输入参数

| 参数 | 必填 | 说明 | 示例 |
|------|------|------|------|
| `url` | ✅ | 文章 URL | `https://www.zhihu.com/question/x/answer/y` |
| `archive_dir` | ✅ | 目标目录（绝对路径） | `G:/Workspace/RawResourceBase/网络文章/政经` |
| `attachments_dir` | ❌ | 图片目录，默认 `<仓库根>/Attachments` | 同左 |
| `slug` | ❌ | 图片文件前缀，默认由标题+作者推导 | `韶山禁令_万相经济忽悠学` |
| `image_mode` | ❌ | 默认 `localize`（全部本地化）；`url` 表示保留在线图片 URL | `localize` |
| `article_text` | ❌ | 用户已在对话中贴出正文时直接使用，可跳过抓取 | — |

> **`attachments_dir` 默认规则**：图片统一扁平存放于仓库根的 `Attachments/`，不建子目录。若目标仓库有不同约定以仓库 `AGENTS.md` 为准。

## 第 1 步：平台路由

按表选择抓取通道，**不要对同一通道盲目重试**：

| 平台 | 首选 | 兜底 | 备注 |
|------|------|------|------|
| 微信公众号 `mp.weixin.qq.com` | `web_fetch` | Playwright 浏览器 | 常见验证码拦截 / 请求超时 → 直接转浏览器 |
| 知乎回答 `zhihu.com/question/*/answer/*` | **Playwright 浏览器** | — | `web_fetch` 基本都会 403，别浪费时间 |
| 知乎专栏 `zhuanlan.zhihu.com/p/*` | **Playwright 浏览器** | — | 同上 |
| 知乎想法 `zhihu.com/pin/*` | **Playwright 浏览器** | — | 结构化程度低于回答，需自行解析 |
| B站专栏/opus `bilibili.com/opus/*` | `web_fetch` | 浏览器 | 相对开放 |
| 飞书文档 `*.feishu.cn/docx/*` | **Playwright 浏览器** | — | 需登录态；`web_fetch` 报「重定向过多」 |
| 一般博客/新闻 | `web_fetch` | 浏览器 | — |

详细应对（Cookie、验证码、虚拟滚动、iframe 登录态）见 `references/platform-notes.md`。

浏览器连接异常（`Frame detached`、`Target closed`、截图超时）→ 先调用 `mcp__playwriter__reset` 重建 CDP 连接，再重试一次。

## 第 2 步：加载全文（**不可省略**）

懒加载是本流程头号杀手。**在提取任何图片 URL 之前，必须缓慢滚动全文**，否则会采到 SVG 占位符，进而导致后续编号系统性偏移。

用 `read_text_file` 读取 `references/extractor.js`，把其中「步骤 A」段作为 `mcp__playwriter__execute` 的 `code` 执行（该工具在页面上下文运行）。

滚动后**必须断言**：

```
真实图片 URL 数 === <figure> 元素总数
```

不相等 → 加大滚动密度（步长降到 500px、间隔提到 700ms）重滚，直到相等。占位符特征：`src` 为空、含 `.svg`、或 `data-actualsrc` 缺失。

## 第 3 步：结构化提取（**严禁 innerText**）

继续用 `references/extractor.js` 的「步骤 B」段，得到**有序块序列**：

```js
[{ t:'T', v:'文本' }, { t:'I', v:'图片URL', cap:'图注' }, ...]
```

三条铁律：

1. **绝不使用 `innerText` 代替**——它会丢失段落边界与图片位置，无法还原结构。
2. **图片归属只认 DOM 顺序**，绝不能靠「这是 XXX」句式模式推断。原文常见结构是 `<p>介绍</p><p>补充说明</p><figure>图</figure>`，图在**第二段之后**，不是第一段之后。
3. **`<figcaption>` 是图注，不是正文**，生成时用 `*斜体*` 标注。

提取完成后逐块核对块数：`文本块 + 图片块 === 总块数`，并通读一遍序列确认语义连贯。

## 第 4 步：图片本地化

`image_mode: localize`（默认）时全部下载：

1. **URL 规整**：`zhimg.com/50/v2-xxx_720w.jpg` → `zhimg.com/v2-xxx_r.jpg`（原始尺寸），去掉 `?source=` 等查询参数。
2. **命名与顺序绑定**：`<slug>_p01.jpg` … `<slug>_pNN.jpg`，NN 为两位补零的**图片在文档中的出现序号**。位置即凭证，永不因补图而错位。
3. 用 `download_file` 下载到 `attachments_dir`；已存在同名文件时加 `overwrite` 或用后续步骤覆盖。
4. 下载后核对磁盘文件数 === 图片块数。

`image_mode: url` 时保留在线 URL，但需在回复中说明「图片未本地化，链接可能失效」。

## 第 5 步：生成 Markdown

### Frontmatter（本仓库规范，写死）

```yaml
---
title: 原文标题
source_type: article
source_platform: 知乎
source_url: https://...
author: 作者名
publish_date: 2026-12-09
---
```

- `source_platform` 取值：`知乎` / `微信公众号` / `B站` / `飞书` / 平台名。
- **`publish_date` 必须取原文发布时间**，不是下载日期。知乎取「编辑于/发布于」中的日期，微信取正文顶部时间。
- 若目标仓库 `AGENTS.md` 明确规定了不同的 Frontmatter 模板，以 `AGENTS.md` 优先。

### 文件名

```
YYYY-MM-DD_标题截断_作者补充.md
```

- 日期用 `publish_date`（原文发布日）
- 标题去掉书名号、问号等符号，保留可读性，超长截断
- 知乎回答追加 `_<作者>回答`，专栏文章追加 `_<作者>`
- 示例：`2026-12-09_如何评价韶山关于未经允许禁止集会禁止挂横幅标语的禁令呢_万相经济忽悠学回答.md`

### 正文

- 以一级标题 `# 完整原标题` 开头
- **严格按块序列逐块输出**，不做段落合并、不做语义重组
- 图片用 Obsidian WikiLink：`![[<slug>_p01.jpg]]`（**不是** `![alt](路径)`）
- 块间隔一个空行

## 保真红线

| 可以做（不改变内容） | 不可以做（改变内容） |
|---------------------|---------------------|
| emoji 序号 `1️⃣` → Markdown 有序列表 `1.` | 改写、润色、缩写原文 |
| 分节标题加 `##` 便于 Obsidian 大纲导航 | 把口语化表达改成书面语 |
| 图注用 `*斜体*` 标注 | 修正原文错字（如「日新」应为「日薪」→ 保留原样并说明） |
| 删除页面壳层（登录提示、点赞、扫码、广告、推荐流） | 删除原文的 PS、附注、免责声明等正文内容 |
| 合并被页面拆碎的同一句话 | 用语义推断调整图片或段落顺序 |

> 发现原文疑似错误：**保留原样**，在最终回复中说明，不擅自修改。

## 第 6 步：交付前校验（**必须执行**）

运行 `scripts/verify-attachments.cjs`：

```bash
node "<skills>/web-article-archiver/scripts/verify-attachments.cjs" "<md 绝对路径>" "<attachments_dir>"
```

或经 `execute_javascript` 以模块方式调用。脚本只读，输出 JSON 报告。

检查项：

- [ ] Frontmatter 六个字段齐全且非空
- [ ] 正文 WikiLink 数量 == 磁盘图片文件数（按 `slug` 前缀匹配）
- [ ] 所有被引用的图片文件**确实存在**
- [ ] 无空 `src`、无残留占位符引用
- [ ] 编号 `p01..pNN` 连续无缺号
- [ ] 无重复引用同一文件（警告级）
- [ ] 磁盘上同前缀的「孤图」（未被引用）为 0（警告级）
- [ ] `publish_date` 不等于当天日期（疑似误填则复核）

任一项失败 → 回到对应步骤修复后**重新校验**，不要带着失败项交付。

## 提交纪律

- **不主动 `git commit` / `git push`**，归档完成后只汇报结果，等用户明确指令
- 提交前用 `git status` 检查全部变更，确认没有夹带非本次操作的改动
- `push` 被拒（远程有新提交）→ 用 `git pull --rebase` 而非 `merge`，避免无意义的 merge commit

## 回复用户的格式

归档完成后给出简明表格 + 保真说明：

| 项目 | 内容 |
|------|------|
| 文章标题 | … |
| 作者 / 平台 | … |
| 发布日期（原文） | … |
| 文件路径 | … |
| 文件大小 | … |
| 配图 | N 张已本地化 / 保留在线链接 |
| 校验结果 | 全部通过 / 有 N 项警告（说明） |

若有原文错字、编号跳号、内容缺失等特殊情况，一并如实说明。

## 参考资料

| 文件 | 内容 |
|------|------|
| `references/extractor.js` | 可直接注入的浏览器端代码：缓慢滚动懒加载 + TreeWalker 有序块提取 + URL 规整 + 断言校验 |
| `references/platform-notes.md` | 各平台抓取应对：微信验证码、知乎 403、飞书登录态与虚拟滚动、微信长图 |
| `references/antifailure-cases.md` | 失败案例库：症状 → 真因 → 正确做法（本技能的形成来源） |
| `scripts/verify-attachments.cjs` | 交付前只读校验脚本 |
