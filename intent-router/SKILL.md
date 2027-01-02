# 意图路由（入口分发）

**什么时候用**：用户一句话进来，还没说清楚要用哪个技能包时，先用这份约定判断「大概该派哪条线」，避免全场瞎猜。

**它不干什么**：不负责写用例、跑脚本、修代码，只做「往哪送」。

---

## 1. 建议给下游的机器可读结果

对接自动化或编排时，可以用 JSON 表达结论（字段名和 `mapping.yaml` 里保持一致）：

```json
{
  "intent_tag": "api_automation",
  "default_skill": "api-skills/执行",
  "skill_paths": ["api-skills"],
  "notes": "用户要做接口方面的自动化，默认从执行模块进"
}
```

`intent_tag`、`default_skill`、`skill_paths` 的含义见仓库里的 `intent-router/mapping.yaml`，不要自己发明一套键名。

---

## 2. 用户常挂在嘴边的说法 → 往哪条技能线想

下面不是穷举，而是平时对接时**最常遇见的几类说法**，方便新人对上号：

| 用户大概在说什么 | 一般会落到 |
|------------------|------------|
| 写用例、铺场景、需求追溯到案例 | `testcase-skills`，多数情况默认先进 `generator` |
| 测试范围、迭代怎么排、上线前要卡什么 | `testcase-skills/planner` |
| 用例评审、质量把关、抽检 | `testcase-skills/reviewer` |
| 造数据、铺底数据、脚本准备数据 | `testcase-data-generator` |
| 接口、Swagger/OpenAPI、REST、HTTP 自动化 | `api-skills`，默认入口 `api-skills/执行` |
| 接口脚本挂了、跑红了想修 | `api-skills/自我修复` |
| 页面、浏览器、E2E、Playwright | `UI-skills`，默认入口 `UI-skills/执行` |
| 页面脚本失败、定位飘了要修 | `UI-skills/自我修复` |
| 记缺陷、缺陷统计、复盘材料 | `bug-reporter` |
| 进度、还剩多少事、当前在做什么 | `progress-reporter` |

听不清楚时，宁可多问一句「你是要改接口脚本还是改页面脚本？」，也不要硬猜。

---

## 3. 短语表（配置文件）

具体触发词写在 **`intent-router/mapping.yaml`** 里维护：

- **`revision`**：这份表的格式版本，改结构时顺手改一下，免得老工具读错。
- **`rules`**：每一条里有 **`phrases`**（用户可能说的词）、**`skill_paths`**（会牵涉到的技能目录）、**`default_skill`**（默认先打开哪一个）。
- **匹配顺序**：文件是从上往下扫的，**先命中先生效**，所以常用的说法放在前面。

节选示例：

```yaml
revision: 3
ordering: top_down_short_circuit
rules:
  - tag: api_automation
    phrases:
      - HTTP 契约
      - OpenAPI 导入
    skill_paths:
      - api-skills
    default_skill: api-skills/执行
```

---

## 4. 几种容易拧巴的情况

| 情况 | 怎么处理 |
|------|----------|
| 一句话里既有「页面」又有「接口」 | 看他动词落在谁身上（测页面流程还是测 HTTP）；仍说不清就问 |
| 说「失败了」但带了日志 | 先分清是要**修脚本**（自愈）还是**记缺陷** |
| 用户已经 @ 了某个技能 | 按用户的来，这边只做依赖是否齐的提醒 |

---

## 5. 和别的文档怎么配合

- 自然语言先进这里，再分到各业务 SKILL。  
- 这里**不要**替下游写具体测试步骤。

---

## 6. 维护时注意

加新业务能力时，优先往 **`phrases`** 里加说法，不要随便改已有技能目录名；**规则顺序**就是优先级，动之前想清楚谁先匹配。
