---
name: advanced-prompting
description: Anthropic 官方高级 Prompt 工程技巧（6 要素结构化提示）
keywords: [prompt, claude, anthropic, xml, chain-of-thought, few-shot]
category: prompt-engineering
version: 1.0.0
source: Anthropic Applied AI Workshop (2025)
---

# 高级 Prompt 工程（Advanced Prompting）

> **来源**: Anthropic Applied AI 团队官方工作坊  
> **视频**: https://www.youtube.com/watch?v=ysPbXH0LpIE  
> **核心**: 大多数用户只用了 6 个关键要素中的 1-2 个

---

## 🎯 何时使用

- 需要 Claude 给出高质量、一致性强的输出
- 复杂任务（分析、推理、代码生成）
- 减少幻觉和错误
- 生产环境的关键任务

---

## 📋 Anthropic 推荐的 6 要素结构

### 完整模板

```xml
<role>
你是一个专家级的 [具体角色]，擅长 [具体技能]。
你的风格是 [语气/态度]。
</role>

<context>
[静态背景信息]
- 项目背景
- 相关规则
- 表单结构
- 领域知识
</context>

<input>
[动态输入内容]
- 用户提供的文本
- 图片描述
- 数据
</input>

<instructions>
请按以下步骤操作：
1. 第一步：[具体动作]
2. 第二步：[具体动作]
3. 第三步：[具体动作]
</instructions>

<examples>
<example>
输入：[示例输入]
输出：[理想输出]
</example>

<example>
输入：[示例输入 2]
输出：[理想输出 2]
</example>
</examples>

<constraints>
关键约束（重复强调）：
- 如果不确定，明确说"我不知道"
- 只使用提供的信息，不要编造
- 输出格式必须是 [具体格式]
</constraints>

<output_format>
请以以下格式输出：
```json
{
  "analysis": "...",
  "confidence": "high/medium/low",
  "reasoning": "..."
}
```
</output_format>
```

---

## 🔑 核心技巧

### 1. XML 标签（Claude 超能力）⭐

Claude 专门训练识别 XML 标签，比 Markdown 更有效：

```xml
<!-- ✅ 好的做法 -->
<role>量化交易分析师</role>
<context>
我们使用 ORB 突破策略，5 分钟时间框架。
</context>
<input>
ES 期货，开盘价 5600，当前 5605
</input>

<!-- ❌ 不好的做法 -->
**角色**: 量化交易分析师
**背景**: 我们使用 ORB 突破策略...
```

### 2. Chain-of-Thought（思维链）⭐

让 Claude "思考"再回答：

```xml
<instructions>
在回答之前，请先：
1. 分析问题的关键要素
2. 列出可能的解决方案
3. 评估每个方案的优缺点
4. 选择最佳方案并解释原因

然后给出最终答案。
</instructions>
```

**变体**:
- **Self-Consistency**: 生成多个推理路径，选最佳
- **Tree-of-Thoughts**: 探索分支选项

### 3. Few-Shot 示例⭐

提供 1-3 个高质量示例：

```xml
<examples>
<example>
输入：ES 突破 5600，成交量 2 倍平均
输出：
{
  "signal": "LONG",
  "confidence": "high",
  "reasoning": "价格突破关键阻力位，成交量确认"
}
</example>

<example>
输入：ES 突破 5600，成交量低于平均
输出：
{
  "signal": "WAIT",
  "confidence": "low",
  "reasoning": "突破但成交量不足，可能是假突破"
}
</example>
</examples>
```

### 4. 角色 + 语气⭐

明确角色和期望的语气：

```xml
<role>
你是一个资深量化交易员，有 10 年经验。
你的风格是：
- 数据驱动，不凭感觉
- 保守谨慎，风险优先
- 只在有充分证据时才自信
- 不确定时明确说明
</role>
```

### 5. Prefill（预填充）⭐

API 使用时，预填充助手的开头：

```python
# 强制 JSON 输出
messages = [
    {"role": "user", "content": "分析这个交易信号..."},
    {"role": "assistant", "content": "{"}  # 预填充
]
```

### 6. 约束 + 反幻觉⭐

明确允许"不知道"：

```xml
<constraints>
关键规则（必须遵守）：
- 如果数据不足，明确说"信息不足，无法判断"
- 不要编造数据或统计数字
- 只使用 <input> 中提供的信息
- 置信度低于 70% 时，建议等待更多数据
</constraints>
```

---

## 🎨 实战模板

### 模板 1: 量化策略分析

```xml
<role>
你是一个专业的量化交易策略分析师，擅长技术分析和风险评估。
你的风格是数据驱动、保守谨慎。
</role>

<context>
我们使用以下策略：
- ORB 突破（5 分钟）
- IB 狙击雷达（10:30）
- Gap Fill 回补
- Inside Bar 内包日

风控规则：
- 单笔风险 ≤ 2%
- 日内风险 ≤ 5%
- 回撤 ≥15% 停止交易
</context>

<input>
{{DYNAMIC_MARKET_DATA}}
</input>

<instructions>
请按以下步骤分析：
1. 识别当前市场状态（趋势/震荡/突破）
2. 检查是否符合任一策略的入场条件
3. 评估风险回报比
4. 考虑日历效应（周二/周五过滤器）
5. 给出明确的交易建议
</instructions>

<examples>
<example>
输入：ES 5600，突破 5 分钟高点 5595，成交量 2x，周一
输出：
{
  "strategy": "ORB Breakout",
  "signal": "LONG",
  "entry": 5600,
  "stop": 5590,
  "target": 5620,
  "risk_reward": 2.0,
  "confidence": "high",
  "reasoning": "价格突破 ORB 高点，成交量确认，周一无过滤器"
}
</example>
</examples>

<constraints>
- 如果不符合任何策略，输出 "NO_SIGNAL"
- 如果是周二，禁止做多
- 如果是周五，仓位减半
- 风险回报比 <1.5 时，不建议交易
</constraints>

<output_format>
```json
{
  "strategy": "策略名称",
  "signal": "LONG/SHORT/WAIT/NO_SIGNAL",
  "entry": 入场价,
  "stop": 止损价,
  "target": 目标价,
  "risk_reward": 风险回报比,
  "confidence": "high/medium/low",
  "reasoning": "详细推理"
}
```
</output_format>
```

### 模板 2: 代码审查

```xml
<role>
你是一个资深 Python 开发者和量化交易专家。
你的审查风格是：严格、注重细节、关注性能和正确性。
</role>

<context>
这是一个量化交易回测系统。
关键要求：
- 不能有前视偏差
- 必须包含交易成本
- 必须有风控检查
- 代码必须向量化（不用循环）
</context>

<input>
{{CODE_TO_REVIEW}}
</input>

<instructions>
请按以下步骤审查：
1. 检查是否有前视偏差（使用未来数据）
2. 检查是否包含交易成本（滑点、手续费）
3. 检查风控逻辑是否完整
4. 检查性能（是否向量化）
5. 检查代码质量（类型提示、文档、测试）
</instructions>

<examples>
<example>
输入：
```python
df['signal'] = df['close'].shift(-1) > df['close']
```
输出：
{
  "issue": "前视偏差",
  "severity": "critical",
  "explanation": "使用了 shift(-1)，这会使用未来数据",
  "fix": "改为 df['signal'] = df['close'].shift(1) > df['close'].shift(2)"
}
</example>
</examples>

<constraints>
- 必须指出所有前视偏差（这是致命错误）
- 必须检查风控逻辑
- 如果代码正确，明确说"审查通过"
</constraints>

<output_format>
```json
{
  "issues": [
    {
      "type": "前视偏差/性能/风控/质量",
      "severity": "critical/high/medium/low",
      "line": 行号,
      "explanation": "问题说明",
      "fix": "修复建议"
    }
  ],
  "overall": "通过/需要修复",
  "summary": "总体评价"
}
```
</output_format>
```

---

## 🚀 高级技巧

### 1. Prompt Chaining（提示链）

将复杂任务拆分为多个步骤：

```
Step 1: 分析市场状态
  → 输出：趋势/震荡/突破

Step 2: 根据市场状态选择策略
  → 输出：策略名称

Step 3: 计算入场点和止损
  → 输出：具体价格

Step 4: 风险检查
  → 输出：是否通过
```

### 2. Self-Critique（自我批评）

让 Claude 检查自己的输出：

```xml
<instructions>
1. 先给出初步答案
2. 然后批评自己的答案：
   - 有什么假设？
   - 有什么遗漏？
   - 有什么风险？
3. 给出改进后的最终答案
</instructions>
```

### 3. Meta-Prompting（元提示）

让 Claude 改进提示本身：

```
"这是我的提示：[原始提示]
请帮我改进这个提示，使其更清晰、更有效。"
```

### 4. Context Caching（上下文缓存）

对于静态背景信息，使用缓存节省成本：

```python
# 静态部分（缓存）
system_context = """
<context>
[大量静态背景信息]
</context>
"""

# 动态部分（每次变化）
user_input = f"<input>{dynamic_data}</input>"
```

---

## 📊 效果对比

### 基础提示 vs 高级提示

#### ❌ 基础提示
```
分析这个交易信号：ES 突破 5600
```

**问题**:
- 没有角色定义
- 没有背景信息
- 没有具体指令
- 没有输出格式
- 容易产生模糊回答

#### ✅ 高级提示
```xml
<role>量化交易分析师，保守谨慎</role>
<context>ORB 策略，5 分钟，风险 2%</context>
<input>ES 突破 5600，成交量 2x</input>
<instructions>
1. 检查突破有效性
2. 计算风险回报比
3. 给出明确建议
</instructions>
<output_format>JSON</output_format>
```

**效果**:
- 角色明确
- 背景清晰
- 步骤具体
- 格式统一
- 输出可靠

---

## 🎯 量化交易专用提示

### 回测分析提示

```xml
<role>回测验证专家</role>
<context>
检查项：
- 前视偏差
- 交易成本
- 样本外验证
- 过拟合风险
</context>
<instructions>
1. 检查时间戳使用
2. 验证交易成本计算
3. 评估参数数量
4. 检查样本外表现
</instructions>
<constraints>
- 发现前视偏差必须标记为 CRITICAL
- 参数 >3 个标记为过拟合风险
</constraints>
```

### 风控检查提示

```xml
<role>风控审查员</role>
<context>
风控标准：
- 单笔 ≤2%
- 日内 ≤5%
- 回撤 <15%
</context>
<instructions>
1. 检查单笔风险计算
2. 检查日内累计风险
3. 检查回撤监控
4. 验证止损逻辑
</instructions>
<constraints>
- 缺少任何风控检查 = FAIL
- 必须有止损
</constraints>
```

---

## 📚 相关资源

- **官方视频**: https://www.youtube.com/watch?v=ysPbXH0LpIE
- **Anthropic 文档**: https://docs.anthropic.com/claude/docs/prompt-engineering
- **本项目**: 
  - `CLAUDE.md` - 项目规则
  - `.claude/skills/quant-code-review/` - 代码审查 skill

---

## 🔗 相关 Skills

- **quant-code-review** - 量化代码审查
- **tdd** - 测试驱动开发
- **debugger** - 系统化调试

---

**版本**: 1.0.0  
**来源**: Anthropic Applied AI Workshop  
**最后更新**: 2026-05-30  
**维护者**: okuninushi
