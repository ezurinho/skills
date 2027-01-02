---
name: llm-serving-perf
description: "摸高/压测/性能测试/最大并发/TTFT/TPOT/SLA 及 evalscope 取数成表出报告。"
version: 1.4.0
author: curator
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [llm, serving, perf, evalscope, sla, 摸高, aisbench, benchmark, extraction, report]
    related_skills: [ssh-remote, training-perf-verification]
triggers:
  - 摸高测试
  - 性能摸高
  - evalscope perf
  - sla-auto-tune
  - SLA 摸高
  - 压测 LLM 服务
  - peak concurrency search
  - sglang.benchmark.serving / generated-shared-prefix 压测（配合 references/sglang-benchmark-peak-search.md）
  - 生成压测数据集
  - 混长数据集生成（--input_len_spec，多输入长度按占比混合）
  - extract evalscope SLA results
  - check perf test progress
  - another session's test results
  - SLA auto-tune best concurrency
  - report throughput TTFT TPOT
  - 压测卡死
  - 单请求长时间不结束
  - evalscope hang
  - 性能测试
  - 性能数据汇总 / 性能报告
  - 两条压测命令结果差异对比 / 复现别人的压测命令（见 references/perf-test-caliber-discipline.md §4.6）
  - 按给定命令模板准备压测脚本、先不启动 / 等用户说开始（演练模式核对命令，见 references/run-execution.md §4）
  - 跨会话 perf 结果提取
  - 长稳测试 / soak test / 稳定性压测
  - 数千并发死循环长稳
  - 服务端会频繁崩溃的长稳 / 可靠性压测（客户端出错自动重启、不被服务端崩溃带停）
  - 清理压测数据集 / 磁盘占用
  - 单前缀大输入性能测试（固定前缀、95%/100% 缓存命中、128K 输入）
  - 新服务多场景固定并发测试（单前缀 vs 多前缀对比、预热规格与命令模板由用户给定，见 references/run-execution.md §4）
---

# LLM Serving 性能测试（跑测 + 取数核验成表）

对已部署的 LLM 推理服务（vLLM / MindIE / 昇腾 PD）做性能测试的**跑测**与**结果取数·核验·成表**。

> 数千并发 × 每轮请求数=并发×K × 死循环的长稳（soak）测试：evalscope 内存/超时默认值、数据集循环复用、
> 每轮 DB 体积与自动清理、轮内进度监控，见 `references/high-concurrency-longrun-soak-test.md`；
> 服务端会频繁崩溃时循环必须「出错继续 + 守护进程自动重启」且读超时取 300s（见该文件 §5）——循环里写「出错即停」会让服务端第一次崩溃就把压测带停。
> 按时间段出长稳报告（选轮、重算、与摸高并列时的口径说明）和向用户交付脚本包的做法，见该文件 §8。

> **🚩 开工红线速记（每次压测/取数前默念一遍，细节见下方「⚠ 口径铁律」）**：number=并发×4 ｜ warmup≥并发上界(=并发数) ｜ 单卡总吞吐÷总卡数、单卡输出吞吐÷D卡数(混部÷总卡数) ｜ 思考默认关(thinking:false)、项目要开再改、报容量用真实文本(非 random) ｜ 成功率必须 100% ｜ 边界并发取 min ｜ 最终数据全指标复测波动 <±5~10% ｜ 容量结论标注测试时间窗，隔时段/服务端变更后先跑衔接点再续测 ｜ 压测压垮服务端组件 → 立即停测汇报、等用户通知再续 ｜ 测试运行期间每 30 秒轮询一次并逐次向用户报一行进展（步骤/已完成数/连接数/错误数，用户要求实时掌握进展） ｜ 开测前核实 route-server 当前 P/D 列表与要求的拓扑一致、目标容器/引擎确实还在跑（docker ps + 进程参数；隔时段回来先重验，容器可能已被替换） ｜ 多机压测时暂停/状态查询必须逐台核对（每台客户端都查，别只查一台就报「已暂停」） ｜ 低并发反而比高并发慢几倍时，先跑 1~3 条单请求探测：单请求正常而并发吞吐腰斩 = 服务端并发能力状态波动，该把不与其它时段数据同图比较 ｜ 长跑前先 `skill_view` 本技能。

> **🚩 采集过 profiling 之后，压测前先重启引擎**：带 `--profiler-config` 启动的引擎即使已停止采集，持续负载下 `/health` 也会超时，route-server 随即摘除实例，约半数请求返回 503。动手前用进程参数确认 `--profiler-config` 计数为 0；重启后重做预热并对比吞吐。

**先判断走哪条：**

- **A. 跑测（执行）** —— 发起 evalscope perf / 摸高 / SLA 阶梯搜索 / 数据集生成 / 预热 / 长跑护栏：读 **`references/run-execution.md`**（完整流程：安装 → 数据集 → 预热 → 摸高 step-search → 护长跑 → 交付）+ `scripts/`。**正式命令一律以 run-execution §4 的「基准命令」为模板、按项目只改变量（固定并发与摸高共用；不清楚的参数问用户，不猜）。**
- **PD / 高并发摸高要点** —— route-server 的 `max-concurrent-requests` 假天花板、"只卡 TPOT" 的摸高退化、按并发目录回收全量指标(含吞吐)：读 **`references/pd-concurrency-tpot-and-metrics-harvest.md`**。
- **多前缀 / 指定缓存命中率（如 150 个前缀、90% 命中）+ P50 判据的摸高** —— 命中率靠数据集和预热保证：读 **`references/multi-prefix-cache-peak-search.md`**（各并发点必须用从未发送过的独立数据行，否则命中率虚高、TTFT 被低估）。
- **B. 取数 / 核验 / 成表** —— 已有 run，要定位、核验在跑状态、从原始 artifacts 重算指标、出标准表 / 多版本 Excel：读 **`references/extract-verify-report.md`**（完整规则与坑）+ `references/perf-report-workbook.md`、`references/evalscope-run-layout.md`。
- **C. 诊断卡死 / 单请求长时间不结束 / 大批中途断流** —— 压测停滞不动：读 **`references/hang-and-overload-diagnosis.md`**（只读分层定位 + 加读超时修复）。铁律：evalscope 默认无 `--read-timeout`（`--total-timeout` 默认 6h）→ 一条被吊住的请求能挂数小时；先隔 6~10s 两次采样 `/proc/<PID>/io` 确认零进展，`ss -tnp` 数 ESTABLISHED ≈ 卡住的请求数。

## 执行纪律（每个子任务开工前必做；长会话防漂移）

长期滚动会话（跨天、跨客户、上百到上千条消息）会在上下文压缩后丢掉开头加载的规则和你早先定下的约定，导致同一类错误反复复发。每开一个新子任务、以及 workspace/项目标记变化时，先做三件事再动手：

1. **重新锚定技能，别靠记忆跑**：重新 `skill_view` 本技能（及相关技能）一次。压缩后最容易漂移的机械口径（判据 avg/p95、吞吐/单卡分母、warmup=并发上界、请求数=并发×4、全指标复测）全部集中在下面「⚠ 口径铁律」，务必重读并逐条照做，别凭记忆。
2. **对账项目/工作区**：确认当前 workspace 与本次客户一致；中途切过项目的，先迁移残留（远端目录、服务器 tag/描述、脚本路径、本地交付物）到当前项目名，别沿用会话早期项目名。细则见 vllm-ascend-deploy 的 project/workspace identity 规则。
3. **改服务/拓扑前先对齐目标**：调启动参数（gmu、max-model-len、DP/TP、是否降级）前，先复述用户真正要优化的指标、列出候选方案、等用户点头；不要为某个中间指标（如“让 KV 填满”）擅自改参——利用率是诊断量不是目标，缩 KV 往往与吞吐目标相反。

## When to Use
- 摸高 / SLA / 最大并发 / TTFT / TPOT 测试（**跑**或**取数**）
- 生成定长 / 混长（`--input_len_spec` 多长度占比）、带 prefix（含嵌套前缀）的 GSM8K 压测数据集
- 压测非原生协议端点（`/v1/completions`、`/v1/responses`、Anthropic `/v1/messages`）——先各发 1 条探测是否实现（网关对未实现端点回 405/404；限流 429 即使 1 并发也间歇触发）
- 提取 / 核验某个 perf/SLA run 的结果、跨版本汇总 Excel
- **Don't use for**：模型能力精度评测（evalscope eval，另一流程）、训练吞吐核验（training-perf-verification skill）

## ⚠ 口径铁律（开工前逐条核对——这 9 条是历次翻车/被纠正最多的机械规则；与 reference 冲突时以本节 + references 为准）
1. **指标 / 卡数口径** → `references/metric-card-denominators.md`：单卡总吞吐=总吞吐÷**本次总卡数**；单卡输出吞吐=输出吞吐÷**本次 D 卡数（PD 分离）/ 总卡数（混部）**；总吞吐=端到端(输入+输出)；卡数按本次服务实际拓扑取，**不写死**。
2. **warmup = 并发上界**（`--warmup-num ≥ 并发上界`，steady-state）；warmup 太小 → 冷启动污染 p95、容量低估 2×。用 `curl /metrics` 请求计数差证明预热真跑（基准命令带 `--no-test-connection` 时 delta = warmup + number；不带则为 1 + probe + warmup + number）。
3. **请求数 number 默认 = 并发×4（本用户既定口径，最易忘）**：摸高每并发点 `--number = 并发×4`（4 个 wave；工具 `run_glm5_0604_hhc.sh` 的 `data_num=并发×4` 同此）。仅当客户**明确**要求「总量固定」（wave=total/conc）时才从客户口径并标注；**绝不用 number=并发×1**（只 1 wave，样本/稳态太短，p95/吞吐失真）。
4. **数据集 / 思考模式 / 端点 / 判据与交付一致**：报容量用真实文本（非 random）、**思考默认关（`thinking:false`；项目要求开时才改 true，并按开思考口径测）**、chat 与 completions 端点不混、每场景单独确认 p95/avg 与 TTFT/TPOT 限。
5. **边界并发重复 2~3 次取 min**；增量搜索从上轮达标值接着测，不从头重扫。
6. **输出 token 取 `usage.completion_tokens`**，不数 SSE chunk（chunk 会合并多 token，低估输出、高估 TPOT）。
7. **成功率红线**：任一运行成功率 <100% → 立即暂停并告知用户（附失败特征：网关超时/5xx/连接拒绝），不带病态结果继续扫并发。
8. **交付前复测可复现**：最终数据需同配置同口径复测 2~3 次；全指标（avg/p95 TTFT、avg/p95 TPOT、输出/总/单卡吞吐、接受率、最大达标并发）波动 <±5~10% 才算稳定，**不能只看 p95**；任一飘即判不稳，排查后再复测。
9. **测试完成必产出总结文档**（环境/模型/数据集/参数 + 每场景最大并发/延迟/吞吐/成功率），不能只口头说结论。
10. **长度口径 NK = N×1024 token**（100K=102400、128K=131072；输出 1K=1024）。按 1000 换算会被用户纠正并作废重来；生成数据集前先换算好 `--input_len`。
11. **数据行数按最坏情况留足**：行数 = Σ(各并发点请求数) + 细化点请求数 + 复测次数×最大达标点请求数（每个点都必须用从未发送过的行，行游标只增不减）。估少了驱动会在细化/复测阶段因行不足停住。补数据可用「把已有行的尾部（随机 token+后缀）接到另一条已预热的前缀后面」的重组法，长度与命中率不变且组合未发送过。
12. **命令带 `--tokenizer-path` + custom 数据集时，每次运行先在压测机逐条分词**（约 4.6 行/秒，3000 条约 11 分钟），这段时间连接数为 0 属正常；报进展时说明「准备中，尚未发送」。长稳等大请求量场景可去掉它并调大 `--max-prompt-length`（见 references/high-concurrency-longrun-soak-test.md §2）。
13. **进展汇报必须是「刚查到的」并写明查询时刻**：长稳等长任务一次可能跑数小时，回答前重新读一次当前状态，不能沿用上一次查询的快照（用户会看到已经是第 N 轮而汇报还停在前几轮）。每条进度更新只写一行面向用户的内容（时刻 + 轮次/完成量 + 是否异常），内部草稿不得混入对外消息；用户要求停止检测或不要动任务时，不再轮询、不做任何进程操作。长稳/大数据集可去掉 `--tokenizer-path`：输入 token、命中率、吞吐均取自服务端 usage，不受影响；但长度校验改按**字符数**，须同时调大 `--max-prompt-length`（默认 131072，10 万 token 的行约 41 万字符，否则全部行被跳过并报 Dataset is empty）。请求数超过数据行数时 evalscope 自动循环复用数据行（只对行数分词一次）；数据行整体驻留内存（约 0.4MB/行），行数要按压测机内存裁剪。数据复用会让命中率升到接近 100%（整行进缓存），交付前须让用户确认接受。

## 支持文件（合并索引）
**执行（A 段）**
- `references/run-execution.md` — 跑测执行全文（安装 / 数据集生成 / jsonl→prompts / 预热(hixl+prefix) / 摸高 step-search / 长跑护栏 / 交付；含执行类全部 Pitfalls）
- `references/peak-search-criteria-and-cache.md`、`references/evalscope-sla-peak.md` — 摸高判据、缓存命中要点、参数全表与实测脚本
- `references/fixed-prefix-large-input-runner.md` — 大输入固定前缀 100% 缓存的自定义异步压测器
- `references/multi-prefix-cache-peak-search.md` — **多前缀 / 指定缓存命中率的摸高**（如 100K 输入 / 90% 命中 / 150 前缀 / P50 判据）：精确切分数据集生成、每个并发点用独立数据行、预热/刷新行与测量行不相交、边界复测判读
- `references/accuracy-functional-testing.md` — 精度 / 功能测试（evalscope-sla-kit）
- `scripts/evalscope_step_search.py`、`scripts/sweep_guard.sh`、`scripts/jsonl_to_prompts.py`、`scripts/parse_sla_summary.py`、`scripts/setup_env.sh`
- `templates/sla_run.sh`；`assets/aisbench_pkg/`（完整 aisbench 测试包，2026-11-06 版：混长 `--input_len_spec` + 嵌套前缀，setup.sh 免 conda）

**取数/核验/成表（B 段）**
- `references/extract-verify-report.md` — 取数核验成表全文（定位 / live 核验 / 从 artifacts 重算 / 标准表 / p95 提取 / 精度分解 / 可复现性；含结果类全部 Pitfalls）
- `references/evalscope-run-layout.md` — output-dir / benchmark_data.db 结构、指标提取、精度分解
- `references/perf-report-workbook.md` — 多版本性能 Excel 交付（基础/摸高/精度/启动配置）
- `references/evalscope-source-patching.md`、`references/evalscope-install.md` — 原地改 evalscope / 指定版本安装
- `scripts/evalscope_md5_manifest.sh` — 跨机校验 evalscope 代码一致性

**共用口径**
- `references/metric-card-denominators.md` — **指标 / 卡数 / 吞吐口径唯一来源**（混部 vs PD 分离分母规则）
- `references/perf-test-caliber-discipline.md` — 七轴口径纪律（测前必读）
- `references/warmup-and-tool-logic.md` — aisbench vs evalscope warmup 机制、请求数语义、测前/测后确认清单
- `references/dataset-and-thinking-mode.md` — random vs GSM8K、思考模式、warmup 派发语义
