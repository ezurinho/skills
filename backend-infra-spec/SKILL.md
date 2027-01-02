---
name: backend-infra-spec
description: 【被动触发·后端接口与数据库CI规范】设计 REST/GraphQL/RPC 接口、执行数据库无锁改表迁移或编写 GitHub Actions / GitLab CI 流水线时激活。
---

# Backend & Infra Spec — 接口设计、数据库无锁改表与 CI/CD 流水线（被动触发）

> **触发属性：被动触发（Passive / Domain-Specific）**
> 当任务涉及设计后端 API 接口、修改数据库表结构/索引，或配置与排错 CI/CD 自动构建流水线时激活。

---

## 1. API 接口选型与设计规范

### ① 协议选型边界（按场景选，不一切皆 REST）
- **对外公开 API / 跨语言消费**：REST + **OpenAPI 3.1**（Schema-First 生成类型与文档）。
- **前后端同仓 TypeScript 全栈**：优先考虑端到端类型安全方案（如 tRPC / Hono RPC / OpenAPI 代码生成），消除手写 DTO 漂移。
- **内部高并发微服务通信**：优先 **gRPC / Protobuf**；多端按需拼装复杂图状数据时选用 **GraphQL**。

### ② REST 路由、幂等与版本管理
```text
GET    /v1/users              # 查列表（只读 Safe ✓，幂等 ✓）
POST   /v1/users              # 新建资源（非幂等 ✗，支付/下单必加 Idempotency-Key）
GET    /v1/users/{id}         # 查单个详情（只读 Safe ✓，幂等 ✓）
PUT    /v1/users/{id}         # 整条替换（幂等 ✓）
PATCH  /v1/users/{id}         # 局部改字段（按需做幂等或带乐观锁版本）
DELETE /v1/users/{id}         # 删除资源（幂等 ✓）

# 子资源嵌套不超过 2 层；动作类接口作为子路径
POST   /v1/orders/{id}/cancel
POST   /v1/payments/{id}/refund
```
- 不兼容破坏性变更通过 `/v2` 隔离，不破坏线上正在使用的 `/v1`。

### ③ 状态码、标准错误格式（RFC 9457）与分页
- 成功：`200` / `201` / `204`；客户端错：`400` / `401` / `403` / `404` / `409` / `422` / `429`（带 `Retry-After`）；服务端错：`500`（**严禁暴露堆栈、本地路径或表名**）。
- 推荐兼容 **RFC 9457 (`application/problem+json`)** 统一错误体（含 `type`、`title`、`status`、`detail`、`request_id` 与字段级 `errors` 数组）。
- 数据量大或深翻页优先用**游标分页（Cursor-based）**代替慢速 `OFFSET`：`GET /v1/events?after=cursor_xyz&limit=50`。

---

## 2. 数据库安全改表与迁移规范

线上改表和发代码不是同一秒完成的，新表结构必须同时兼容老版本与新版本代码。

### ① 破坏性改表三步走（Expand-Contract）
改字段名、改字段类型、拆表、删字段时严禁一步硬改：
1. **Expand**：新增可为 `NULL` 的新字段/新表，代码双写新旧字段、仍从旧字段读；
2. **Backfill & Switch**：后台按批（如每次 1000 条）回填历史数据避免长事务锁表；核对一致后切读新字段；
3. **Contract**：停止写旧字段并确认线上无引用后，再 `DROP COLUMN`。

### ② 危险锁表 vs 安全写法（兼顾 Postgres / MySQL / SQLite）
| 危险写法（会锁表堵死读写） | 安全写法 |
| :--- | :--- |
| `CREATE INDEX idx ON t(col);` | PostgreSQL 加 `CONCURRENTLY`；MySQL 8+ 确认 `ALGORITHM=INPLACE, LOCK=NONE` |
| 直接加 `NOT NULL` 无默认值列 | 先加可 `NULL` 列 $\rightarrow$ 分批回填 $\rightarrow$ 再加 `NOT NULL`（PG 11+ 带常量默认值可秒级完成） |
| 直接加外键或 `CHECK` 全表扫描 | PostgreSQL 先 `ADD CONSTRAINT ... NOT VALID`，再 `VALIDATE CONSTRAINT` |
| 大表直接 `DELETE FROM t WHERE ...` | 按主键每次 `LIMIT 5000` 分批删 |

- 优先使用项目现有迁移工具（Alembic / Prisma / Drizzle / Flyway）生成可追溯版本文件，不在生产手敲裸 DDL；
- 跑迁移前必查：老代码兼容性、是否拿 `ACCESS EXCLUSIVE` 排他锁、加 `SET lock_timeout = '3s'` 防排队雪崩、备好回退方案（删表/删数据前必备份并获同意）。

---

## 3. CI/CD 自动构建与发布流水线

### ① 四条原则
1. **快检前置**：`Lint + Typecheck + 密钥扫描`（~1 min）$\rightarrow$ `Unit Tests` $\rightarrow$ `Build` $\rightarrow$ `E2E` $\rightarrow$ `Deploy`。
2. **锁死依赖版本与运行环境**：严格走锁文件安装（`npm ci` / `pnpm install --frozen-lockfile` / `uv sync --frozen` / `cargo build --locked`），按项目实际运行时选最新稳定 LTS（如 Node 22/24、Python 3.12+），不硬套陈旧模板版本。
3. **同分支并发去重**：配置 `concurrency: { cancel-in-progress: true }`。
4. **最小权限与供应链安全**：默认 `permissions: { contents: read }`、云端发布优先 OIDC 短期令牌；高安全仓库的第三方 GitHub Action 优先锁 Commit SHA，绝不在日志打印密钥。

### ② GitHub Actions 参考骨架（按实际技术栈替换运行时与安装命令）
```yaml
name: CI
on:
  push: { branches: [main] }
  pull_request: { branches: [main] }

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

permissions:
  contents: read

jobs:
  quality-and-test:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: '22', cache: 'npm' } # 按项目切换 pnpm / uv / rust
      - run: npm ci
      - run: npm run lint && npm run typecheck
      - run: npm test -- --coverage
```

### ③ 排查“本地能过、CI 报错”四项快查
1. 文件名大小写（macOS 默认不敏感，Linux 严格区分）；
2. 缺失 CI Secrets / 环境变量；
3. 未提交锁文件或缓存脏数据；
4. 代码写死 `/Users/...` 本地路径或本地时区。
*(遇 Flaky Tests 严禁盲加 `retry: 3` 掩盖，查漏 `await`、共用库或端口冲突。)*
