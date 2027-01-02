---
name: Mrright36988__summary-template
version: 1.0.0
description: "把一场讲座/分享的录音（外加 PPT 照片或 PPT 文件）反编译成一页自包含、杂志级精排的 HTML 纪要——『主编精选』式编辑风格：暖纸底色 + 衬线×等宽字体对位、约 20 个版面模块、手写 SVG 概念图、首部可挂活动直播链接、正文可内嵌 PPT 幻灯片图片。当用户给到一段讲座录音 / 转写稿 / 纪要，希望产出一篇可分享的单页 HTML 长文洞察时使用。"
metadata:
  requires:
    bins: [python3]                 # 仅「模型编排」内置脚本需要；纯排版不需要
    env: [GEMINI_API_KEY]            # 同上；缺失则自动回退（见「模型编排」）
  assets:
    - assets/styles.css              # 设计系统皮肤（从参考页逐字抽取 + PPT 图片模块）
    - assets/skeleton.html           # HTML 骨架：head + 顶栏 + 正文槽位 {{BODY}} + 分享卡 + JS
    - scripts/transcribe_gemini.py   # A 段：录音→转写（Gemini 原生音频）
    - scripts/read_slides_gemini.py  # B 段：PPT 图→结构化 JSON（Gemini 视觉）
---

# leo-insight

把**录音（+PPT）→ 单页精排 HTML 洞察**。本 skill 只负责"内容提炼 + 排版生成"，转写交给上游。

## 输入 / 输出

**输入**（缺啥问啥，见末尾「输入契约」）：

- `录音` 或 `转写稿` 或 `纪要`（三选一即可，按可得性）。
- `活动元信息`：标题、讲者、主办、地点、时长、日期。
- `直播/相册链接`（可选，挂在首部）。
- `PPT`：幻灯片照片（图片 URL / 本地文件）或 `.pptx`/`.pdf` 文件（可选，内嵌进正文）。

**输出**：**一个自包含的单文件 `.html`** + **一份同名 `.pdf`**（CSS 内联、可直接分享、移动端自适应、带"生成分享卡"功能；PDF 由 HTML 一键导出，见 ⑦——默认两种格式都产出）。

## 资产（务必复用，别重写）

- **`assets/styles.css`** = 整套视觉皮肤。**逐字内联**进产物的 `<style>`，不要改色板/字体/组件规则——风格一致性 100% 靠它。
- **`assets/skeleton.html`** = 页面外壳。复制它，填 `<head>` 与分享卡的 `{{...}}` 占位，把正文塞进 `{{BODY}}`。
- **参考实现** = `insight/luqi` 那一页本身（本 skill 即从它反编译而来）。拿不准某模块长相时，对照它。

---

## 模型编排（多模态→Gemini，生成→宿主模型）

本 skill 按**模态自动分流**：吃录音、读 PPT 这类多模态前段交给 Gemini；提炼与生成精排 HTML/SVG 留给运行本 skill 的宿主模型（如 Claude）——前者要"看懂世界"，后者要"写好代码与版式"。

| 阶段 | 交给谁 | 怎么调 |
|---|---|---|
| **A 录音 → 转写** | Gemini（原生音频） | `python3 scripts/transcribe_gemini.py <音频> > transcript.txt` |
| **B 读 PPT 图/视频** | Gemini（多模态视觉） | `python3 scripts/read_slides_gemini.py <按序图...> > slides.json` |
| **C 提炼 + 生成 HTML/SVG** | 宿主模型（你自己） | 不外包——这是质量命门，见下方流水线 ②–⑦ |

- **环境**：`GEMINI_API_KEY` 必填；`GEMINI_MODEL` 可选（默认模型名可能过时，按当前可用模型覆盖）。依赖：`pip install -r scripts/requirements.txt`。也可在**项目根 `.env`** 写 `GEMINI_API_KEY` / `GEMINI_MODEL`，脚本启动时自动加载（`.env` 已在 `.gitignore` 中，真实 env 优先）。
- **长音频要点**：Gemini 是思考型模型——转写脚本已 `thinking_budget=0` 防止思考 token 吃光输出、上传后等 `ACTIVE` 再生成、并对中文文件名做 ASCII 兜底。**逐字稿超 ~2 小时易撞 65k 输出上限**：要"摘要/详述"就直接让模型出结构化纪要（绕开上限）；要"逐字稿"优先用专用 ASR。
- **回退**（脚本失败会非零退出并打印原因，你据此切换——**绝不跳过该步、绝不编造内容**）：
  - A 无 Gemini → 用 Plaud `get_transcript`/`get_note`，或任意可用 ASR。
  - B 无 Gemini → 用宿主模型自身视觉直接读图。
- **可替换**：路由是约定不是锁死。若宿主模型本身多模态够强，可让它兼做 A/B；脚本只是把"多模态走 Gemini"这条偏好固化下来。

---

## 流水线（7 步）

### ① 备料（多模态走 Gemini，见「模型编排」）

- **音频** → `scripts/transcribe_gemini.py` 得转写稿；无 Gemini 则回退 Plaud `get_transcript`/`get_note` 或其它 ASR。已直接给转写稿/纪要就跳过本步。
- **PPT**：`.pptx/.pdf` 先逐页导出为图片；连同照片**按播放顺序**喂 `scripts/read_slides_gemini.py` 得 `slides.json`（每张含 summary / ocr_text / suggested_section / caption / render_hint）。无 Gemini 则由宿主模型自己看图。

### ② 提炼结构（这是质量的命门）

从素材里抽出：

- **1 句核心论点** → 首部 pull-quote。
- **1 段总论**（300–400 字，关键句 `<strong>` 加粗）→ `.thesis`。
- **5–9 个章节**：每节定一个标题 + 一句导语，并**为它挑一个最合适的版面模块**（见模块目录的"何时用"）。
- **8–12 条金句**：从转写稿里**逐字摘**，不要改写 → `.quotes-block`。
- **延展线索**：标记若干值得"延伸/关联"的核心实体（作品 / 作家 / 人物 / 理论 / 事件），留到 ③ 步联网检索，别在这里脑补。
- **标签**若干 → `.tags-row`。

### ③ 延展 · 检索关联（联网，做真关联，不靠脑补）

"延展"分两类，**先做第一类**：

- **检索关联（必须联网）**：对 ② 标记的核心实体，用宿主 agent 的 Web 检索（`WebSearch` / `WebFetch`，或带联网的 OpenRouter 模型）查证，产出**带真实链接的「延伸阅读 · 关联」**——创作背景、权威评论、影视/舞台改编、理论出处、相关作品。**每条都要有可点击来源。**
- **编辑推演**：在检索关联之外，再补 1–2 条跨场对读 / 反问，**显式标明是编辑视角**，不能伪装成讲者原话。
- 纪律：先列 5–8 个实体当检索词；每个抓 1–2 条可靠来源（维基 / 权威媒体 / 学术）；查不到就不写，**绝不编造链接**。

### ④ 起页

复制 `skeleton.html`，填这些占位：

- **品牌（全部可留空，模板不绑定任何品牌；没有就填空字符串）**：`{{BRAND}}`（栏目/出版方名，顶栏 + og + 分享卡共用）、`{{BRAND_TAGLINE}}`（分享卡副标语）、`{{BRAND_MARK}}`（分享卡方块 logo 里的单字）、`{{HOME_URL}}`（顶栏返回链接，无则 `#`）、`{{SITE_URL}}`（二维码下网址）。**不要再硬编码任何具体品牌名。**
- **head**：`{{DOC_TITLE}}` `{{META_DESCRIPTION}}` `{{OG_TITLE}}` `{{OG_DESCRIPTION}}`。
- **分享卡**：`{{SHARE_TITLE}}` `{{SHARE_QUOTE}}` `{{SHARE_SPEAKER}}` `{{SHARE_DATE}}` `{{SHARE_TAGS}}`。

### ⑤ 写正文（填进 `{{BODY}}`）

按下面「版面语法」组织，每节用「模块目录」里的片段。对照「质量基线」自查。

### ⑥ 配图（吃 `slides.json`）

- 按每张的 `suggested_section` 把图插到**对应小节**；`caption` 直接填进 `figcaption`（补图号）；`ocr_text` 用于精确制图 / 引用幻灯片数字。
- `render_hint=photo` → 用 `.fig` / `.fig-grid` 放原图；`render_hint=svg` → **手写 `<svg>`**（见 SVG 指南）重画成矢量概念图，不用图表库；`both` → 先 SVG 提炼逻辑、再 `.fig` 附原图佐证，并配「查看 PPT 原图 →」链接。
- 原则：现场/数据照片用 `.fig`；需要被"重新结构化"的抽象框架用 SVG。

### ⑦ 自包含 & 收尾

- 把 `styles.css` 内容**整段内联**进 `<head><style>…</style>`（分享出去才不丢样式）。
- PPT 图：能用稳定图床 URL 最好；要彻底自包含就 base64 内嵌（注意体积）。
- 校验：单个 `<h1>`、所有 `{{…}}` 已替换、移动端 600px 下网格塌成单列、每张图都有 caption。
- 命名 `slug.html`（如 `luqi.html`），URL 形态 `/insight/<slug>`。
- **导出 PDF（默认产物，HTML 与 PDF 一并交付）**：`node build/render_pdf.mjs <slug>.html` → 生成同名单页连续版 `<slug>-纪要.pdf`（`printBackground` 保留暖纸底色与配色，自动隐藏顶栏/分享浮层，SVG/卡片不被分页截断）；加 `--a4` 出 A4 分页版供打印。依赖 `puppeteer-core` + 本机 Chrome（与切卡片同环境）。

---

## 版面语法（每一节的固定节奏）

```
§ 章节头(.sec-head)  →  导语(.sec-intro)  →  一个模块(列表/图表/卡片/表/SVG/.fig)
```

全文开头是「首部块」，结尾是「金句 → 分隔线 → 延展 → 标签 → 页脚」。模块之间留白靠各自 margin，不要堆纯 `<p>`。

---

## 模块目录（直接抄片段，按需替换文字）

**首部块**（BODY 最前；含直播链接与 thesis）

```html
<div class="meta-label">{{栏目标签}} · {{讲者}} · {{YYYY·MM·DD}}</div>
<h1 class="page-title">{{主标题}}<br>{{副标题}}</h1>
<div class="event-chips">
  <span class="ev-chip">{{讲者}}</span><span class="ev-chip">{{主办}}</span>
  <span class="ev-chip">{{地点}}</span><span class="ev-chip">{{时长}}</span><span class="ev-chip">{{日期}}</span>
</div>
<!-- 首部直播/相册链接（可选）-->
<a class="gallery-link" href="{{LIVE_URL}}" target="_blank" rel="noopener">▷ 活动图片直播 →</a>
<blockquote class="pull-quote">
  <div class="pull-quote-text">{{一句核心引言}}</div>
  <div class="pull-quote-attr">— {{讲者}} · {{场合}} · {{日期}}</div>
</blockquote>
<p class="thesis">{{300–400 字总论点，关键句 <strong>加粗</strong>}}</p>
```

**章节 + 要点列表**（最常用）

```html
<div class="sec-head">{{章节标题}}</div>
<p class="sec-intro">{{导语}}</p>
<ul class="pts">
  <li><strong>{{要点}}</strong>：{{说明}}</li>
</ul>
```

**PPT 幻灯片图片**（单张 / 两栏）

```html
<figure class="fig">
  <img src="{{SLIDE_URL}}" alt="{{这张幻灯片的内容}}" loading="lazy">
  <figcaption class="fig-cap"><span class="n">图 1</span>{{这张讲了什么 / 关键数据}}</figcaption>
</figure>

<div class="fig-grid">
  <figure class="fig"><img src="{{URL_A}}" alt=""><figcaption class="fig-cap"><span class="n">图 2</span>…</figcaption></figure>
  <figure class="fig"><img src="{{URL_B}}" alt=""><figcaption class="fig-cap"><span class="n">图 3</span>…</figcaption></figure>
</div>
```

**编号时间线 / 范式列表**（讲"演进/分代"用）

```html
<div class="paradigm-list">
  <div class="paradigm-item">
    <div class="para-num">01</div>
    <div>
      <div class="para-era">{{时代/阶段}}</div>
      <div class="para-title">{{标题}}</div>
      <div class="para-desc">{{描述}}</div>
      <span class="para-tag">{{标签}}</span>
    </div>
  </div>
</div>
```

**纯 CSS 条形图**（比较量级/距离/占比，不必精确）

```html
<div class="dist-chart">
  <div class="dist-row">
    <div class="dist-era">{{标签}}</div>
    <div class="dist-bar-wrap"><div class="dist-bar" style="width:100%"></div></div>
    <div class="dist-label">{{值}}</div>
  </div>
</div>
```

**矩阵卡片**（风险/步骤/分类，2 列）`.risk-matrix`

```html
<div class="risk-matrix">
  <div class="risk-cell">
    <div class="risk-num">{{编号/标记}}</div>
    <div class="risk-title">{{标题}}</div>
    <div class="risk-desc">{{说明}}</div>
  </div>
</div>
```

**人物卡**（案例人物，2–3 列）`.person-grid`

```html
<div class="person-grid">
  <div class="person-card">
    <div class="pc-name">{{姓名}}</div>
    <div class="pc-thesis">{{一句标签}}</div>
    <div class="pc-impact">{{影响/事迹}}</div>
  </div>
</div>
```

**行动条目**（大编号的"怎么做"）`.action-three`

```html
<div class="action-three">
  <div class="action-item">
    <div class="action-num">01</div>
    <div class="action-content">
      <div class="action-title">{{标题}}</div>
      <div class="action-desc">{{说明，可用 <strong>加粗</strong> 与 <br><br> 分段}}</div>
    </div>
  </div>
</div>
```

**数据表**（公司/清单/对照）`.portfolio-table`

```html
<table class="portfolio-table">
  <thead><tr><th>{{列1}}</th><th>{{列2}}</th><th>{{列3}}</th></tr></thead>
  <tbody>
    <tr><td>{{名称}}</td><td>{{字段}}</td><td class="hi">{{高亮}} <span class="badge">{{徽标}}</span></td></tr>
  </tbody>
</table>
```

**公式/口号块**（一句被反复引用的核心式子）`.formula-block`

```html
<div class="formula-block">{{公式或口号}}<br><br>{{补充说明}}</div>
```

**年代线**（时间相变事件）`.epoch-line`

```html
<div class="epoch-line">
  <div class="epoch-item">
    <div class="ep-year">{{年份}}</div>
    <div class="ep-event"><strong>{{事件}}</strong>——{{说明}} <span class="ep-marker">{{标记}}</span></div>
  </div>
</div>
```

**过去→未来对比**`.vibe-compare`（左旧 / 中箭头 / 右新）

```html
<div class="vibe-compare">
  <div class="vc-col vc-past"><div class="vc-col-title">{{旧范式}}</div>
    <div class="vc-item">{{A}}</div><div class="vc-item">{{B}}</div></div>
  <div class="vc-arrow">过 去 ─→ 未 来</div>
  <div class="vc-col vc-future"><div class="vc-col-title">{{新范式}}</div>
    <div class="vc-block"><div class="vc-bname">{{名}}</div><div class="vc-bsub">{{说明}}</div></div></div>
</div>
```

**金句块**（结尾前，8–12 条逐字金句）`.quotes-block`

```html
<div class="quotes-block">
  <div class="quotes-label">金句</div>
  <div class="quote-item">{{逐字金句}}</div>
</div>
```

**延展块**（先检索关联、再编辑推演；见流水线 ③）

```html
<hr class="divider">
<div class="ext-head">§ 延展 · 延伸与关联</div>

<!-- A. 延伸阅读·关联：联网检索得来，必须带真实链接 -->
<div class="ext-block">
  <div class="ext-block-title">延伸阅读 · 关联</div>
  <ul>
    <li><strong>{{关联类型，如 创作背景 / 影视改编 / 理论出处}}</strong>：{{一句说明}} <a href="{{真实URL}}" target="_blank" rel="noopener">来源 →</a></li>
  </ul>
</div>

<!-- B. 编辑推演：显式标明是编辑视角 -->
<div class="ext-block">
  <div class="ext-block-title">{{推演小标题}}</div>
  <p>{{段落，<strong>加粗</strong>}}</p>
  <ul>
    <li>{{要点}}</li>
    <li class="q">{{一句开放式追问}}</li>
  </ul>
</div>
```

**标签 + 页脚**（全文末尾；品牌走 `{{BRAND}}`，可留空）

```html
<div class="tags-row"><span class="tag">{{标签}}</span></div>
<footer>
  <div>{{BRAND}}</div>
  <div>{{主办}} · {{活动名}} · {{日期}} · {{地点}} · {{时长}}</div>
  <div>活动图片直播：<a href="{{LIVE_URL}}" target="_blank" rel="noopener">查看完整现场影像</a></div>
  <div>本页内容为整理，非演讲方官方发布 · <a href="{{HOME_URL}}">返回</a></div>
</footer>
```

---

## SVG 概念图指南

用来把**抽象关系**重新结构化（不是放照片）。统一外壳：

```html
<div class="impact-chart-wrap">
  <div class="impact-chart-title">{{图标题}}</div>
  <div class="impact-chart-sub">{{副题/图例}}</div>
  <svg viewBox="0 0 540 240" class="impact-svg" preserveAspectRatio="xMidYMid meet"> … </svg>
  <div class="impact-chart-caption">{{一句话点题，可 <strong>加粗</strong>}}</div>
</div>
```

`styles.css` 已备好这些文字样式钩子，挑对应图型直接用：

- 坐标/曲线图：`.axis-label .axis-title .curve-label .curve-label-sm`（面积积分图、成长曲线）
- 三角关系：`.tri-label .tri-sub .tri-center`（如"三位一体"）
- 漏斗：`.funnel-title .funnel-input .funnel-name .funnel-desc .funnel-bottom`
- 维恩+斜率：`.venn-label .venn-center .slope-title .slope-box-title .slope-plus .slope-arrow`
- 流程图：`.flow-section .flow-role .flow-vibe .flow-cross .flow-fdx`（角色框 + 箭头 `<marker>`）
- 闭环：`.org-title .org-node .org-center .org-tag .org-conclusion`
- 雷达：`.radar-label .radar-sub`（多维评估）
- 通用：文字也可用内联 `style="fill:var(--t)/var(--p)/var(--ink-2)"` 直接上色（CSS 变量在 SVG 内有效）

**做法**：手算坐标，`<polygon>/<path>/<line>/<circle>/<text>` 拼，箭头用 `<defs><marker>`，配色沿用墨绿 `--t`/蓝 `rgba(82,150,200,…)`/紫 `--p`。坐标拿不准时，直接照搬参考页里同型图的数值再改文字。

---

## 质量基线（每篇必须达到）

- **视觉密度**：≥ 2 张手绘 SVG 概念图；用到 ≥ 4 种不同模块（别通篇 `ul.pts`）；正文每 2–3 个区块就穿插一个视觉模块或 pull-quote 调节奏，向参考页 luqi 的密度看齐。
- **内容深度**：6–9 节；每节落到**具体**（台词 / 数字 / 例子 / 人名 / 作品），杜绝泛泛而谈；金句 8–12 条逐字。
- **延展**：≥ 3 块，且**至少含真实检索关联**（带可点链接、有出处）；检索关联与编辑推演分开标注。

---

## 反模式（务必避免）

- ❌ 编造素材里没有的数字、人名、结论、与会者、日期——**只整理与延展，不虚构**；延展必须标明是编辑推演。
- ❌ 改写金句（要逐字）。
- ❌ 引入 React/Tailwind/任何 CSS 框架或图表库——保持单文件、手写 SVG。
- ❌ 破坏"衬线正文 × 等宽元信息"的对位，或改 740px 版心 / 暖纸底色。
- ❌ PPT 图不配 caption；多个 `<h1>`；占位符忘了替换。
- ❌ 长文堆成一连串 `<p>`——每节都要落到一个模块。
- ❌ 通篇只有 `ul.pts`、零 SVG——视觉单调，不达「质量基线」。
- ❌ 延展靠脑补、无出处，或编造链接（查不到宁可不写）。
- ❌ 在产物里硬编码具体品牌名——品牌一律走 `{{BRAND}}` 等占位，可留空。

## 输入契约（开工前先确认，缺则问用户）

1. 录音 / 转写稿 / 纪要——至少给一个。
2. 元信息：标题、讲者、主办、地点、时长、日期。
3. 直播/相册链接（要不要挂首部）。
4. PPT：有没有？是照片 URL、本地图、还是 .pptx/.pdf？大概几张、对应哪些主题？
5. 图片如何托管：图床 URL / 本地 / base64 自包含？
6. 品牌（可选）：栏目名 / 标语 / logo 单字 / 返回链接 / 站点网址——没有就留空，模板不写死任何品牌。
