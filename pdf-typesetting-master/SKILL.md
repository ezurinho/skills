---
name: pdf-typesetting-master
description: >-
  【主动必执·PDF出版级字体与版式工艺】生成任何 PDF（习题旁注、讲义、总结、论文、试卷、报告）时自动执行。支持经典结构性字体搭配与同源字体、黑白打印高对比层级、教科书旁注/轻线表母版与 pdf-press 质检编译。
---

# PDF Typesetting Master — 出版级 PDF 字体、构图与打印工艺

> **触发属性：主动必执（生成任何 PDF 时加载）**
> 参考 Robert Bringhurst (*The Elements of Typographic Style*)、Matthew Butterick (*Practical Typography*) 与现代中日文印刷规范。用 `pdf-press` 拦截硬伤并导出逐页 2x PNG，再用 `read_file` 亲眼把关版面节奏。

---

## 1. 要根治的三类廉价 PDF 病根

1. **同一句话或公式内跨字体打架**：正文是衬线体，结果 `strong`、数字或行内公式突然跳成无衬线黑体，导致字高、基线与笔画气质撕裂。
2. **脏框、粗彩条与硬塞表格**：堆砌 `#efefef` 脏灰框、`4px` 后台左彩条、虚线盒、土味 `[解]`/`[答]` 方框与答案下划线，或者把课本习题硬塞进四列 Excel 铁窗格。
3. **只顾屏幕缩放、不顾纸面打印**：正文压到 `7pt–8.5pt`、靠浅蓝/浅灰字分层（黑白打印糊成一片），或坐标网格线过浅导致打印机丢线。

---

## 2. 出版级排版七条准则

1. **字体体系：同源优先，也允许经典结构性搭配（严禁行内跳变）**
   - **路线 A · 全篇同源体系**（最稳、适合高密讲义/试卷/课本旁注）：
     - 书卷衬线栈：`ui-serif, "New York", "Charter", "Iowan Old Style", "Noto Serif SC", "Songti SC", Georgia, serif`（加 `font-synthesis: style;`，仅用 `400/700` 防宋体伪粗体）；
     - 现代无衬线栈：`-apple-system, BlinkMacSystemFont, "SF Pro Text", "PingFang SC", "Hiragino Sans GB", sans-serif`（或外发用 `Inter` / `IBM Plex Sans` + `"PingFang SC"`）。
   - **路线 B · 经典结构性搭配**（适合长报告、论文、杂志/专题讲义、书信）：
     - **衬线正文 + 无衬线结构件**：正文用书卷衬线保证长时间阅读舒适，页眉、章节小标、表头、图注或侧栏标签用干净无衬线（如 Superfamily `Source Serif 4 + Source Sans 3`，或本机 `Charter / New York + SF Pro / PingFang SC`）建立清晰的功能层级。
     - **唯一铁律**：切换只发生在**结构层级之间**，严禁在同一句、同一段落或行内公式内跨衬线/无衬线跳变（仅行内代码允许等宽字体）。含中文标题保持 `letter-spacing: 0`。
2. **纸面可读字号与黑白打印高对比**
   - 纸面阅读正文推荐 **`10pt–10.5pt`**（紧凑双栏/汇总表不低于 **`9.5pt`**，旁注不低于 **`9pt`**；注意 macOS `Songti SC` 在 `9.5pt` 以下打印横画偏细，长文打印尽量用 `10pt+` 或 `Noto Serif SC`）。
   - 纸底纯白 `#FFFFFF`，默认按黑白打印可读设计：靠纯黑 `#000000` / 深炭灰 `#262626`、字重、字号差与留白分层，不靠红蓝彩字区分核心信息；屏幕阅览或正式报告可克制使用 1–2 个低饱和学术点缀色（如 `#2B5B84`、`#B84A39`、`#2D5A43`）。
   - SVG 黑白坐标图网格线不浅于 `#B8B8B8`（线宽 $\ge 0.6\text{pt}$）；曲线穿过刻度数字时给 `<text>` 加白色描边（`paint-order="stroke" stroke="#FFFFFF"`）防压字。
3. **克制留白与允许无框极淡纸色底面**
   - 严禁 `#efefef` 脏灰框、`border-left >= 2px` 后台粗彩条、虚线边框、土味 `[解]`/`[答]` 方框与答案下划线。
   - **允许无边框的极淡纸色底面**（如 `#F7F7F5` 或 `#FAF9F6`，零粗边框、零阴影）轻托核心定理、原典引文或关键提示块，帮密集页面建立呼吸与停顿。
4. **阅读行宽、无框多栏与教科书旁注栏**
   - 长文单栏行宽控制在约 `35–42` 中文字（或英文 `55–70` 字符），中文行高 `1.55–1.72`；课本习题旁注采用左右双栏（左 `48.5%` 原题与干净黑白图 | 右栏 `0.6pt solid #BDBDBD` 细竖线隔出解法与人话注释），每题「题干 + 图表 + 读图总注」包进 `.q-intro-pair { break-inside: avoid; }`。
   - 多条短法则或对比项用 `.two-col`（`grid-template-columns: 1fr 1fr; column-gap: 28pt;`）无框并排。
5. **按内容占比排轻线表（非试卷零铁窗格）**
   - 去掉冗余 `#` 序号列；短标识列设 `white-space: nowrap` 占窄宽，长解析列占大头防 2–5 字断行尾巴。
   - 非手写答题表只用 `0.5pt solid #EEEEEE` 极淡行间横线（表头与末行 `#CCCCCC`），零竖线，解析列内不刷 `<strong>` 加粗。
6. **公式与图解选型**
   - 简单化学式/幂次用 `<sub>`/`<sup>` 与标准 Unicode 符号（`→`、`±`、`×`、`≤`）；分式使用与正文同源字体的行内 CSS `.frac` 或内联矢量 SVG，绝不用字符画或纯文本斜杠乱拼。
7. **自然流式分页与有意图的留白**
   - 单页容器用 `.page-sheet { min-height: 100vh; display: flex; flex-direction: column; }`，禁用 `justify-content: space-between`，仅用 `footer { margin-top: auto; }` 将页脚推至页底。
   - 不乱插硬分页；`break-inside: avoid` 只加在最小原子单元（`tr`、`.col-block`、`.fig-row`、`.q-intro-pair`、`.sub-row`）。尊重封面、信件、章节起页的自然留白，不为了凑填充率硬拉字号或塞废话。

---

## 3. 黄金母版与 `pdf-press` 质检编译

| 产物类型 | 起始母版 | 编译与审计命令 |
| :--- | :--- | :--- |
| **长文报告 / 论文 / 书信 / 专题讲义（经典出版风）** | [`resources/editorial_report_template.html`](./resources/editorial_report_template.html) | `pdf-press input.html output.pdf`（短单页/封面加 `--allow-short`） |
| **课本习题整理 / 练习册旁注（黑白原书风）** | [`resources/textbook_margin_template.html`](./resources/textbook_margin_template.html) | `pdf-press input.html output.pdf` |
| **知识汇总 / 命名对照表 / 复习卡片（无衬线轻线表）** | [`resources/study_guide_template.html`](./resources/study_guide_template.html) | `pdf-press input.html output.pdf`（短单页加 `--allow-short`） |
| **已有 PDF 逐页转图与空间审计** | — | `pdf-press existing.pdf` |

`pdf-press`（源码：[`scripts/pdf_press.py`](./scripts/pdf_press.py)）会在编译前静态拦截硬伤（缺少纸张声明、行内跨字体跳变、非试卷四框表、`#efefef` 脏灰框/粗彩左条/虚线/AI 蓝紫霓虹、`space-between`、正文 `< 9pt`、土味 `[解]/[答]` 方框与答案下划线），编译后经预编译 macOS `PDFKit` 审计器导出逐页 2x PNG：对极端排版灾难（墨迹 $> 24\%$ 挤爆、内部断层 $> 35\%$、孤尾页 $< 25\%$）硬拦截，其余留白比例给 `WARN` 提示，由 `read_file` 逐页看图按真实版面美感最终拍板。
