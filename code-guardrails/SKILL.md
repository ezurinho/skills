---
name: code-guardrails
description: 【主动必执·编码排错与安全质量门禁】复杂排错、TDD 重构、性能优化、安全审查、装包升级或规范提交时加载。含排错四步法、新版 API 单行探针、安全四红线与 Git 底线。
---

# Code Guardrails — 编码排错、性能与安全核心门禁

> **触发属性：主动必执（重场景加载）**
> 50 行以内简单修改直接遵循 `GEMINI.md`；凡遇复杂排错、模块重构、性能优化、安全审计、装包升级或批量提交时加载本规范。低频模板（代码审查报告、装包五问、文档/ADR 规范）按需读取 [`references/review-deps-docs.md`](./references/review-deps-docs.md)。

---

## 1. 排错四步法与新版 API 探针

**未复现问题、未查清根因（Root Cause）前，严禁凭感觉试错改代码。**

```text
1. 看现场 (Observe)     → 读完整报错第一行与项目调用栈最后一行，刚改过代码先跑 git diff
2. 提假设 (Hypothesize) → 明确“猜是 X 引起；若为真，在 Y 处应观测到 Z”
3. 做实验 (Isolate)     → 每次只动一个变量验证；没用先 Revert 再试下一假设
4. 修根因 (Verify)      → 修源头（严禁下游空 try/catch 吞错），顺带搜全项目同类错法一起修
```

- **交付前自检**：确认原报错用例与回归测试全过，跑 `git diff` 删净临时调试日志。
- **新版 API 与渲染节点先跑单行探针（Accident 009）**：接入未验证的新版库 API、着色器作用域、UV 采样边界或色彩阈值时，先用几秒跑完的最小探针实测（如 `blender -b --python-expr "..."` 确认 Blender 5.3 `layers -> strips -> channelbags`、World `TexCoord.Generated.Z` 范围 `[-1, 1]`、`CLIP` vs `REPEAT` 与 `AgX` 裁切），确认后再写全套逻辑。

---

## 2. 测试与安全重构底线

1. **红绿重构（TDD）**：先写能因功能缺失而失败的小测试（`test_<动作>_<条件>_<预期>`），再写最简实现使其通过，最后在全绿前提下重构。只对网络、时钟、发信等外部边界做 Mock，核心逻辑用真对象测。
2. **重构两条铁律**：结构整理绝不与加功能/修 Bug 混在同一个 Commit；无测试的老代码先补测试锁住当前输入输出再动结构，每拆一小步立刻跑测试。
3. **坏味道信号**：超 80 行长函数/深层 `if` 改卫语句并拆小函数；超 4 个参数合为配置对象；删掉无调用死代码与注释掉的大段旧代码。

---

## 3. 性能优化：先测 Baseline，再动代码

未跑耗时/内存测量前，严禁盲目“优化”。
1. **记录 Baseline**：先测改前耗时（P50/P95/P99）、内存（RSS/Heap）或吞吐，只改占时最多的 1~3 个热点。
2. **常见真瓶颈**：双层循环 $O(N^2)$ 改 `Set`/`Map`、M4 批处理用 `ProcessPoolExecutor`、修 N+1 查询与缺索引、串行改 `Promise.all`、清未卸载监听与循环大对象分配。
3. **同批数据复测**：汇报改前 vs 改后实测数字，不为了省 1% 把代码改得难以维护。

---

## 4. OWASP 安全四红线

1. **权限与路径**：服务端逐条校验资源归属（防 IDOR），默认未放行即拒绝；本地文件读写校验路径在允许目录内（防 `../../` 穿越）。
2. **密钥与加密**：严禁在代码、日志或前端写死密钥；密码哈希用 `Argon2id` / `bcrypt`（禁 `MD5` / `SHA1`）；Token/验证码用 `crypto.randomBytes` / `secrets`（禁 `Math.random()`）。
3. **防注入**：SQL 全用参数化占位符；系统命令避开 `shell=True` 拼外部输入（用参数数组 `execFile` / `subprocess.run([...])`）；前端富文本转义或过 `DOMPurify`。
4. **限流与防 SSRF**：登录与高耗接口加限流；JWT 显式锁算法（防 `alg: none`）；服务端抓外部 URL 拦截内网地址（`127.0.0.1`、`10.x`、`192.168.x`、`169.254.169.254`）。

*(代码审查报告模板、装包五问、漏洞升级与文档/ADR 规范见 [`references/review-deps-docs.md`](./references/review-deps-docs.md)。)*

---

## 5. Git 原子提交与安全底线

- **原子提交**：每次 Commit 只做一件事且可独立通过编译测试；格式为 `<feat|fix|refactor|perf|test|docs|chore>(<模块>): <50字内简述>`。
- **不可逆红线**：未经用户明确同意，严禁 `git push --force`（获批时优先 `--force-with-lease`）、`git reset --hard`、`git clean -fd`。提交前跑 `git status` 与 `git diff --staged`，防 `.env`、`dist/`、`__pycache__/`、`.DS_Store` 误入仓库。
