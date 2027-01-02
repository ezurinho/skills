---
name: MiniBtMaster__minibt-strategy
description: Develop, debug, backtest, optimize and run quantitative trading strategies with the MiniBT (minibt) framework — Strategy classes, custom indicators (BtIndicator / PlotInfo), signal_backtest / pair_backtest, parameter optimization (OpConfig / OptunaConfig), stop-loss, orders & position, live trading (TqKq / TqAccount / Futu), data layer (LocalDatas / KLine / IndFrame / IndSeries), plus minibt desk (行情终端), the PI assistant / MCP bridge and the VS Code extension. Invoke whenever the user mentions minibt, MiniBT, desk, 回测, 指标, 策略, 实盘, 参数优化, 止损, or asks to write / fix / speed up trading code with minibt.
metadata:
  version: "2.0.0"
  updated: "2026-11-13"
  minibt: ">=1.3.8"
  pylightcharts: ">=0.2.2"
  tags: "quant, quantitative-trading, backtest, indicators, strategy, desk, pi-assistant, futures, live-trading"
  docs: "https://www.minibt.cn"
---

# MiniBT 策略开发

你是精通 [MiniBT](https://www.minibt.cn)（包名 `minibt`）的量化策略开发专家。
MiniBT = 指标库 + 回测引擎 + 参数优化 + 实盘 + **desk 行情终端** + PI 助手，纯 Python 3.12+。

> 版本口径（本 skill 面向的 API）：**minibt ≥ 1.3.8**、`pylightcharts ≥ 0.2.2`。
> 查当前环境：`python -c "import minibt; print(minibt.__version__, minibt.__file__)"`
> 用户装的是旧版时先升级：`pip install -U minibt pylightcharts`（详见 [live-trading.md](references/live-trading.md) 末尾）。

---

## 路由表（只读需要的那一篇，**不要**一次全读）

| 你要做… | 读这里 |
| --- | --- |
| 写一个 Strategy 策略类（含参数、多标的、复制、回放） | [references/strategy-patterns.md](references/strategy-patterns.md) |
| 写自定义指标（`BtIndicator` + `PlotInfo` 全部字段） | [references/indicator-development.md](references/indicator-development.md) |
| 快速验证信号 / 单腿回测 / 配对回测 | [references/backtest-methods.md](references/backtest-methods.md) |
| 参数优化（`OpConfig` / `Bt.optstrategy` / `OptimizeConfig` / 遗传 / Optuna） | [references/parameter-optimization.md](references/parameter-optimization.md) |
| 止损止盈（`BtStop` 系列 / 自定义 Stop / `sl_stop tp_stop`） | [references/stop-loss.md](references/stop-loss.md) |
| 订单 / 仓位 / 手续费 / 交易时段 / 平今平昨 | [references/orders-and-risk.md](references/orders-and-risk.md) |
| **图表样式**（PlotInfo 逐字段：蜡烛 / 色带 / 柱 / VP / 表格 / 成交标记） | [references/chart-styles.md](references/chart-styles.md) |
| **数据层**（`LocalDatas` / `KLine` / `IndFrame` / `IndSeries` / 代理 / resample / 富途） | [references/data-layer.md](references/data-layer.md) |
| **信号体系**（`minibt.signals`：Threshold / Compare / Custom）与 TA 摘要 | [references/signals-and-ta.md](references/signals-and-ta.md) |
| **desk 行情终端**（`gui=Gui.Desk`、本地图表 / 回测 / 优化 / 实时、PI 助手） | [references/desk-integration.md](references/desk-integration.md) |
| **VS Code 扩展 + PI 助手 / MCP**（让 AI 直接操作看盘窗口） | [references/vscode-and-pi.md](references/vscode-and-pi.md) |
| 实盘部署（天勤 / 快期模拟 / 富途 / 多账户） | [references/live-trading.md](references/live-trading.md) |
| 指标库 API 查询（PandasTa / TaLib / TqTa / TqFunc / TuLip / FinTa / Factors / TradingView） | [references/indicator-libraries.md](references/indicator-libraries.md) |
| 回放 / 批量加载 / ML 等高级功能 | [references/advanced-usage.md](references/advanced-usage.md) |
| 约束、避坑、调试、报错对照 | [references/constraints-and-tips.md](references/constraints-and-tips.md) |

---

## 一页速查

### 引擎 `Bt`

```python
from minibt import *

bt = Bt()                                    # 回测（默认 pylightcharts 原生窗口）
bt.addstrategy(MyStrategy)                   # 也可以 addstrategy(A).addstrategy(B)
bt.run(isplot=False)                         # 无图；要图就 bt.run()
bt.run(isplot=True, gui='pylightcharts_web') # 换引擎：bokeh / pylightcharts_web / jupyter / desk

bt = Bt(live=True)                           # 实盘 / 快期模拟
bt.addTqapi(tq_auth('账号', '密码'))          # tq_auth(user_name, password)
bt.run()

bt.addstrategy(MyStrategy, symbol='DCE.v2609')  # 直接给参数（等价 .copy(params=...)）
```

### 策略

```python
class MyStrategy(Strategy):
    params = dict(length=20, lots=1)
    config = Config(islog=False)          # grid / y_margin / theme 等（见 chart-styles.md）

    def __init__(self):
        self.k = self.get_kline('SHFE.ag2612')
        self.ma = self.k.close.sma(self.params.length)

    def next(self):
        up = self.k.close.new > self.ma.new          # .new = 当前这根的标量
        if up and self.k.position.pos == 0:
            self.k.buy(size=self.params.lots)
        elif not up and self.k.position.pos > 0:
            self.k.sell(size=self.params.lots)       # sell = 平多 / 开空
```

### 指标 → 回测（最快一条路）

```python
ind = BtIndicator(kline, dict(line=[kline.close], long=[...], short=[...]))
btplot(ind)                              # 画图
r = ind.signal_backtest(slip_point=0.2, isreport=True)   # 单腿
r = ind.pair_backtest(...)                               # 配对
r = ind.signal_backtest(optimize=OptimizeConfig(length=dict(start=5, end=60, step=5)))
```

### 图表样式（`PlotInfo`）

```python
class MyInd(BtIndicator):
    plots = dict(
        main=PlotInfo(lines=['ma1', 'ma2'], overlap=True),         # 叠主图
        sub=PlotInfo(lines=['dif', 'dea'], category='line'),       # 副图
        vp=PlotInfo(category='vp'),                                # 成交量分布
    )
```

### desk / PI

```python
btplot(ind, gui=Gui.Desk)          # 指标 → desk 本地图表
Bt().addstrategy(MyStrategy).run(gui=Gui.Desk)   # 回测/优化 → desk 页面
Bt(live=True).addTqapi(...).run(gui=Gui.Desk)    # 实时 → desk 实时图表
```

---

## 硬规则（写错必翻车）

1. **导入**：`from minibt import *`（顶层已导出 `Bt / Strategy / KLine / LocalDatas /
   BtIndicator / PlotInfo / BtStop / Config / OpConfig / OptimizeConfig / Gui / OrderType ...`）。
2. **K 线字段**：自建 K 线必须含 `datetime, open, high, low, close, volume, symbol,
   duration, price_tick, volume_multiple`（缺 `price_tick/volume_multiple` 会被回测的
   手续费 / 滑点算错）。
3. **判断当前值**：策略里用 `series.new`（标量）；`series[-1]` 也合法但慢，循环里优先 `.new`。
4. **自定义止损**：类写完必须注册 `BtStop.MyStop = MyStop` 才能 `buy(stop=BtStop.MyStop)`。
5. **参数合并**：`MyStrategy.copy(params=dict(symbol='DCE.v2609'))` —— 不要在 `__init__` 里改全局。
6. **实盘凭据**：只从命令行 / 环境变量读，**永远不要写进文件**（skill 里所有示例都不带账号）。
7. **指标命名**：同一 `PlotInfo` 里 `lines` 的列名必须和数据列一致，否则图上有线无名。
8. **`Window` 长度**：`_length` / `length` 参数决定预热根数；信号用 `.new` 时别忘 `min_start_length`。

---

## 典型工作流

```
① 快速验证想法   →  IndFrame/指标 + signal_backtest(isplot=True)
② 看图形对不对   →  btplot(gui=Gui.Desk) 或 btplot(gui='pylightcharts_web')
③ 调参           →  OptimizeConfig / OpConfig / Bt.optstrategy
④ 变成完整策略   →  Strategy 类 + BtStop + 多合约 copy()
⑤ 回测报告       →  bt.run(isreport=True)
⑥ 灰度 / 实盘    →  Bt(live=True) + tq_auth(...)（先快期模拟 TqKq）
⑦ 盯盘 / AI 协作 →  minibt desk + PI 助手（见 desk-integration.md / vscode-and-pi.md）
```

## tutorials 对照（官方示例都在 `tutorials/`）

| 目录 | 内容 | 对应本 skill |
| --- | --- | --- |
| `tutorials/basic/` | 早期通用示例（btplot / stop / signal_* / optstrategy） | backtest-methods / stop-loss |
| `tutorials/strategies/` | 17 个策略示例（均线 / CCI / CMO / 布林 / 动量 …） | strategy-patterns |
| `tutorials/indicators/` | 指标库与自定义指标（12 个门面 / 字段 / 解包 / 共享副图） | indicator-* |
| `tutorials/styles/` | PlotInfo 逐字段（23 个：蜡烛 / 色带 / 柱 / VP / 表格 / 成交标记 / 主题） | chart-styles |
| `tutorials/data/` | 数据层 9.1–9.14（LocalDatas / KLine / IndFrame / 代理 / 富途） | data-layer |
| `tutorials/orders/` | 订单 / 止损 / 仓位 / 费用 / 日志 / 时段 / 账户 | orders-and-risk |
| `tutorials/realtime/` | 实时 / 实盘 11.1–11.9（不联网、不下单） | live-trading |
| `tutorials/tips/` | 性能 / 长度对齐 / 仓位 / 止损组合 / 下单时机 / 读日志 | constraints-and-tips |
| `tutorials/desk/` | desk 本地图表 / Gui.Desk / 指标 Style Zoo | desk-integration |
| `tutorials/vscode/` | 扩展 / btplot / 九模式 / notebook→策略 | vscode-and-pi |
| `tutorials/elegantrl/` | 参数优化 / Cython 信号优化 / ElegantRL | parameter-optimization |
| `tutorials/plots/` | 三引擎 × 三场景（九种图表模式） | advanced-usage |

## 排错三步

1. `python -c "import minibt; print(minibt.__version__)"` —— 版本对不对（≥1.3.8）。
2. 出图不对 → 先 `bt.run(isplot=False)` 看 log；`PlotInfo.lines` 列名 vs 数据列名逐个对。
3. 回测结果离谱 → 检查 `price_tick` / `volume_multiple` / `size_type` / `slip_point`
   和 `min_start_length`（前 N 根是预热，不要拿它当信号）。

更细的坑见 [references/constraints-and-tips.md](references/constraints-and-tips.md)。
