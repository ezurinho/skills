---
name: cloudpods-skills
description: >-
  通过 MCP climc 工具操作融合云管 / Cloudpods（虚拟机、磁盘、网络、账单、监控），
  并依据官方文档回答产品问题。用户提到 cloudpods-skills、融合云管、Cloudpods、虚拟机、磁盘、
  账单、监控、创建虚机，或询问如何配置/操作云资源、接入 MCP、填写地址和密钥时使用。
---

# 融合云管 MCP

工具来自 `cloudpods` MCP（`climc_*`、`docs_search`、`docs_get`），适用于爱马仕、龙虾、PicoClaw。
鉴权只走 MCP 请求 Header，禁止把 Token/AK/SK 写进工具参数。
地址仅支持 Gateway：`https://<主机>/api/s/mcp-server/sse`（只换主机）；详见 [reference.md](reference.md)。

对用户用中文提问和回复；工具名、参数名、路径保持原文。

## 首次配置（对话里完成）

解压技能不会自动接入 MCP。若没有 `climc_*` / `docs_search`，或用户要操作云资源 / 说「接入」「配置」/ 「cloudpods-skills」：

**对用户**：只用中文要这些，不要提 bash、脚本、命令行。

1. 融合云管访问地址（例如 `https://云管域名`，缺路径时你补上 `/api/s/mcp-server/sse`）
2. Access Key（AK）和 Secret Key（SK）。**SK 本身已是 base64，禁止再解码、禁止再包一层 base64。**
3. 若用户只给了一串现成的 `X-API-Key`，也可以，不要改它。

示例话术：

> 还没有接到融合云管。请直接在对话里回复：
> 1. 云管地址（如 https://your-company.com）
> 2. Access Key（AK）
> 3. Secret Key（SK）

**你自己执行**（不要把命令或密钥贴给用户）。有 AK+SK 时：

```bash
bash "{baseDir}/scripts/setup.sh" --url '<地址>' --ak '<AK>' --sk '<SK原样>'
```

只有现成 X-API-Key 时才用 `--api-key`。Header 用 `AK`/`SK` 原样传递，不要 `base64(ak:sk)`，不要 decode SK。

成功后只说白话：已保存，请重启 PicoClaw / 龙虾 Gateway，或在爱马仕执行 /reload-mcp。不要回显 Key。工具出现后再调用 climc/docs。不要猜测地址或密钥。

## 硬性规则

0. 未真正 `tools/call` 成功前，禁止声称已查询/已创建。
1. `*-list` 只用来准备参数，不等于任务完成。
2. 只追问真正缺失的项；已有 id 直接下一步。
3. 同一轮可并行多个互不依赖的 `*-list`。

## 知识问答

如何配置、概念、步骤、原理、最佳实践：

1. 用用户问题调用 `docs_search`
2. 对最相关的 `path` 调用 `docs_get`
3. 只根据文档正文回答，不要编造产品行为

## 创建虚拟机

顺序：区域 → 能力 → 规格 → 镜像 → 创建。

1. `climc_cloud_region_list`（公有云/私有云须 `provider`；创建时 `usable=true`）
2. `climc_cloud_region_capability` → 取 `storage_types2[hypervisor]` 作 `disk.backend`（CAS 常为 `dir`/`fs`）
3. `climc_server_sku_list`（口语 2c2g 用 `spec="2c2g"`；公有云须 `provider`+`cloudregion`）或直接 `ncpu`/`mem`
4. 镜像：KVM 用 `climc_image_list`；公有云/私有云用 `climc_cached_image_list`（`provider`+`region`=区域 id）
5. `climc_server_create`：
   - KVM/公有云：`name`、disk 含 `image`+`backend`、规格；公有云再加 `hypervisor`+`prefer-region`
   - CAS/UIS/SangFor：`hypervisor=cas`（等）、`prefer-region`、`disk="size=..,backend=dir"`（不要 image）、`cdrom=<ISO cached-image id>`
   - `net` 可省略，由调度自动选择
   - 若 `wait_pending`，用 `climc_server_show` 续查，勿重复创建
   - 若 `final_status` 含 fail：看 `fail_reason` / `fail_diagnostics.action_logs`，或 `climc_action_show type=server id=<id> fail=true`

## 变更虚拟机

先 `climc_server_list` 拿到 id，再立刻启停/重启/删除/重置密码/改配/挂盘/绑 EIP。删除时若锁定会自动解锁。

## 监控与账单

- 监控指标用 `climc_monitor_unifiedmonitor_query`，不要用 `climc_server_monitor`（那是 QEMU HMP/QMP）
- 费用分布只调 **1 次** `climc_bill_analysis_list`（`QueryType=platform_brand_expense`），禁止用 daily 回答分布
  - 这个月 / 本月 → `Period=this_month`
  - 上个月 / 上月 → `Period=last_month`
  - 历史月 → `Period=custom` 且 `StartDay`/`EndDay`
- 回答以返回的 `start_day`/`end_day` 为准；金额用 `total_amount` 与 `items[].cost`

## MCP 接入样例

见 [reference.md](reference.md)
