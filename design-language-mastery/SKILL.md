---
name: design-language-mastery
description: 【主动必执·界面审美与排版工艺】构建网页 UI 或 macOS 原生界面时加载。含精选线上参考源速查、艺术指导原则、反 AI 模板套路与克制表达边界、当代字体搭配与中西文混排标尺。
---

# Design Language Mastery — 界面审美、艺术指导与排版工艺

> **触发属性：主动必执（Web / macOS UI 产物加载）**
> 编写 Web 页面或 macOS 原生界面时执行本规范；深度视觉打磨或设计重做时结合 [`impeccable-craft-rubric.md`](./references/impeccable-craft-rubric.md)。HTML 转 PDF 讲义/论文/试卷交由 [`pdf-typesetting-master`](../pdf-typesetting-master/SKILL.md)。

---

## 0. 精选外部参考源（拒绝闭门造车，按需方便即查）

做商业产品、品牌展示页、作品集或需要风格突破时，动手写布局前先看真实高水准案例，不要凭空套记忆里的旧模板；简单内部小工具或快速原型无需硬刷流程。

| 需求方向 | 高信噪比参考源（方便检索，避开灌水素材站） | 怎么用最顺手 |
| :--- | :--- | :--- |
| **商业 App / 产品交互流** | 已安装 `mobbin` 插件（先读其 `search` 技能） | 直接搜真实线上产品的核心页面结构、信息密度与状态流 |
| **极简 / 瑞士网格 / 品牌官网** | `minimal.gallery`、`siteinspire.com`、`godly.website` | 用 `search_web` 按题材/风格检索（如 `site:minimal.gallery editorial portfolio`）看布局与留白节奏 |
| **成熟品牌设计规范** | `VoltAgent/awesome-design-md` | 风格接近 Linear / Apple / Stripe / Vercel / Framer / Wired 时直接 `curl` 拉对应 `DESIGN.md`（命令见 rubric） |
| **字体搭配与杂志版式** | `typewolf.com`、`fontshare.com`、`readymag.com` | 查经过验证的字体搭配与免费商用高质量字体（如 *Satoshi*、*Switzer*、*Cabinet Grotesk*） |
| **现代微交互与单文件组件** | `motion.dev` / `animations.dev`、`component.gallery`、`21st.dev` | 查 DOM 弹簧动效、共享元素过渡与无障碍组件范式 |

> 配图优先使用真实摄影（Unsplash / Pexels 或用户实拍）或精准几何矢量，不用糊弄人的抽象渐变球占位。

---

## 1. 反 AI 模板套路 vs 允许的审美表达

反 AI 味不是“什么手法都不准用”，而是**封死廉价模板套路，同时保留有设计意图的表现力**（完整审校项见 [`impeccable-craft-rubric.md`](./references/impeccable-craft-rubric.md)）。

### 死守的 AI 塑料感红线（无例外禁止）
- **一代与二代 AI 模板套路**：禁止一上来就是“居中大标题 + 双胶囊按钮 + 三栏等宽圆角图标卡片”及卡片套卡片；同样警惕强模型的**二代新套路**——嘴上反蓝紫卡片，手上一秒滑进“暖纸底 + 国际橙 + 虚构京都硬件/工作室 + 拿扁平 SVG 示意图顶替实拍产品 + 只把卡片框换成细线的同一套三栏骨架”。需要实体产品或人物质感时用真实摄影或高质量渲染，不拿扁平矢量糊弄。
- **AI 蓝紫霓虹与脏光晕**：严禁 `#6366f1`–`#8b5cf6` 发光球、零偏移彩色外发光光环（Glow Halo）。
- **双层画框（Double Framing）**：同一元素不同时叠粗边框与大面积软阴影——要么 `1px` 细线零阴影，要么柔和定向阴影配无边框/发丝边。
- **低级视觉噪音**：禁止后台味 `border-left: 4px solid` 粗彩条、满屏彩色小胶囊、彩色 Emoji 冒充图标、粗糙涂鸦 SVG、代码块 `/ \` 字符画（Accident 008）与原生 `#ff0000/#00ff00/#0000ff` 高饱和图表色。

### 解绑为“看意图与克制”的表现手法（高手用得出彩，禁用滥用）
- **眉题（Eyebrow）与 `01 / 02` 序号**：在瑞士网格、编辑部目录、多章节展示页中可以克制使用，靠字距与留白建秩序；禁止给每个平庸区块机械套胶囊标签。
- **等宽字体元数据（Monospace Metadata）**：在开发者工具、硬件/工业风或数据面板里用于时间、版本、坐标、状态标签很有精密感；不拿来装普通口号副标题。
- **轻度颗粒质感与网格底纹**：摄影站、暖纸阅读页或技术蓝图里可加极淡的 `feTurbulence` 纸纹/胶片颗粒或细点阵背景去数字塑料感，保持低透明度不抢正文。
- **大圆角（`20–28px`）与毛玻璃**：Apple Bento 卡片、悬浮导航岛与 macOS 原生材质语境可以大胆用，遵守同心圆角律（$R_{\text{outer}} = R_{\text{inner}} + P$），不在普通白底表单上乱糊模糊层。
- **文字渐变与动效编排**：仅在主视觉 Hero 金属/光线质感或真实物理弹簧微交互（共享元素过渡、标题裁切揭示）里使用；禁止每滚一屏就千篇一律上浮淡入。

---

## 2. 艺术指导与底层工艺

### A. 跳出“安全灰白”：艺术指导三抓手
不要把所有网页都做成千篇一律的“低饱和灰白 1px 卡片”，先定性格再写 CSS：
1. **尺度反差**：主视觉标题与正文拉开鲜明比例（例如 `clamp(2.8rem, 6vw, 5.5rem)` 配 `15–16px` 正文），用体量差而不是框线建层级。
2. **色彩决断**：主色克制不等于全站无色——敢在 Hero、数据高亮或关键行动区使用一个有性格的品牌色或深沉底面（如克莱因蓝、深墨绿、暖砖红、纯墨黑），其余大面积交给中性底色呼吸。
3. **非对称与满出血节奏**：善用非对称分栏（如 `4:8`、`3:5:4`）、满出血摄影/影像和主动留白，让版面像一本好杂志或实体展览，而不是后台表单。

### B. 当代字体搭配与部署纪律
**严禁把所有项目写死在私装字体（如本机 `Anthropic` 字体）上。** 按气质选经过验证的字体搭配：
- **现代编辑 / 作品集 / 品牌官网**：`Instrument Serif` 或 `Fraunces`（标题）+ `Inter` / `Geist`（正文）；长文人文配 `Newsreader` / `Source Serif 4` / `Charter` + `"Noto Serif SC", "Songti SC", serif`。
- **新现代产品 / SaaS / 设计工具**：`Satoshi` / `Switzer`（Fontshare）或 `Geist` / `Plus Jakarta Sans` / `IBM Plex Sans` 配 `"PingFang SC"`；精密数据与元信息配 `Geist Mono` / `JetBrains Mono`。
- **macOS 原生 App**：系统语义字体 `SF Pro`、`SF Mono`、`New York` 配 `"PingFang SC"`，图标用单色 SF Symbols（`isTemplate = true`）。
- **部署纪律**：对外 Web 项目走 `@fontsource` / Google Fonts / Fontshare / 自托管 WOFF2 或通用系统栈（配 `font-display: swap`），禁 `file:///` 本地字体路径。

### C. 中西文混排、对比度与细节标尺
- **标题字距**：纯英文 Display 标题开 `font-optical-sizing: auto` 并收紧字距（`-0.02em ~ -0.04em`）、行高 `1.05–1.18`；**含中文标题保持 `letter-spacing: 0`**，绝不挤压汉字。
- **阅读节奏**：中文长文 `line-height: 1.7–1.8`、`max-width: 38–42em`；纯英文正文 `1.5–1.6`、`max-width: 65ch`；macOS `"Songti SC"` 加 `font-synthesis: style` 防伪粗体。
- **表面细节**：正文对比度 $\ge 4.5:1$、大标题 $\ge 3:1$；数字列开 `tabular-nums`；统一主题化 `::selection`、`caret-color`、`:focus-visible`、`text-underline-offset` 与滚动条。
- **空间与动效**：遵循 `4/8px` 间距阶梯，标题上留白大于下留白；热区 $\ge 36\text{px}$（触控/macOS $\ge 44\text{pt}$）；仅动画化合成属性（`transform`/`opacity`/`clip-path`/`filter`），尊重 `prefers-reduced-motion`。

---

## 3. 题材起点参考（自由延展，不受盒子限制）

| 题材气质 | 视觉方向参考 | 关键手法 |
| :--- | :--- | :--- |
| **macOS 原生工具 / 浮层** | Apple HIG 原生材质 | `.ultraThinMaterial` / 连续圆角 / 单色 SF Symbols / 语义色 |
| **开发者 / 硬件 / 音频工作台** | Precision / Industrial（Linear · Teenage Engineering） | 阶梯暗面（`#0A0A0C`→`#141519`）、`1px` 细线、等宽元数据、高辨识度硬件点缀色 |
| **效率产品 / 数据面板** | Crisp Daylight（Stripe · Raycast Light） | 通透中性底面、清晰字重与数字对齐、克制定向影、信息主次分明 |
| **摄影 / 建筑 / 杂志 / 个人站** | Swiss Editorial（Minimal Gallery · Readymag） | 非对称网格、大尺度衬线/无衬线碰撞、满出血实拍、轻颗粒与克制章节序号 |
| **人文长文 / 书信 / 讲道笔记** | Warm Tactile Paper | 暖纸底（`#FAF8F5`）、温润炭黑（`#1C1B18`）、书卷衬线与舒适行宽 |
| **其他创意/艺术/游戏主题** | 从内容原创艺术指导 | 先查线上标杆案例，定主色阶、字形张力与动态语言，守住第 1、2 节底线 |
