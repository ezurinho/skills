---
name: openrouter-media
description: 生图、生视频、图生视频的唯一规则来源：模型选择、MCP 工具与 REST API 调用方式、降级、轮询、质检。任何需要用 AI 生成图片或视频的任务都读这里。
---

# OpenRouter 生图生视频规则

`~/.claude/CLAUDE.md` 和 `/build` 里关于媒体生成的内容都以本文件为准。

## 网络限制

只用字节系模型（`bytedance-seed/*`、`bytedance/*`）。部分网络环境下 Google、OpenAI 的模型可能被 403 拒绝（已实测：gpt-image 等图像模型、gpt-audio、lyria 都可能不可用）。遇到 403 时不要改选这些模型，也不要在 shell 里绕过本机代理或 VPN 路由。报 403 时基本就是选到了非字节系模型。

## 模型

| 用途 | 模型 | 说明 |
|---|---|---|
| 图片 | `bytedance-seed/seedream-5-0-pro` | 默认 |
| 图片（降级） | `bytedance-seed/seedream-5-0-lite` | 仅在 pro 出现传输层失败时使用 |
| 视频 | `bytedance/seedance-2.5` | **默认**。4–30 秒，可生成音频 |
| 视频（降级） | `bytedance/seedance-2.0-mini` | 4–15 秒、480p/720p、约 1/3 价格。仅在 2.5 传输层失败、或用户明确要求省钱时使用 |

**降级只针对传输层失败**（API 报错、超时、拒绝生成）。质量不合格时改 prompt 和参数重新生成，不换更弱的模型。

参考价格：seedance-2.5 约 $0.0000107 / video token，2.0-mini 约 $0.0000035 / video token；带参考图输入约七折。费用随时长 × 分辨率线性增长，长视频可以先用低分辨率试构图。

## 调用方式一：MCP 工具（优先）

**生图** `mcp__openrouter-image__generate_image`
- `prompt`、`model`（显式传，不依赖默认值）
- `aspect_ratio`：如 `"16:9"`、`"9:16"`、`"1:1"`
- `image_size`：`"1K"` / `"2K"` / `"4K"`
- `image_inputs`：本地路径或 URL，用于图生图/局部编辑
- `output_dir`：项目里用 `<项目>/assets/raw/`；不传时默认 `~/Pictures/openrouter-images`

**生视频** `mcp__openrouter-image__generate_video`
- `prompt`、`model`
- `image_inputs`：首帧或参考图（图生视频）
- `wait_seconds`：同步等待秒数，默认 120；超时返回任务 id
- `output_dir`：项目里用 `<项目>/assets/raw/`；不传时默认 `~/Movies/openrouter-videos`
- **没有时长、分辨率、音频参数**。需要精确控制这些时用下面的 REST API。

**取视频结果** `mcp__openrouter-image__get_video_result`：传 `id`，完成后自动下载并返回本地路径。

## 调用方式二：REST API（MCP 不可用，或需要控制时长/分辨率/音频）

密钥 `$OPENROUTER_API_KEY`，base `https://openrouter.ai/api/v1`，请求头 `Authorization: Bearer $OPENROUTER_API_KEY`。

**生图**：`POST /images`，body 至少含 `model` 与 `prompt`，结果为 base64 或 URL。

**生视频**：`POST /videos`
```json
{
  "model": "bytedance/seedance-2.5",
  "prompt": "...",
  "duration": 6,
  "resolution": "1080p",
  "aspect_ratio": "16:9",
  "generate_audio": false,
  "frame_images": [
    {"type": "image_url", "image_url": {"url": "https://..."}, "frame_type": "first_frame"}
  ]
}
```
- 可选字段：`duration`（秒）、`resolution`（`480p`/`720p`/`1080p`）、`aspect_ratio`、`size`（`宽x高`）、`frame_images`（`first_frame` / `last_frame`）、`input_references`（风格参考图，结构同上但不带 `frame_type`）、`generate_audio`、`seed`
- 文档示例里的图片都是公网 https URL，本地文件或 base64 是否被接受没有写明，使用前先小成本验证
- 轮询 `GET /videos/{id}`，状态依次为 `pending` → `in_progress` → `completed` / `failed`
- 下载 `GET /videos/{id}/content?index=0`

## 异步任务纪律

- 提交后立刻把任务 id、prompt、模型记录下来（项目里写进 `DESIGN.md`），再开始轮询——上下文压缩随时可能发生
- 轮询超过 15 分钟或 30 次仍未完成按失败处理，保留任务 id 以便之后再查
- 生成（含重试）前核对项目的生成次数上限

## 质检

- **图片**：用 Read 工具直接看图，核对配色、风格、构图，检查水印、乱码文字、畸形结构、混进来的真实品牌 logo。不要用 `describe_image` MCP 工具，它调用的是能力更弱的第三方视觉模型。
- **视频**：你无法直接观看视频。用 `ffprobe` 核对时长、分辨率、编码（浏览器可播放 H.264/VP9/AV1），用 `ffmpeg` 抽首、中、尾三帧用 Read 查看；怀疑闪烁或突变时加密到每秒一帧。不要声称"分析了视频内容"。
- **图生视频**：默认先生成首帧图并通过质检，再以首帧生成视频；用户明确要求纯文生视频时才跳过首帧。
- 不合格最多重试 2 次，仍不行就把素材和偏差说明给用户，由用户决定。
