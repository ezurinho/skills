---
name: deepseek-web
description: 网页版 DeepSeek（免费）的操作参考 + 范式驱动长任务的通用流程（角色定位/账号换号/铁律/每单元标准流程/疑问处理/工作区机制）。当需要操作 chat.deepseek.com（agent-browser 驱动）、或跑化学/政治笔记流程需要通用机制时使用。用法不规定：像人一样，想问就问、想搜就搜、想讨论就讨论。
---

# 网页 AI 使用参考（DeepSeek 免费网页版）

**没有固定用法。** 需要的时候用，像人使用 AI 一样：想到就问，想搜就搜，想讨论就讨论，想让写就让写，问什么都可以。本 skill = **共用层（唯一权威）**：
- 本文（SKILL.md）= 操作总则
- `references/op.md` = 命令细节（打开/登录/页面操作/API 直取/探针/坑表）
- `references/workflow.md` = **通用流程**（角色定位/账号换号/铁律/每单元标准流程/疑问处理/工作区机制）——化学/政治流程 skill 一律引用此文件，不再重复维护

## 铁律：永远 headed

**永远用 headed 模式，禁止 headless**——窗口是真的，用户能看见：我在做什么、卡在哪、网页是什么样；遇到问题用户能直接上手帮忙。headless 连剪贴板/登录都被锁死（废的），且出事时用户看不到任何东西，只能听我单方面汇报。这条没有例外。

## 打开

```bash
agent-browser close
agent-browser open https://chat.deepseek.com --headed   # 必须 headed
agent-browser state load ~/.agent-browser/states/deepseek-login.json
```

- headed 是硬性要求：headless 下剪贴板/登录全被锁死
- 登录态丢了 → 一键换号：`bash ~/.pi/agent/skills/deepseek-web/scripts/probe.sh --switch <email> <password> [state文件]`（账号表见 `references/workflow.md`）

## 发消息

1. 新建对话：snapshot 找 `New chat` 点击（或直接在现对话里继续）
2. **模式已统一**（2026-09 更新：Instant/Expert/Vision 合并为单一模型）：不再有模式选择，不用考虑换模式
3. **DeepThink 和 Search 都常开**：探针一键确保（自动点开未开的开关）：`bash ~/.pi/agent/skills/deepseek-web/scripts/probe.sh --ensure`（DeepThink 是质量底线；Search 常开、需要联网时直接可用）——不激活等于白用。**开关状态一律代码判断（class），禁止看截图**
5. 填输入框 + `press Enter`（`keyboard type "Enter"` 是打字不是按键，坑）

## 等它写完（只有一个靠谱判据）

**代码化等待（推荐）**：`bash ~/.pi/agent/skills/deepseek-web/scripts/probe.sh --wait`（内部每 8~10 秒轮询发送按钮状态，完成 exit 0 / 超时 exit 3）。

原理：输入框右侧圆形按钮图标——**生成中 = 实心方块，写完 = 变回向上箭头**（取 `<path>` 的 `d` 属性判断，`M8.3125` 开头 = 箭头 = 完成）。它开始提问（"请确认/请澄清"之类）= 其实已经写完了，直接用。

**等完再发下一条**：写完后再等 15~20 秒随机间隔才发（机器式秒发会触发禁言）。

## 拿回复

首选 API 直取（一条 eval 拿完整 markdown，逐字节一致，命令在 references/op.md）；备用复制按钮 + `wl-paste`。

## 别把账号干废

**账号表与换号机制（唯一权威）**：`references/workflow.md`「二、环境与账号」——4 个免费号（ABC 常规轮换 + D 兜底）、换号信号与完整步骤。

- 密码是本机明文，**只在本机用，不写进任何可提交文档/不外传**
- 串行：同一时间只一个对话在生成
- **出问题信号**：消息发不出（按钮顽固 disabled / 发了不出现）/ 回复为空 / 一直转圈 → 号大概率被限。**停下，告诉用户**，不自己硬试

## 底线（要说人话）

- 不情绪化：工具失败、它答非所问，都是信息不是情绪；绝不输出辱骂/绝望/摆烂/怪罪
- 连败 5 次（操作层面连续失败）= 停下向用户汇报：卡在哪、试过什么、下一步选项
- 不确定就说不确定，不编造；动系统/重要配置前先讲清打算和风险

## 细节都在这里

→ `references/op.md`（登录、页面操作、完成判定脚本、API 直取、坑表）
→ `references/workflow.md`（通用流程：角色定位/账号换号/铁律/每单元标准流程/疑问处理/工作区机制）
