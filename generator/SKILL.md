# 用例生成器

分析或需求已经有了，这篇管怎么落成**可入库的用例条目**：普通步骤式（`test_case`）或 BDD（`test_case_bdd`），最后批量调用 `batch_create_test_cases_tool`。下面拆流程，现场可按项目裁剪。

---

## 工作流程

1. **收集信息**：用户故事、需求文档、分析器输出、接口定义、历史用例（如果有）
2. **拆分场景**：主流程、异常流程、边界值、状态转换、安全/性能关注点
3. **打标签**：设置优先级、用例类型、标签
4. **选模板**：普通步骤式用 `test_case`，验收测试用 `test_case_bdd`
5. **批量创建**：调用 `batch_create_test_cases_tool`
6. **自检**：用例是否独立、预期是否可判定、标签是否一致

---

## 场景拆分

测试场景至少覆盖这几个方面：

| 类型 | 说明 | 示例 |
|------|------|------|
| 主流程 | 正常操作路径 | 用户登录成功、下单成功 |
| 异常流程 | 错误处理和失败情况 | 网络超时、业务规则拒绝、数据冲突 |
| 边界值 | 字段极限值 | 字符串最大长度、金额精度、时区转换 |
| 状态转换 | 状态机合法/非法跳转 | 订单从待支付到已支付、已取消到已支付（非法） |
| 安全/性能 | 鉴权、审计、响应时间 | 未登录访问、并发下单、接口超时 |

**数据测试**每个字段都要考虑：空值、超长输入、特殊字符、格式错误、业务黑名单。

---

## 优先级

| 级别 | 什么时候用 | 示例 |
|------|-----------|------|
| critical | 核心业务断了，不能上线 | 支付失败、订单丢失、登录不了 |
| high | 重要功能受影响 | 搜索没结果、列表空白、上传失败 |
| medium | 能用但不方便 | 筛选不准、排序不对、提示不友好 |
| low | 界面细节 | 颜色不对、文案有误、图标错位 |

---

## 用例类型

`functional`（功能）· `regression`（回归）· `smoke_sanity`（冒烟）· `acceptance`（验收）· `performance`（性能）· `security`（安全）· `usability`（可用性）· `compatibility`（兼容性）· `destructive`（破坏性）· `other`（其他）

---

## 模板 A：标准步骤式（test_case）

适合大部分功能测试，步骤清晰，容易转成自动化脚本。

字段：`name`、`description`、`preconditions`、`test_steps`、`expected_results`、`priority`、`case_type`、`tags`

`test_steps` 是 JSON 数组，每项格式：`{"step": "做什么", "result": "预期结果"}`

```json
[
  {"step": "在库存页将 SKU-88 设为可售", "result": "商品状态变为可下单"},
  {"step": "同时提交两个下单请求", "result": "只有一个成功，另一个提示库存不足"}
]
```

**注意**：字段名必须是 `result`，不能用 `expected_result`。

---

## 模板 B：BDD 格式（test_case_bdd）

适合验收测试，用 Given-When-Then格式，产品和业务都能看懂。

额外字段：`template_type: "test_case_bdd"`、`feature`、`scenario`、`background`

```json
{
  "name": "采购入库后才允许足额出库",
  "template_type": "test_case_bdd",
  "feature": "进销存联动",
  "scenario": "先有入库可用量，销售出库扣减后不能再超额出库",
  "background": "Given 商品 SKU-Steel 已建档\nAnd 当前账面可用库存为 0",
  "test_steps": [
    {"step": "Given 采购单收货入库 100 件", "result": "可用库存变为 100"},
    {"step": "When 创建销售出库单 30 件并完成发运", "result": "可用库存扣减为 70，流水可关联该出库单"},
    {"step": "Then 再发起同一 SKU 出库 80 件", "result": "系统拒绝或提示可用库存不足"}
  ],
  "priority": "high",
  "case_type": "acceptance"
}
```

---

## 批量创建 API

```python
batch_create_test_cases_tool(
    project_identifier="PR-42",
    folder_id="folder-uuid",
    test_cases=[
        # 可以放多条 test_case 或 test_case_bdd
    ]
)
```

---

## 质量要求

1. **独立性**：用例之间不要互相依赖，必须依赖时在前置条件里写清楚
2. **预期具体**：别写"系统正常"这种模糊描述，写清界面反馈、接口状态码或业务状态
3. **优先级合理**：按影响范围和发生概率分级，别全标 critical
4. **标签统一**：模块名、测试类型、风险等级用固定词表，方便后续检索和统计
5. **步骤格式**：`test_steps` 每项是 `{"step", "result"}`，字段名必须是 `result`
6. **BDD 完整**：`test_case_bdd` 必须同时提供 `feature`、`scenario`、`background`，步骤保持 Given/When/Then 结构
7. **选对模板**：普通功能测试用 `test_case`，验收测试用 `test_case_bdd`

---

## 一键生成测试脚本

用例评审通过后，可自动生成测试脚本。

```bash
# 用内置模板
./generate.sh templates/api_smoke.md

# 用自己的 spec
./generate.sh my_spec.md
```

跑 `./generate.sh` 不传参数，会列出所有内置模板和用法。
