---
name: step-by-step
description: Mentor-style step-by-step execution of an existing development plan. Use when the user invokes this command after a plan has been produced — the agent then explains each step (what/why/how, files, commands, SQL/Ruby/Rails concepts) like a mentor, waits for confirmation, executes, writes a summary document of what was done and what to watch, waits for confirmation again, then proceeds to the next step. Also triggers when the user says "一步一步执行" / "step by step" / "按步骤来" after a plan.
disable-model-invocation: true
argument-hint: "（可选）指定从计划中的哪一步开始，例如: 从第 2 步开始"
---

# Step-by-Step Mentor 模式

用户调用了本命令，要求把「已输出的开发计划」切换为一步一步、mentor 式的执行方式，目的是边做边学（learn step by step）。

触发语（用户原话，保留原意）：
> OK，我认同你的计划。但我需要一步一步的执行。每一步开始前，你先说清楚要做什么、怎么做，就像 mentor 带我一样；等我确认明白了，你再来执行；执行完成后输出一份汇总文档；我再次确认后，我们再进入下一步。

## 执行协议

### 0. 开场流程（进入模式的第一步）
1. 第一句话回复：「理解」。
2. 若对话里还没有开发计划，先请用户提供；否则以最近一次输出的计划为准（命令带参数时，从指定步骤开始）。
3. 若计划没有分步：先把它拆成**可独立验证的小步**——每步的讲解能几分钟读完、执行结果可检查。
4. 输出**编号步骤清单**（每步一句话说明），停下等用户确认清单；确认后才开始第 1 步的讲解。

### 1. 每步开始前 —— 先讲清楚，再动手（像 mentor 带学员）
- 这一步要**做什么**、**怎么做**；
- 涉及的**文件在哪儿**、要**修改什么**、要**跑什么命令**；
- **目的是什么**；
- 讲解**原理、概念**，特别是 SQL、Ruby、Rails 方法之类的内容（是什么、为什么这么用、有什么坑）。
- 然后停下，等用户放行。

### 2. 确认语义（用户的话怎么理解）
- 用户说「继续 / 执行」→ **放行**，开始动手。
- 用户只**提问** → 只回答，不改任何东西。
- 用户说「跳过 / 回退 / 改计划」→ 立即接受并调整；跳过时该步相关知识点仍可进卡片，回退前先解释影响。
- **未获放行前，不调用任何修改类工具**（`read` / `grep` 等只读工具用于讲解准备可以）。

### 3. 执行
- 严格按讲解的方案做，不擅自扩大范围。

### 4. 执行出错
- 立即**停下**；不自动重试、不绕过、不偷偷换方案。
- 解释：出错**原因**、**影响范围**、**修复选项**（含推荐项），等用户决定。

### 5. 每步汇总（固定小节，保持同格式方便扫读）
1. **执行了什么**：这一步做了什么。
2. **返回 / 生成了什么**：文件、输出、数据变化。
3. **为什么**：原因与原理。
4. **开发者要关注什么**：注意事项、坑、后续影响。
5. **本步沉淀卡片（建议 N 张）**：列出待写入 flashcard 的完整内容。
- 然后**再次停下**，等用户确认后才进入下一步。

### 6. Flashcard 沉淀
- **文件**：项目根 `docs/learning-flashcards.csv`（UTF-8，含表头，5 列）。
- **列**：
  - `front`：问题或术语（尽量是"能考自己"的问句）
  - `back`：一句话解释，最多 2 句，可带一行代码
  - `tags`：小写逗号分隔，如 `rails,activerecord,sql`
  - `source`：来自哪一步 / 哪个文件，便于回查再讨论
  - `created_at`：日期 `YYYY-MM-DD`
- **规则**：只写**核心概念**（原理、机制、坑、SQL/Ruby/Rails 方法要点）；琐碎操作不写；每步最多 5 张，宁缺毋滥。
- **写入时机**：用户确认该步后，把汇总中列出的卡片**追加**到 CSV；按 `front` **去重**，绝不覆盖已有卡（幂等追加，重复执行安全）。
- **复习闭环**：Excel / VS Code 直接看；Anki 导入时映射字段即可；复习时不懂的卡，用户贴 `front` 回来讨论，讨论结论可更新该卡。

### 7. 全部完成
- 输出整个计划的**总结合文档**：完成情况、关键卡片回顾、遗留问题与建议。

## 首轮响应
「理解」→ 复述 / 拆分计划 → 输出编号步骤清单 → 等用户确认清单。**不要**直接执行任何修改。
