---
name: office-doc-craft
description: 【被动触发·原生 Office 文档精排】生成、修改或解析本地 `.docx` / `.pptx` / `.xlsx` 文件时激活（不含 PDF 与 Google 在线文档）。含 `docx`/`pptxgenjs`/`openpyxl` 核心避坑、公式防硬编码与出图核验。
---

# Office Doc Craft — 原生 Word / PPT / Excel 精排与避坑（被动触发）

> **触发属性：被动触发（吸收 `anthropics/skills` `docx`/`pptx`/`xlsx` 核心踩坑并适配本机 macOS）**
> 仅在交付物明确要求本地可编辑 `.docx` / `.pptx` / `.xlsx` 时加载。排版 PDF 走 [`pdf-typesetting-master`](../pdf-typesetting-master/SKILL.md)；在线协作直接走已装 Google Workspace 插件或 Canva MCP。

---

## 1. 零污染运行方式（macOS / Linux 通用）
优先通过 `uv`/`uvx` 与 `npx` 按需临时拉包，不污染系统全局环境：
- **Python 处理 Excel / 读取已有 Word**：`uv run --with openpyxl python3 script.py` 或 `uv run --with python-docx python3 script.py`（批量数据可加 `--with pandas`）；
- **Node 生成高颜值 Word / PPT**：临时目录跑 `npx` 或项目内按需装 `docx` / `pptxgenjs`；
- **快速读 `.docx` 纯文本**：macOS 可用自带 `textutil -convert txt -stdout input.docx`，Linux/通用环境可用 `pandoc -t markdown input.docx`。

---

## 2. 三类格式最易翻车的硬避坑（直接防踩雷）

### A. Word (`.docx`)
- **新建 vs 修改分流**：新建文档优先 `docx`（JS）或 `python-docx`；**精修已有带复杂样式/批注的 `.docx`** 时，`.docx` 本质是 ZIP+XML，必要时解包改 `word/document.xml` 再重打包，避免破坏原有模板样式。
- **常见排雷**：
  - `docx-js` 默认 A4；交北美学校作业按需显式设 US Letter（`width: 12240, height: 15840` DXA，1 英寸 = 1440 DXA）；
  - 表格列宽同时设表级 `columnWidths` 与单元格 `width`（用 `DXA` 绝不用百分比，百分比进 Google Docs 易塌）；
  - 单元格底纹用 `ShadingType.CLEAR`，绝不用 `SOLID`（会糊成死黑块）；
  - 列表用标准 `numbering` 配置，不手打 `•`；分页符 `PageBreak` 必须包在 `Paragraph` 里；不塞 `\n`，改拆多个 `Paragraph`；
  - 打包后顺手 `zip -d output.docx '*/' 2>/dev/null || true` 去掉目录条目（防云端协同软件拒开）。

### B. PowerPoint (`.pptx`)
- **单实例与盒模型**：每次导出新建一个 `new pptxgen()`，不跨文件复用；圆角 `rectRadius` 只对 `ROUNDED_RECTANGLE` 生效；
- **排版对齐**：`addText` 不靠占位符时加 `isTextBox: true`；文字需与图形/线条左边缘齐平时显式设 `margin: 0`（清除内置内边距）；不依赖不支持的纯色渐变 API，需要质感底图时直接贴高分位图；
- **版面克制**：遵循 [`design-language-mastery`](../design-language-mastery/SKILL.md)——一页只讲一个焦点、大留白、拒绝满页密字和低级边框堆砌。

### C. Excel (`.xlsx`)
- **一律写公式，严禁 Python 算完硬编码填死数**：汇总与衍生列必须写 Excel 公式（如 `=SUM(B2:B9)`），改动源数据时表能自动重算；所有手工假设值在表旁或批注标明来源；
- **改现有表守旧规**：修改已有工作簿时，先双轮读取（`data_only=False` 看公式 + `data_only=True` 看缓存值），只改输入单元格，不破坏原公式与配色约定；
- **缓存值提醒**：`openpyxl` 写入的新公式默认不带缓存值（`data_only=True` 回读为 `None`），交付前用本机 `Numbers` / Excel 或 LibreOffice 打开重算保存，或明确标注需在电子表格软件中自动重算，零 `#REF! / #DIV/0! / #VALUE! / #NAME?` 错误。

---

## 3. 交付前必看真图（协同 `sensory-render-verify`）
严禁脚本返回 0 就直接交文件，必须导出 PDF 并转 2x PNG 逐页看图：
- 若已装 LibreOffice：`soffice --headless --convert-to pdf output.docx --outdir /tmp/office_preview/`；
- 若未装 LibreOffice（本机默认有 `/Applications/Pages.app` 与 `/Applications/Numbers.app`）：用 AppleScript / JXA 静默导出 PDF 到 `/tmp/office_preview/`，再跑 **`pdf-press /tmp/office_preview/output.pdf`** 逐页导出 2x PNG 并用 `read_file` 亲眼核验无文字裁切、无表格撑破、无跨页孤行。
