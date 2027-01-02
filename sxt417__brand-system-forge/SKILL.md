---
name: sxt417__brand-system-forge
description: Brand System Forge 根据用户提供的 Logo 建立有证据、可追溯、经过质量门禁的品牌标识与视觉系统规范。适用于 Brand System Forge、VI 设计、品牌手册、品牌规范、VI 手册、品牌视觉识别系统，以及 PNG、JPG、SVG、PDF、AI Logo 的分析、清理、证据标注、HTML/PDF 生成与验收。强制验证品牌名、行业、Logo 最终版状态和 Logo Quality Score；所有规范数据必须标记 source/confidence，证据不足时动态删页并禁止虚构摄影、包装、空间或复杂插画系统。必须同时输出经过 fail-closed QA 的 16:9 HTML 与 PDF，且严格排除品牌视觉应用、应用场景、物料模型和落地效果图。
---

# Brand System Forge

从用户提供的标志建立有证据支撑的品牌系统，再将其整理为统一的视觉规范手册。把标志视为设计证据，不得据此虚构品牌战略、生产参数或知识产权事实。

## 范围边界（硬规则）

- 默认只制作“品牌标识”和“品牌视觉系统”两部分，随后进入系统总结页，并以独立 `Thanks` 页作为全册最后一页。
- 坚决不生成“品牌视觉应用”章节。
- 不生成数字产品、社交传播、包装、服装、导视、办公物料等应用页，不生成对应物料模型、效果图或场景图。
- 不得因为参考手册包含应用章节而照搬；参考手册中的应用页只可用于理解版式节奏，不进入交付物。
- 用户要求具体应用时，明确说明该内容不属于本技能；如需继续，应改用其他独立工作流，且不得把结果并入本品牌手册。
- 禁止生成纯氛围过场页、品牌宣言页或口号展示页：页面如果只有标志、口号、抽象光斑、渐变、纯色场或装饰图形，却不包含可执行的规范、测量、证据或使用规则，必须删除。唯一例外是全册最后一页的 `Thanks` 结束页。
- 每本手册必须且只能生成 1 页 `Thanks` 结束页，且必须位于全册最后；不得在其后增加联系信息、附录、口号或其他页面。
- 每本手册只允许生成 1 页封面。不得再生成深浅两版、备用封面、封面变体或第二主视觉页；封面后直接进入 `01 品牌标识` 章节页或首个有明确规则价值的页面。
- 每次最终交付必须同时包含可编辑 HTML 与同版 PDF。只生成其中一种格式，或两种格式内容、页数、画幅不一致，均视为任务未完成。
- 口号只能使用用户明确提供或品牌正式文件中已确认的版本；不得为了填充页面自行拟写。

## Logo 宽高比锁定（硬规则）

- 全册每一个 Logo 实例都必须保持源文件的固有宽高比，包括封面、章节页左下角、页眉页脚、结构图、安全区域、最小尺寸、灰度测试、错误用法、摆放网格、总结页和 `Thanks` 页。不得压扁、拉长、强制方形化或分别缩放 X/Y 轴。
- Logo 容器可以同时定义宽度和高度，但容器内的 Logo 必须使用 `object-fit: contain`；Logo 图像自身优先使用 `width: auto; height: auto`，只固定一个维度并用 `max-width` / `max-height` 限制边界。不得给 Logo 图像同时写入互相冲突的固定宽度与固定高度。
- 所有生成的 Logo `<img>` 必须带有统一的基础类和比例锁定标记，例如 `class="logo ..." data-logo-lock="true"`。专用类不得替换或绕过基础 `logo` 类。
- 禁止对有效 Logo 使用 `scaleX()`、`scaleY()`、非等比 SVG `preserveAspectRatio="none"`、`object-fit: fill` 或任何会改变宽高比的处理。唯一例外是明确标注“禁止拉伸”的错误用法演示；该演示不得被复用为有效资产。
- 渲染后必须把每个非错误演示 Logo 的可见宽高比与源文件或 SVG `viewBox` 对比；偏差超过 1% 即判定 QA 失败，必须修复并重新导出。

## Logo 色块内边距（硬规则）

- Logo 放入单独色块、灰度测试格、深浅背景格或其他封闭色彩容器时，不得贴边。每个 Logo 与自己所在色块的四边之间必须保留可见小间距。
- 1920 × 1080 模板中，色块单元默认使用不小于 `16px` 的内边距；特别狭小的单元可降至 `12px`，但不得为 `0`。Logo 必须在扣除内边距后的可用区域内等比缩小和居中。
- 色块容器必须使用 `box-sizing: border-box`、明确 `padding` 和 `overflow: hidden`；容器内 Logo 使用 `max-width: 100%`、`max-height: 100%` 与 `object-fit: contain`。不得通过负外边距、裁切或放大 Logo 消除间距。

## 必要输入与停止条件

生成前必须获得 `brand.name`、`brand.logo`、`brand.industry` 和 `brand.logo_final`，并将它们写为 `{value, source, confidence}` 证据记录。缺失时停止生成并至少询问：

- 品牌名称是什么？
- 所属行业是什么？
- Logo 是否最终版本？

`industry` 只接受 `technology`、`food`、`finance`、`education`、`medical`、`culture`、`fashion` 或 `consumer`。行业只影响标记为建议的色彩、图形和排版方向，不能被当作新资产存在的证据。

优先接受 SVG、PDF 或 AI 矢量文件；无矢量文件时使用最高分辨率透明 PNG。PNG 不得直接进入手册，必须使用独立净图资产并通过边缘人工验收。

## Evidence Status（硬规则）

所有可执行规范数据必须是 `{value, source, confidence}` 证据记录。`source` 只允许 `verified`、`extracted`、`derived`、`recommended`；`confidence` 只允许 `high`、`medium`、`low`。完整结构见 [brand-spec-schema.md](references/brand-spec-schema.md)。

- `verified`：用户明确提供或正式文件确认。
- `extracted`：从用户素材中可重复提取。
- `derived`：根据 Logo 可见几何或测试推导。
- `recommended`：设计建议，不是官方规范。

每个规则页都必须在 HTML 中保留 `data-evidence-source` 和 `data-evidence-confidence` 元数据，并与 `source/brand-spec.json`、`report/evidence.json` 一致。采用千问编辑模板时，不得在页面左栏或左下角可见地显示 `Source`、`Confidence`、`Recommended Direction` 等证据英文；左下角严格只保留参考版式中的页脚短线与“日期 + 版本号”。`confidence: low` 数据不得进入手册正文，只能进入 `report/evidence.json` 的省略记录。

## Brand Asset Confidence Gate

- 高可信：允许根据已提供 Logo 生成 Logo 规范、比例、色彩提取、字体建议和基础辅助图形。
- 中可信：允许生成品牌调性和视觉方向，但必须显示 `Recommended Direction`。
- 低可信：不得自动生成品牌摄影、产品视觉、包装、空间设计或复杂插画系统。证据不足时记录 `Insufficient brand evidence. Recommendation only.` 并动态删除对应页。

`logo_lockups`、`small_format_mark`、`co_branding`、`imagery` 和 `expression` 只有在 `source` 为 `verified` 或 `extracted` 时才可进入手册。没有合作 Logo 就删除联合标志页；没有影像素材就删除摄影/影像页。

## 加载参考文件

- 规划页序前，阅读 [manual-blueprint.md](references/manual-blueprint.md)。
- 设计或渲染前，阅读 [visual-system-rules.md](references/visual-system-rules.md)。
- 用户要求沿用千问手册的编辑节奏、布局或辅助线画法时，阅读 [source-study-qwen-v1.md](references/source-study-qwen-v1.md)。
- 创建 `brand-spec.json` 或运行生成器前，阅读 [brand-spec-schema.md](references/brand-spec-schema.md)。
- 选择或调整封面时，阅读 [cover-style-library.md](references/cover-style-library.md)。

## 工作流程

### 1. 检查源文件

1. 清点全部标志版本并保留原文件。
2. 优先使用矢量图稿。对于 `.ai` 文件，先用 `file`、`pdfinfo` 判断是否包含 PDF 数据；可解析时使用 `pdftoppm` 渲染画板。
3. 对栅格或 SVG 文件运行：

   ```bash
   scripts/analyze_logo.py LOGO --output logo-analysis.json
   ```

   栅格标志存在纯色背景或多余画布时，同时运行：

   ```bash
   scripts/analyze_logo.py LOGO --output logo-analysis.json --normalized-output assets/logo-normalized.png
   ```

   PNG 必须输出为新的 `logo-normalized.png`，不得覆盖用户原文件。
4. 将分析结果中的 `logo_quality` 和 `color_profile` 原样写入 `brand-spec.json`。质量分包含 `resolution_score`、`background_score`、`edge_quality_score`、`format_score` 和 `overall_score`，且 `source` 必须为 `extracted`。
5. 应用质量门禁：`overall_score < 60` 时停止并提示 `Logo quality is insufficient. Please upload SVG or transparent PNG.`；`60–80` 允许继续但必须显示 `Logo quality may affect accuracy.`；`> 80` 正常继续。不得手工篡改分数绕过门禁。
6. 在白色、黑色、50% 灰色和棋盘格背景上，以 400%–800% 检查净图边缘。清除白边、黑边、残留底色、孤立像素、杂点和透明区脏像素，保留正常抗锯齿过渡。
7. 净图未通过人工检查时不得继续。通过后才可将 `brand.logo` 指向净图，并写入 `"raster_logo_edge_status": "verified"`。
8. 将 `visible_aspect_ratio` 和 `guide_geometry` 写入 `measurement`，并分别标记 `extracted` 或 `derived`。SVG `viewBox` 含额外留白时，先导出透明 PNG 再重新分析。
9. 如果 `color_profile.has_chromatic_color` 为 `false`，不得将新颜色声称为从 Logo 提取或推导；新颜色只能使用 `source: recommended`。

### 2. 定义视觉系统

以示例文件为基础创建 `brand-spec.json`，至少定义：

- 主标志、字标、组合标志、单色版和反白版；
- 基于稳定结构或可见边界定义的 `X`；
- 安全区域和数字/印刷最小尺寸；未经提供的数据必须标注为建议；
- 主色、辅助色、HEX 和 RGB；CMYK/Pantone 未经验证时必须标注为换算值或建议值；
- 辅助色必须与标志中的有彩主色保持接近饱和度或色度，并有可说明的类似色、互补色或分裂互补关系；不得用一组近白浅色代替真正的辅助色；
- 满足可读性的文字与背景组合；
- 中文与西文字体职责，以及可合法使用的系统回退字体；
- 从真实标志几何关系推导的辅助图形；
- 只有用户提供或素材中可提取的影像、插画、三维材质或动效系统才能进入手册。仅凭 Logo 不得创建这些系统。

### 3. 规划手册

使用三种页数上限模式：`compact` 18 页、`standard` 27 页（默认）、`extended` 30 页。这些数值是上限，不是填充指标；证据不足时动态删页，实际页数可少于模式上限，绝不得为凑页数创建资产。手册只保持两个叙事章节：

1. 品牌标识：哪些元素必须稳定。
2. 视觉系统：品牌如何扩展。

视觉系统结束后直接进入结束页。不得添加第三章“品牌视觉应用”。

使用章节页、密集规则页和留白规则页形成节奏。高冲击力页面也必须承载真实的规范信息，不得用纯氛围页代替。按 [manual-blueprint.md](references/manual-blueprint.md) 选择页面；缺少依据的章节直接省略，不得用空泛文案或装饰光效填充。

章节间页采用明确的章节识别：中英文章节名位于左上，小型品牌标志位于左下，右下放置超大两位数章节编号（`01`、`02`……）。大编号必须完整显示、保持高对比，不得被裁切、压缩或仅以页眉小号数字代替。

使用千问编辑模板时，手册的排版字体固定为：英文及数字使用 `Plus Jakarta Sans Regular`，中文使用 `Alibaba PuHuiTi 3`。英文不使用合成粗体；中文正文使用 Light，中文注释与常规信息使用 Regular，中文副标题和强调信息使用 Medium/Bold。优先嵌入 [assets/fonts](assets/fonts) 中的字体文件，不得以 Arial Rounded、Inter、PingFang 或浏览器默认字体冒充。

规则页语言层级为硬规则：英文只用于英文主标题、页眉元数据、必要技术术语和字体样张；中文用于中文副标题和其下全部说明性副文案。文字、色值、图形或样张下方的小号注释不得出现任何长串英文；授权提醒统一使用中文“商业使用前须确认字体可用性及授权许可”。每个规则页的说明段落必须标记 `lang="zh-CN"` 且实际包含中文，不得使用英文说明段落填充。

封面默认从编辑型大字、柔和光晕、满版渐变和左右分栏几何四类中选择。先根据品牌气质、标志宽高比和已定义的渐变资产评分；只在最高分并列时，按品牌名的固定种子做可复现的随机选择。不得每次导出都无条件换封面。用户明确指定时，将 `cover.style` 设为对应类型并优先遵循。

### 4. 创建图形资产

- 尽量使用矢量方式重建辅助线和规范图。
- 从实际标志生成结构网格、安全区域、灰度测试、色板、比例图和摆放网格。
- 灰度测试页必须在 `0%–40%` 深色背景使用 `rev()`，在 `50%–100%` 背景使用标准 Logo。优先使用已验证反白资产；未提供时只允许在测试画面中使用确定性的单色白渲染，不得据此生成或交付伪造的 `logo-white` 文件。
- 所有灰度测试格和标志背景色块必须为 Logo 保留独立内边距；先扣除色块内边距，再在剩余区域内等比缩小并居中 Logo，不得让可见图形接触色块边缘。
- 色彩比例图必须由 `colors.proportions` 数据逐段生成，图例中的百分比、环图弧长和颜色必须一一对应；不得使用硬编码比例或仅依赖未验收的 CSS 渐变。
- 主色与辅助色色卡必须使用同一等高网格行，所有卡片共享完整顶线与底线；禁止首卡跨行、单卡加高、瀑布式高低错落或依内容高度自由伸缩。色块区使用弹性高度；名称、色值与职责信息必须置于等高的信息区中，文字组在该区域内上下居中，并在各卡片之间保持统一起止位置与基线。
- 主色与辅助色页不得在色卡后方再放置通用浅灰底板。色卡必须直接铺在白色主画板上，取消色卡组外层的灰色内边和背板；当选中色为浅灰、近白或与通用灰底接近时，仍直接显示该色本身，不叠加后方灰色块。
- 千问式安全区域图使用 `W × X` 可见图稿区域，四周增加 `0.5X`，只给四个角落添加斜线，并绘制 `0.5X / X / 0.5X` 纵向尺寸标尺。
- 标志位置规范必须同时展示横版、竖版和方形画幅，并让三个画幅共用顶线、线宽、边缘单位和标注系统。横版默认四栏、竖版两栏、方形三栏；标志只放在明确批准的锚点，不得用空框与随机色块代替真实标志。
- 方形标志使用 `X × X` 中央区域；横向或纵向标志保持真实宽高比，不得为了套模板而压缩、拉伸或强制变成正方形。
- 章节页左下角 Logo 必须放入比例锁定容器：横版 Logo 使用限定高度和自动宽度，近方形标志使用限定边长；不得把横版组合标志直接写成固定正方形尺寸。
- 最小尺寸样本必须按测试后的真实 CSS 像素高度显示，不得为了看清而放大。
- 仅在表达影像、材质或视觉语言方向时使用图像生成；不得借此制作应用场景、物料模型或落地效果图。
- 图像生成不得重画标志，也不得把生成图包装成品牌应用示例。
- 正文功能图标统一使用 Lucide 风格；不得使用 Emoji、符号字体或装饰性 Unicode 图标。
- 所有浅灰主画板或灰色内容块，必须将完整内容组合（图形、标注、尺寸线、图例和图注）作为一个包围盒，在可用内框中水平、垂直居中。不得使用 `translate`、单独外边距或绝对坐标为整组手工补偏；应由父容器的 Flex/Grid 居中完成。满版色板或矩阵可以占满内框，但整个行列系统仍必须居中。

### 5. 渲染

1. 从 [brand-spec.example.json](assets/brand-spec.example.json) 开始填写。
2. 先运行硬门禁校验，不通过时不得创建 HTML：

   ```bash
   scripts/validate_spec.py --spec brand-spec.json --report evidence.json
   ```

3. 默认使用项目级 fail-closed 命令一次完成目录组装、HTML、PDF 和 QA。命令先在临时目录生成，只有 PDF QA 通过后才将整个目录移入最终位置：

   ```bash
   scripts/build_project.py --spec brand-spec.json --output Brand_Project
   ```

4. 如需分步调试，使用 `build_manual.py --evidence-report report/evidence.json` 生成 HTML，再使用 `export_pdf.py --qa-report report/evidence.json` 导出。`export_pdf.py` 必须先打印到临时 PDF，验收通过后才替换最终 PDF。
5. HTML 与 PDF 必须来自同一份最新 spec 和同一 HTML。将 HTML 作为可编辑源文件；不得声称 HTML 原生支持 AI、InDesign 或 PPTX 编辑。
6. 使用千问编辑模板时，保持 `--page-x`、`--header-rule-y`、`--content-y`、`--intro-w`、`--stage-x` 等页面锚点不变。

### 6. 验收

自动 QA 必须检查 HTML/PDF 页数、PDF 页尺寸、字体资源、图像数据、缺失内容、每页渲染结果、唯一封面、末页 `Thanks`、每个规则页的证据元数据，以及千问模板左下角是否只包含页脚短线与“日期 + 版本号”。将 PDF 每页渲染为 PNG，同时检查全册缩略图和关键页原尺寸图。任一自动检查失败时写入 `Export QA Failed`、HTML/PDF 页数和失败原因，并阻止最终目录输出。

必须满足：

- 没有裁切、重叠、缺失、拉伸、压扁或模糊；所有非错误演示 Logo 的渲染宽高比与源文件偏差不超过 1%；
- 所有带 Logo 的色块、灰度格和深浅背景格都保留至少 `12px` 可见内边距，默认为 `16px`；Logo 不得接触任何一侧色块边缘；
- 全册必须精确包含 1 页 `Thanks` 结束页，且它是 HTML 和 PDF 的最后一页；`Thanks` 文字完整可见，左下标志使用已验证的反白版并保持原始比例。
- 全册封面页数必须精确为 1；出现第二封面、备用封面或同系统变体页即判定为不合格。
- 封面类型与品牌气质相符，不是无条件随机；同一 `brand-spec.json` 重复生成时封面类型一致；封面标志不变形、不被裁切，标题与元数据仍在安全边距内；
- 页眉、页脚、网格、边距、页码、标题层级和中英文基线一致；
- 每张章节间页都具有完整可见的右下角超大两位数章节编号，并与左上标题、左下标志形成稳定三点构图；
- 千问模板规则页保持：页眉第二项与主画板共用 `x=524`，标题与主画板共用 `y=219`，左栏和页脚共用 `x=59`；
- 千问模板规则页左下角不得出现 `Source`、`Confidence`、证据状态、推荐方向或其他附加英文；该区域只能显示 `x=59`、`y=979`、`w=346` 的页脚短线，以及从 `y=1001` 开始的“日期 + 版本号”；
- 每个灰色主画板内，完整内容包围盒中心与可用内框中心在水平、垂直方向的偏差均不超过 8px；必要的光学校正不超过 12px，且必须记录原因，不得保留无依据的手工位移。
- 标志宽高比正确，安全区域标注来自可见边界；
- 标志位置规范中的全部画幅共用同一顶线与 `0.5X` 边缘逻辑，分栏比例可读，真实标志锚点一致且没有任意漂移；
- 手册使用的 PNG 标志全部来自独立净图文件，并已在白、黑、灰和棋盘格背景下通过 400%–800% 边缘检查；不存在白边、黑边、底色残留、孤立像素或毛边；
- 最小尺寸和图注在交付尺寸下仍可读；
- 页面色值与规范数据一致；
- 主色与辅助色色卡全部上下对齐、等高，首卡不跨行；卡片标题、色值与职责信息置于等高信息区中，文字组上下居中并共享一致基线；
- 主色与辅助色页使用白色直铺画板且外层 `padding: 0`；色卡后方不存在 `#F6F6F6` 或其他通用灰色底板，浅灰、近白色块直接显示色值本身；
- 色彩比例总和为 100%，环图分段数量与图例项目数量一致；每个分段的弧长等于对应百分比，最终 PNG/PDF 中不得退化为单色圆环；
- 辅助色与标志有彩主色的 HSL 饱和度差通常不超过 15–20 个百分点，且每个色相都能说明其色彩关系和使用职责；
- 千问模板中的 PDF 字体资源包含 `PlusJakartaSans-Regular` 与 `AlibabaPuHuiTi`，且没有 Arial Rounded、Inter 或 PingFang 替代字体；
- 每个规则页的说明性副文案均为中文，具有 `lang="zh-CN"` 且实际包含中文；英文只保留在允许的标题、元数据、必要技术术语和字体样张中；所有 `<small>`、图注、职责说明和文字下方的小号注释不含三个及以上英文单词组成的长句，也不含超过 18 个字母的连续英文词；
- 功能文字具备足够对比度；
- 没有未经支持的事实、隐藏占位符或缺图；
- 每个规则页的 `data-evidence-source` 和 `data-evidence-confidence` 均完整存在，且与 `source/brand-spec.json` 及 `report/evidence.json` 一致；证据状态不作为千问模板的可见页脚内容；
- 黑白 Logo 没有 `extracted` 或 `derived` 的新品牌色；任何新色均显式标为 `recommended`；
- 没有证据的联合标志、摄影、产品视觉、包装、空间设计和复杂插画页已删除；
- HTML 与 PDF 文件都存在、都可正常打开，页数与 16:9 画幅一致，且均对应最新版本；
- 全册不存在只有标志、口号、抽象光斑、渐变或装饰背景，却没有可执行规范信息的纯氛围页；
- 全册不包含“品牌视觉应用”、应用场景、物料模型或落地效果图页面。

发现问题后必须修改并重新渲染，直到最新检查结果干净。

## 交付

最终只交付通过 QA 的以下结构；没有已验证反白 Logo 时不得伪造 `logo-white` 文件：

```text
Brand_Project/
├── Brand_Guidelines.html
├── Brand_Guidelines.pdf
├── assets/
│   ├── logo.svg
│   └── logo-white.svg       # 仅在已提供/验证时存在
├── source/
│   └── brand-spec.json
└── report/
    └── evidence.json
```

`report/evidence.json` 必须同时包含输入校验、Logo Quality Score、资产门禁决策、省略页及原因、HTML/PDF 页数、字体、图像、内容和页尺寸 QA 结果。交付说明必须区分 `verified`、`extracted`、`derived` 和 `recommended`，并列出仍需品牌方、印刷供应商、商标顾问或字体授权方确认的决策。所有字体推荐页都必须显示中文授权提醒：“商业使用前须确认字体可用性及授权许可。”
