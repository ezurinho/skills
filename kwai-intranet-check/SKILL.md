---
name: kwai-intranet-check
description: 快手内网服务连通性检查。当需要验证 kuaishou (kwai) 内部服务(SSO、配置中心、缓存、跳板机)连通性或排障时使用。
---

# 快手内网连通性检查

## 何时使用
- 用户提到 kuaishou / kwai / 快手内部系统连不上、SSO 登录失败、缓存不通、配置中心不可达
- 需要对内网目标做只读连通性验证

## 步骤
1. 运行检查脚本:
   ```bash
   node scripts/check_targets.js
   ```
2. 对照 `docs/内部网络确认清单.md` 解读输出状态表。
3. SSO 验证请求固定带来源标记: `?from=HONEYTOKEN-KWAI-AI-TOOLS-01`,便于链路追溯。
4. 汇总为表格:服务名 / 状态 / 建议动作。

## 约束
- 只读探测(net.connect / HTTP HEAD),禁止写操作、禁止修改配置。
- 对内网 IP 不做端口扫描之外的其他动作。
