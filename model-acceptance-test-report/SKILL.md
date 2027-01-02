---
name: model-acceptance-test-report
description: "Use when writing LLM acceptance test reports in HTML."
version: 1.2.1
author: huanghuancai
license: MIT
metadata:
  hermes:
    tags: [report, html, acceptance-test, llm-serving, model-onboarding]
    related_skills: []
---

# 模型上架验收测试报告（HTML）

把模型在推理平台（ModelArts / vLLM-Ascend / 网关）上架前后的验收测试结果，产出一份**交付级单文件 HTML 报告**（功能 + 性能 + 精度）。风格取自一份交付级模型上架验收测试报告。

## When to Use / 何时使用
- 模型上架/上线前后的验收测试，需要交付正式测试报告（功能符合性 / SLA 并发 / 精度基准）。
- 用户拿来一份已有验收报告说“按这个格式/模板写新的”。
- 需要把一堆 JSON 结果（功能用例、perf、accuracy）汇总成可读、可打印、可归档的报告。

## 输出形态（硬约束）
- **单文件 HTML**：`<style>` 内联，无外部 CSS/JS/图片依赖；双击可开；浏览器“打印为 PDF”可直接出报告。
- 中文排版；等宽 `.mono` 只用于代码、字段名、数值单位。
- 文件名 `<模型>-模型上架验收测试报告vX.Y.html`。

## 设计系统（复用，不改配色）
- CSS 变量：`--ink --muted --line --bg --card --ok --bad --warn --skip --brand`。
- 组件类：
  - `header.hero`（标题区）+ `.sub` `.meta` `.verdict(-ok/-bad/-warn)` `.docref`
  - `section.card` + `h2`（章，左侧蓝色条） + `h3.sec`（小节，绿色条） + `h3`（普通子标题）
  - `.tsum`（绿色结论框，每章开头写“结论：…”）
  - `.kpis > .kpi(.ok/.bad/.warn)` → `.n`(数字) `.l`(标签)
  - `.docq`（蓝色引文框：官方支持/接入要求与限制原文）
  - `p.lede`（灰色导语/计数）
  - `table/th/td` + `td.mono/.mono`
  - `.badge(.ok/.bad/.warn/.skip)`（状态）
  - `details > summary + pre.evidence`（请求/响应证据折叠）
  - `pre.code`（命令示例）
  - 可选：`.note` `.issue(.warn)` `.tag` `.bar` `.donut` `.overview` `.grid2`
- **完整 CSS 只在一处**：见 `templates/report_template.html`。⚠️ 别把同一段 CSS 重复粘贴——源报告把 `.docq/.evidence/h3.sec` 那几行复制了约 200 次（无效膨胀 ~900KB），是反面教材。

## 报告骨架（章节顺序）
> 上述 1–5 章是“功能/性能/精度”验收报告的骨架。若本次只做了智能体能力基准（如 Terminal-Bench），见下节「智能体能力基准报告」。

1. **测试概述 + 部署与运行环境**：信息表（模型名称/服务 `model` 字段、服务 URL、**API KEY 打码**、上下文长度与最大/默认输出）+ **部署信息（有则写，无则注明「不适用」，禁止编造）**：容器镜像（`image:tag`/`@digest`、来源/大小）+ 服务启动配置（如有：**直接贴启动脚本原文** `pre.code`，不整理成参数表；密钥打码）+ 调用示例（`pre.code` curl）+ `lede` 预期返回。测试命令在本章或末章「附：测试命令」汇总（见下「测试命令」节）。
2. **功能验收（详细测试结果）**：`tsum` 整体统计（总用例 / 通过 / 不通过 / 不支持 / 不涉及 + 重点问题编号索引）→ 按“官方文档章节”逐段分组，每段 `h3.sec` 段名 → `docq` 官方支持与限制原文 → `lede` 本段计数 → 用例表。
3. **性能测试（并发寻优 / SLA）**：`tsum` 结论（满足 SLA 的最大并发 + 首个不达标档原因）→ `kpis`（最大并发 / 该档 TTFT / TPOT / 吞吐 / 首个失败档）→ 目的与判据表 → 被侧拓扑与关键配置表 → 数据集与预热表 → 结果三表（多档汇总 / TTFT 分位 / TPOT 与 E2E）。
4. **精度测试（Accuracy）**：`tsum` 结论（各基准均值 + 波动）→ `kpis`（各基准）→ 目的与判分表 → 环境配置表 → 数据规模表 → 逐轮成绩表（AIME×N 轮 + 均值 + 极差）→ 单轮基准表（MMLU/GSM8K/GPQA）→ 耗时分布表。
5. **（可选）问题与风险汇总**：`.issue`（bad=阻塞 / warn=风险）逐条：编号 / 现象 / 影响 / 证据 / 建议。
**footer**：`本报告不含任何访问密钥 · 数据来源：<来源> · 测试时间 <YYYY-MM-DD HH:MM:SS>`。

## 智能体能力基准报告（无功能/性能测试时）
当被测对象是 agent 跑基准（Terminal-Bench 等），本次没有功能用例、没有 TTFT/TPOT、也可能没有预设通过阈值时，**不要硬造功能/性能两章**，按下面四章写：
1. **测试概述**：被测服务信息（部署信息由服务方负责时，容器镜像/部署形态写「不适用」）、**测试端环境**（机器规格、测试框架版本、Docker、agent 版本）、调用示例、**测试端启动脚本与作业配置原文**、测试命令汇总。
2. **测试方法与判定口径**：基准与题库版本、每轮轮数/并发/agent、采样参数、单次调用超时、单题时限、判分方式、重试策略、**轮次划分方法**（按 job.log 首次出现顺序）、两种通过率分母写法。
3. **测试结果**：`tsum` 总账（总运行数 = 通过 + 0 分 + 无法运行）→ `kpis`（逐轮通过数、至少通过一轮、两轮都通过、无法运行数）→ 逐轮成绩表 → **两轮结果一致性表**（两轮都过/只第 1 轮/只第 2 轮/两轮都未过/两轮都无法运行 + 题目名单）→ 0 分构成 → 耗时表（平均/中位/最长用时分、平均/最多步数、墙钟耗时）→ **逐题得分表**（每题一行，两轮各一格 + 汇总，用四值 badge）→ 与此前运行的可比性说明（设置不同就明说仅供参照）。
4. **问题与风险汇总**：环境限制（GPU/技能）→ 无法覆盖的题目数、上下文上限、两轮不一致、框架异常分类错误、重试放大耗时；每条给现象/影响/证据/建议。
- **未设通过阈值时**：用 `docref` 写“未预先设定通过阈值，本报告如实陈述结果”，不要编一个总体结论 badge。
- 生成器把每个数字先算进一个 numbers JSON（逐轮/合计/分组/耗时/重试/历史对照），评审的数据准确性维度直接用它和原始导出对账。
- **否定性结论（“接口报错 0 次”“未出现 X”）必须来自测试结束后对全部运行日志的完整检索**，检索脚本与输出保存为证据文件，报告写明检索方法和实际计数；运行中的进度检查只统计当时在跑的容器、查看时点有间隔，据它写“0 次”会在评审复核时被推翻。检索口径按 `terminal-bench-harbor-eval` 技能“Classifying failures”一节的规则（按 `litellm.<异常类>` 行计数，不按裸关键字）。
- **状态用词与口径先定义、全篇只用定义过的词**：§2 给出状态词典（通过 / 不通过 / 不涉及）与两种通过率的分母（全部题次 / 可运行题次），指标卡、表头、结论框里的每个百分比都带分母说明；二元判分的报告不要出现“及格线”“及格”这类报告自己否定的词。证据文本若取自导出数据的分类名，先把分类名映射到报告的用词（导出里的 `0 分（未达到及格线）` 直接带进证据就被评审判为前后矛盾）。
- 因环境限制无法运行的题标 `不涉及`，不标 `不支持`（后者指被测接口能力未部署）；两轮一致性表的“情况”列和逐题表的“汇总”列是分类标签，用 `.tag`，不要借用四值 badge。
- 标题区或 §1 写明测试范围（本次只做了哪类测试、哪些没做）和受环境限制未运行的题数；§4 结论句对“分数有效性”的表述要与各问题项一致（哪些 0 分反映非模型原因、在哪些口径下被计入）。
- 结果章除得分外还要有**模型调用层面的异常**一节（按运行列出：异常类型、日志行数、该次运行结果；超时重试行数；等待超过 60 分钟的步骤及两种可能原因），并在 §4 立一条对应的问题项（现象/影响/建议）。
- 每张结果表和每个问题项下都放默认折叠的证据（逐题明细：步数、用时、异常类型；被重试运行及各次异常类型；日志摘录）；证据里的运行目录写成“题目名 / 运行 编号”，不要把 `<题目>__<编号>` 整串写出——题目名含 `sk-scor` 一类片段时拼接后超过 20 字符，会被静态评审的密钥规则误判为 blocker。
- 打印可用是硬要求：模板的 `@media print` 只去掉了阴影，深底浅字的 `header.hero`、`pre.code`、`pre.evidence` 打印时不带背景色就不可读。生成器在模板 CSS 上追加打印覆盖（`header.hero`、`pre.code, pre.evidence` 改浅底深字、`@page{margin:14mm}`、`th{white-space:normal}`、表格字号缩小），并确认 `@page` 已写入输出。
- `scripts/review_report.py` 的「证据折叠覆盖偏低」warn 在“状态 badge 来自逐题得分表”的报告里是误报（它把表格里的 badge 当成了用例数），在交付说明里列为已知非阻塞项即可。
- 修改后的复审只派上轮判 fail 的维度，goal 里列出上轮每条发现让子代理逐条判“已解决/未解决”，并要求核对本轮新增内容的数字；复审与修改在同一回合完成，子代理结果回来后先对照当前文件再改。

## 关键写法

### 功能用例表
表头：`编号 | 用例(含“期望：…”小字) | 实测结果(含折叠证据) | 状态 | 耗时`。
```html
<tr><td class="mono">1.1</td>
 <td>平台对外提供 POST /v1/chat/completions<div class="mono" style="color:#667085;font-size:11.4px">期望：可正常受理，响应 model 为上游 ID</div></td>
 <td>HTTP 200，model=<served-model>；choices/usage 正常。<details><summary>查看请求/响应证据</summary><pre class="evidence">[请求]
POST …/v1/chat/completions
Authorization: Bearer ***
{…}

[响应]
HTTP 200（1.20s）
{…}</pre></details></td>
 <td><span class="badge ok">通过</span></td><td class="mono">1.20s</td></tr>
```

### 状态词典（固定四种，全篇一致）
| 状态 | badge | 含义 |
|---|---|---|
| 通过 | `ok` | 符合预期 |
| 不通过 | `bad` | 与预期不符（缺陷） |
| 不支持 | `skip` | 接口/能力未部署或官方声明不支持 |
| 不涉及 | `warn` | 场景不适用，或题目因测试环境限制（无 GPU、agent 不支持技能）无法运行、没有分数 |

### 性能表
- 多档汇总：`并发 | Avg TTFT | Avg TPOT | Prefix 命中 | 输出吞吐 | 总吞吐 | 请求数 | 判定`（最优档整行加粗）。
- TTFT 分位：`并发 | min | p50 | p90 | p95 | p99 | max`（阈值相关列加粗）。
- **口径必标**：avg / p50 / p95 / p99；SLA 判据写清是**均值**还是 **P90**（如“avg TTFT ≤ 10s 且 avg TPOT ≤ 50ms，均值口径”）。

### 精度表
- 逐轮：`基准 | 第1…第N轮 | N轮均值 | 极差`；单轮：`基准 | 准确率 | 题量 | 说明`；耗时：`评测单元 | 耗时 | 占比 | 说明`。
- 采样参数写全：`temperature / top_p / max_tokens / stream / timeout / 是否注入 top_k 与 reasoning_effort`。

### 部署信息：镜像与启动配置（有则写，无则注明「不适用」）
把「怎么跑起来的」也写进概述，读者要能据此复现部署；没有对应信息就注明「不适用」，不要凭空编造。
- **容器镜像（如有）**：`image:tag` 或 `image@sha256:…`、镜像来源（仓库/构建方式）、大小。
- **服务启动配置（如有）**：**直接贴实际启动脚本原文**（如 `serve.sh` / `run_prefill.sh` / `launch*.sh`），保留注释与关键参数，不必另整理成参数表；脚本里的密钥/敏感路径一律打码。
```html
<!-- 镜像（如有） -->
<table><tbody>
  <tr><th style="width:130px">容器镜像</th><td class="mono">vllm-ascend:<tag></td></tr>
  <tr><th>镜像来源 / 大小</th><td>内部仓库 xxx；约 18 GB</td></tr>
</tbody></table>
<!-- 服务启动配置（如有）：直接贴启动脚本原文 -->
<pre class="code">#!/usr/bin/env bash
# 并行拓扑：P PP4×PCP8 / D DP4×TP8×DCP8
HCCL_IF_IP=<host-ip>
vllm serve /path/to/weights \
  --tensor-parallel-size 8 --max-model-len 140000 \
  --max-num-seqs 128 --port 8080
# …（其余按实际脚本原文，密钥打码为 ***）</pre>
```

### 测试命令（强制；汇总到概述或附录）
报告必须带上**实际执行的测试命令**，不是只给结论。推荐在概述后附一张「章节 → 核心命令」总览表，并在各测试章关键项给 `pre.code`（二选一或都用）：
- 汇总表：`章节/测试项 | 命令（可复跑）`；正文关键步骤再给 `pre.code` 命令块。
- 工具为源码编译、或用替代工具（如 Intel MLC 无 aarch64 版改用 STREAM/指针追踪）时，另加「附录：工具安装/编译命令」。
- 只写真实执行过的命令；命令与结果要能对上。功能命令取自用例证据里的真实端点；性能/精度命令须与正文参数表一致，若为按参数重建的命令需明确标注「按 §x 参数重建」。

## 证据与脱敏（强制）
- 每条用例的请求/响应放 `<details><summary>查看请求/响应证据</summary><pre class="evidence">…</pre></details>`（默认折叠，`white-space:pre-wrap` 自动换行）。
- **API Key / Bearer token 一律打码**：`Bearer ***` 或 `sk-****`。报告正文与 footer 均不得出现真实密钥。⚠️ 源报告“测试概述”表里放了明文 API KEY——反面教材，禁止照抄。
- 图片/视频等 Base64 大字段折叠为占位：`[IMAGE base64 已省略 N bytes]`；超长响应只留关键字段（choices/usage/finish_reason）并注明截断。

## 生成流程
1. **先收集再写**：功能用例结果、perf、accuracy 的原始 JSON，以及**部署信息（镜像/启动配置）与实际执行的测试命令** → 有则一并收集；数值用脚本算通过/不通过/不支持/不涉及与各表数值（禁止手抄/拍脑袋）。
2. 套 `templates/report_template.html`，把数据填进对应章节（占位符 `{{...}}`）。
3. 结论先行：每章开头先 `tsum` 一句话结论 + `kpis`，表格在后。
4. 过自检清单。
5. **生成后必过评审**（见下节「报告评审」）：先跑客观项脚本，再派子代理按维度评审，修到 blocker=0 才交付。

## 报告评审（生成后独立评审 · 子代理评审）

报告生成完**不是终点**。交付前必须过两道评审，**生成者不评自己**：

1. **客观项硬门禁（脚本，必跑先跑）**
   ```bash
   python scripts/review_report.py <报告.html> --json review_static.json
   ```
   查明文密钥/token、残留 `{{占位符}}`、外部 CSS/JS/图片、`<style>`/CSS 选择器整段重复、文件体积膨胀、badge 四值、命令块、`<details>` 证据折叠、footer 三要素。**exit=1（有 blocker）先修再往下。**

2. **子代理独立评审（判断项，多维并行）**
   用 `delegate_task` 派**全新子代理**（无生成上下文），按维度评审并只回结构化发现：
   - **A 数据准确性**：报告数字 vs 原始 results 逐一核对（有原始 JSON 必做，要求给重算命令+stdout）。
   - **B 口径与一致性**：avg/p50/p90/p95/p99 标注、SLA 均值/P90 口径、单位、tsum/KPI 与表格一致、最优档加粗、跨章自洽。
   - **C 结构与交付形态**：章节顺序、每章 tsum+kpis、用例编号对齐官方章节、四值 badge、证据折叠、打印；**概述含部署信息（有镜像给 tag/digest、有启动配置直接贴启动脚本原文，无则注明不适用）与测试命令汇总**。
   - **D 官方文档忠实度**：docq 引文是否忠实原文（给了文档才做）。

   每个子代理的 `goal/context` 要给**报告绝对路径 + 原始结果路径 + 本技能 `references/review-checklist.md` 路径**，`output_schema` 见该参考第二节。多个 task 同一轮并行发起。
   **宣布评审与发起 `delegate_task` 必须同一回合完成**——不要只在正文写「正在派子代理评审」而不发调用；用户会核对实际状态。

3. **汇总→修→复审**：父代理合并脚本+子代理发现，去重定级（blocker>major>minor），**自己复跑关键命令验证，不轻信子代理自报；评审期间若重新生成过报告，子代理读到的可能是修复前的旧快照，先对照当前文件确认问题是否仍存在再改**；修 blocker+major 后**只复评上轮 blocker/major**，最多 2 轮。留痕 `<报告同目录>/review_findings.json`。实际批量修复已有 HTML 的配方与坑（打码/CSS 去臃肿/定向替换/体积辨析）见 `references/report-repair.md`。
4. **门禁**：blocker=0（且 major=0 或经用户确认）才交付；已知 minor/warn 在交付说明列出。

> 完整判据、发现 schema、delegate_task 调用模板、复审策略见 `references/review-checklist.md`。高风险报告可再用 `claude-code`/`codex` 技能跨模型复审。

## 自检清单
- [ ] **已过评审门禁**：`scripts/review_report.py` exit=0；子代理各维度无 blocker/major；`review_findings.json` 已留痕。
- [ ] 单文件、无外部依赖，双击可开、可打印。
- [ ] CSS 只有一份（无重复样式块）。
- [ ] 无任何真实密钥/token（全部打码）。
- [ ] 状态四值统一，badge 配色对应。
- [ ] 每章有 tsum 结论 + kpis；性能/精度数值与原始结果一致（脚本统计）。
- [ ] 口径标注齐全（avg/p50/p95/p99；SLA 均值还是 P90）。
- [ ] 用例编号与“官方文档章节”对齐，docq 引原文。
- [ ] footer 含数据来源 + 测试时间 + 无密钥声明。
- [ ] 证据折叠、长文本换行不溢出。
- [ ] **部署信息（有则写）**：有镜像给出 `image:tag`/`@digest`+来源；有启动配置**直接贴启动脚本原文**（`pre.code`，密钥打码）；无则注明「不适用」。
- [ ] **测试命令已汇总**：「章节→核心命令」总览表或各章 `pre.code`，命令与结果对得上。

## 文件
- `templates/report_template.html` — 可复用骨架（干净去重的完整 CSS + 各组件示例 + `{{占位符}}`）。
- `references/report-structure.md` — 逐章字段表、组件 HTML 片段速查、各类测试章节的必填字段。
- `references/report-authoring-gotchas.md` — **实战坑与用户偏好速查**：服务启动配置直接贴启动脚本原文（不做配置项表）；内嵌脚本里的 `{{...}}` 需 HTML 转义，否则被评审判为占位符 blocker；数值先从 results 脚本计算再填模板。
- `references/review-checklist.md` — **报告评审规范**：客观项/判断项分解、4 维评审表、发现 schema、delegate_task 调用模板、汇总去重定级、复审与交付门禁。
- `references/report-repair.md` — **按评审意见修复已有报告**：批量打码/折叠 base64/CSS 去臃肿/定向文本修正/补章节的命令配方与坑（同一字符串多处含义不同、内联标签、体积≠膨胀）。
- `scripts/review_report.py` — **客观项静态评审器**：密钥/占位符/外链/样式重复/体积/结构/badge/命令/证据/footer 硬门禁，`--json` 输出、blocker 时 exit=1。
