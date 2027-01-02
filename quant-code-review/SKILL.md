---
name: quant-code-review
description: 量化交易代码专业审查，关注回测准确性、风控安全、性能优化和防过拟合
keywords: [quant, trading, code-review, backtest, risk, performance]
category: quant-trading
version: 1.0.0
---

# 量化交易代码审查 (Quant Code Review)

## 何时使用

- 审查新的交易策略代码
- 检查回测引擎的准确性
- 验证风控系统的完整性
- 优化策略性能
- 防止过拟合和数据泄露

## 审查清单

### 1. 回测准确性 (Backtest Accuracy)

#### ✅ 必须检查

- **时间对齐**: 确保所有数据使用相同时区（美东时间）
- **前视偏差**: 不能使用未来数据（严格的时间戳检查）
- **幸存者偏差**: 使用历史成分股，不能只用当前存活的股票
- **交易成本**: 必须包含滑点、手续费、市场冲击
- **流动性**: 检查是否考虑了成交量限制

```python
# ❌ 错误：使用了未来数据
df['signal'] = df['close'].shift(-1) > df['close']  # 前视偏差！

# ✅ 正确：只使用历史数据
df['signal'] = df['close'].shift(1) > df['close'].shift(2)

# ❌ 错误：没有交易成本
pnl = (exit_price - entry_price) * position_size

# ✅ 正确：包含完整成本
slippage = 0.02  # 2 ticks
commission = 2.50  # per contract
pnl = (exit_price - entry_price - slippage) * position_size - commission * 2
```

### 2. 风控安全 (Risk Management)

#### ✅ 必须检查

- **单笔风险**: 每笔交易风险 ≤ 2% 账户
- **日内风险**: 每日最大亏损 ≤ 5% 账户
- **回撤控制**: 三色系统（蓝 <10%、黄 10-15%、红 ≥15%）
- **仓位限制**: 最大仓位不超过账户的 50%
- **止损逻辑**: 每笔交易必须有止损

```python
# ❌ 错误：没有风控
def enter_trade(price, size):
    return execute_order(price, size)

# ✅ 正确：完整风控
def enter_trade(price, size, stop_loss, account_size):
    # 单笔风险检查
    risk_per_trade = abs(price - stop_loss) * size * point_value
    max_risk = account_size * 0.02
    
    if risk_per_trade > max_risk:
        size = max_risk / (abs(price - stop_loss) * point_value)
    
    # 回撤检查
    current_drawdown = calculate_drawdown(account_size)
    if current_drawdown >= 0.15:  # 红色区域
        return None  # 停止交易
    elif current_drawdown >= 0.10:  # 黄色区域
        size *= 0.5  # 仓位减半
    
    return execute_order(price, size, stop_loss)
```

### 3. 性能优化 (Performance)

#### ✅ 必须检查

- **向量化**: 使用 NumPy/Pandas 向量化而非循环
- **缓存**: 重复计算使用 `@lru_cache`
- **批处理**: 大数据集分批处理
- **内存管理**: 及时释放不需要的数据

```python
# ❌ 错误：使用循环（慢）
signals = []
for i in range(len(df)):
    if df['close'].iloc[i] > df['sma'].iloc[i]:
        signals.append(1)
    else:
        signals.append(0)

# ✅ 正确：向量化（快 100 倍）
signals = (df['close'] > df['sma']).astype(int)

# ❌ 错误：重复计算
def calculate_indicator(data):
    return expensive_calculation(data)

# ✅ 正确：使用缓存
from functools import lru_cache

@lru_cache(maxsize=128)
def calculate_indicator(data_hash):
    return expensive_calculation(data)
```

### 4. 防过拟合 (Overfitting Prevention)

#### ✅ 必须检查

- **参数数量**: 策略参数 ≤ 3 个
- **样本外验证**: 必须有独立的测试集
- **前向走步**: 使用滚动窗口验证
- **简单性原则**: 逻辑越简单越好

```python
# ❌ 错误：参数过多（过拟合风险）
def strategy(
    sma_period=20,
    ema_period=12,
    rsi_period=14,
    rsi_overbought=70,
    rsi_oversold=30,
    atr_multiplier=2.0,
    volume_threshold=1000000,
    # ... 还有 10 个参数
):
    pass

# ✅ 正确：参数精简
def strategy(
    ib_high: float,
    ib_low: float,
    retracement_pct: float = 0.25  # 只有 1 个可调参数
):
    """IB 狙击雷达策略 - 极简设计"""
    ib_range = ib_high - ib_low
    entry = ib_high - (ib_range * retracement_pct)
    stop = ib_low
    return entry, stop
```

### 5. 代码质量 (Code Quality)

#### ✅ 必须检查

- **类型提示**: 所有函数参数和返回值
- **文档字符串**: 每个函数都有清晰的文档
- **单元测试**: 覆盖率 ≥ 80%
- **错误处理**: 优雅处理异常情况

```python
# ❌ 错误：无类型提示，无文档
def calc(h, l, p=0.25):
    r = h - l
    return h - r * p, l + r * p

# ✅ 正确：完整类型提示和文档
def calculate_orb_entry(
    ib_high: float,
    ib_low: float,
    retracement_pct: float = 0.25
) -> tuple[float, float]:
    """
    计算 ORB 入场点位。
    
    Args:
        ib_high: 初始区间高点
        ib_low: 初始区间低点
        retracement_pct: 回撤百分比（默认 25%）
    
    Returns:
        (long_entry, short_entry): 多头和空头入场点
    
    Raises:
        ValueError: 如果 ib_high <= ib_low
    
    Example:
        >>> calculate_orb_entry(5600.0, 5580.0, 0.25)
        (5595.0, 5585.0)
    """
    if ib_high <= ib_low:
        raise ValueError("ib_high must be greater than ib_low")
    
    ib_range = ib_high - ib_low
    long_entry = ib_high - (ib_range * retracement_pct)
    short_entry = ib_low + (ib_range * retracement_pct)
    
    return long_entry, short_entry
```

## 审查流程

### Step 1: 快速扫描
1. 检查是否有明显的前视偏差
2. 确认风控代码存在
3. 查看参数数量（≤3 个）

### Step 2: 深度审查
1. 逐行检查时间戳使用
2. 验证风控逻辑完整性
3. 检查性能瓶颈
4. 确认测试覆盖率

### Step 3: 回测验证
1. 运行完整回测
2. 检查样本外表现
3. 对比训练集/测试集差异
4. 验证夏普比率和最大回撤

### Step 4: 提供反馈
```markdown
## 代码审查报告

### ✅ 通过项
- 无前视偏差
- 风控逻辑完整
- 代码风格良好

### ⚠️ 需要改进
1. **性能问题**: 第 45 行使用了循环，建议向量化
2. **风控缺失**: 缺少日内最大亏损检查
3. **测试不足**: 测试覆盖率仅 65%，建议提升到 80%

### ❌ 必须修复
1. **前视偏差**: 第 78 行使用了 `shift(-1)`，这是严重错误
2. **缺少止损**: 入场逻辑没有对应的止损设置

### 📊 回测结果
- 训练集胜率: 75%
- 测试集胜率: 68% ✅（差异 <10%，可接受）
- 夏普比率: 1.52
- 最大回撤: 12.3%

### 建议
1. 修复前视偏差后重新回测
2. 添加止损逻辑
3. 提升测试覆盖率
```

## 常见错误模式

### 1. 前视偏差（Look-Ahead Bias）
```python
# ❌ 使用当天收盘价生成当天信号
df['signal'] = df['close'] > df['open']

# ✅ 使用前一天数据生成今天信号
df['signal'] = df['close'].shift(1) > df['open'].shift(1)
```

### 2. 数据泄露（Data Leakage）
```python
# ❌ 在整个数据集上计算统计量
mean = df['returns'].mean()
df['normalized'] = df['returns'] / mean

# ✅ 使用滚动窗口
df['normalized'] = df['returns'] / df['returns'].rolling(20).mean()
```

### 3. 缺少交易成本
```python
# ❌ 理想化的 PnL
pnl = (exit - entry) * size

# ✅ 真实的 PnL
slippage = 0.02
commission = 2.50
pnl = (exit - entry - slippage) * size - commission * 2
```

## 相关 Skills

- **tdd**: 测试驱动开发
- **debugger**: 系统化调试
- **python-pro**: Python 性能优化
- **risk-manager**: 风险管理系统

## 参考文档

- `docs/trading-strategies/edgeful-optimizer-insights.md` - 防过拟合指南
- `docs/system/QUICK_REFERENCE.md` - 风控铁律
- `CLAUDE.md` - 项目规则

---

**版本**: 1.0.0  
**最后更新**: 2026-05-30  
**维护者**: okuninushi
