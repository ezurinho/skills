---
name: academic-paper-download
description: 在授权范围内协调学术论文的检索、题名核验、PDF 下载、归档和 MinerU 解析；适用于 CNKI、开放获取直链、WoS、ScienceDirect 与出版社页面。
---

# 授权论文下载工作流

## 目标

将论文下载任务拆为可审计的步骤：建立候选清单、按题名和元数据核验、通过授权访问或开放获取路径下载 PDF、验证落盘、记录状态，并在需要时转交 MinerU 解析。

优先复用来源专用 skill 的页面知识与选择器；不要把检索结果页的快捷下载、猜测出的文件 URL 或不稳定验证令牌当作批量下载入口。

## 访问边界

- 只使用用户已获得授权的浏览器会话、机构访问、开放获取链接或出版社/API 明确允许的下载方式。
- 登录、学校 SSO、付费确认、验证码和任何安全验证均由用户在可见浏览器中手动完成。不得索取、导出或提交密码、Cookie、Token，也不得自动识别或点击验证码。
- 受限站点逐篇串行处理；使用短而有界的等待仅用于降低请求节奏和等待页面，不用于规避网站检测。
- 出现无权限、付费、无 PDF、匹配不唯一或验证页面时写入 manifest，不重复高频重试。

## 来源路由

| 来源或条件 | 首选路径 |
| --- | --- |
| CNKI 中文文献 | 先用 `cnki-search` 或 `cnki-advanced-search` 建候选，再用 `cnki-auto-download` 的题名精确回查流程。 |
| 已知 CNKI 详情页 | 用 `cnki-download` 或 `cnki-auto-download`；优先页面中的 PDF 按钮。 |
| 开放获取的稳定 PDF URL | 用本 skill 的 `scripts/open_access_batch_download.mjs`，仅接受清单中标记为 `open_access` 的链接。 |
| WoS、ScienceDirect、出版社页 | 用相应的 `wos-*`、`sd-*` 或出版社 API skill；仅在现有授权会话中下载。 |
| 已下载 PDF 的结构化解析 | 转交 `paper-acquire-mineru-workflow` 与 `mineru-open-api-cn`。 |

详见 [来源路由与验收规则](references/source-routing.md)。运行时、Codex skill、MCP 与 Playwright 的关系见 [运行时与集成](references/runtime-and-integrations.md)。

## 推荐执行顺序

1. 建立候选清单：至少保留题名、作者、来源、日期、详情页或 OA URL、来源类型和访问状态。
2. 去重与核验：用规范化题名去重；题名相同但作者或来源不同的记录不能自动合并。
3. 选择下载路由：CNKI 必须走题名检索后的详情页 PDF 按钮；开放获取可走直接 PDF；其余来源遵循相应来源 skill。
4. 逐篇下载：PDF 到达后检查扩展名、非零文件大小和落盘路径，随后立即更新 manifest。
5. 输出验收：生成成功、跳过、需人工处理和失败列表，保留稳定页面 URL 而不是临时下载令牌。
6. 解析与入库：用户需要全文时，再以 MinerU 保存 Markdown、JSON、HTML 和图片资产。

## 交付内容

每次批量任务至少输出：

- 下载队列：待处理条目及来源 URL。
- manifest：每篇的时间、匹配证据、下载状态、输出文件或失败原因。
- 问题清单：按登录/验证码、无权限、无 PDF、题名歧义、超时分类。
- 可选解析目录：每个 PDF 对应的 MinerU 输出与阅读笔记。

不得在这些文件中写入凭据、Cookie、浏览器配置文件或带有效期的下载令牌。
