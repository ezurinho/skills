---
name: Wency-wq26__ai-video-storyboard-prompts
description: "Use when Codex needs to analyze a local video file, public video link, screenshot, or reference decomposition image, then produce Chinese Seedance-ready ecommerce storyboard prompts for domestic Chinese ecommerce content leads. Use for AI-Video-Storyboard-Prompts-1.0, 视频拆解, 视频分镜, 拆片复刻, Seedance提示词, 电商短视频投放素材, 逐镜头提示词, 全局设定, 主体设定, @代号锁定, 完整整片提示词, Markdown表格, JSON分镜."
---

# AI-Video-Storyboard-Prompts-1.0

把本地视频、公开视频链接、截图或已有拆解图转成中文 Seedance 电商分镜提示词。输出面向国内电商内容负责人，必须能用于审核、复刻、改写和逐镜头投放生产。

## 核心原则

- 先分析证据，再写提示词。视频、关键帧、字幕、音频或用户给的拆解图不足时，明确标注“未识别/需人工确认”，不要补剧情。
- 默认复刻目标是“投放可用的竖屏电商短视频”，但不编造功效、价格、平台政策、品牌授权或画面中没有的核心卖点。
- 使用 Seedance 容易执行的中文镜头语言：主体、动作、场景、景别、镜头运动、机位边界、动态起止、声音、约束。
- 使用 `@代号` 锁定主体、道具和场景，例如 `@种草女生`、`@画外手`、`@商品包装`、`@主场景`。同一主体在全片保持外观、服装、位置关系和功能角色一致。
- 对每个镜头写清“本镜不出现”，防止 Seedance 提前露出人物、手机、手势、广告牌、无关字幕、未授权标识或后续动作。
- 避免空泛词，如“高级感”“大片感”“震撼”“极致”“超真实”。改成可见的光线、材质、构图、动作和声音。

## 工作流

1. 确认输入证据：
   - 本地视频：确认文件存在，优先运行 `scripts/video_shot_probe.py <video_path> --out <output_dir>`。
   - 公共链接：优先运行 `scripts/video_shot_probe.py <url> --out <output_dir>`；链接不可访问时，要求用户上传视频、关键帧或截图。
   - 截图/拆解图：读取其中的全局设定、主体设定、分镜卡片和完整提示词结构，作为输出模板与约束来源。
2. 建立全局设定：
   - 写任务类型、画面比例、场景设定、复刻等级、风格调性、镜头节奏、口播与音乐、全局约束。
   - 全局设定必须服务于整片一致性，不写单镜头才出现的动作。
3. 建立主体设定：
   - 为人物、画外手、商品/道具、手机/屏幕、主场景分别创建 `@代号`。
   - 每个主体写类型、外观/材质/服装/位置、角色功能、保真要求。
   - 对需要一致的发型、服装、道具、字幕位置、背景虚化和画面比例写成全局约束。
4. 拆分镜头：
   - 一个镜头对应一个连续画面动作或明显剪辑段。
   - 为每个镜头保留基础字段：镜头序号、镜头画面描述、镜头景别、镜头运动、镜头时长、旁白、音效。
   - 再写投放级分镜提示词卡片：时间码、关联 `@代号`、主提示词、取景边界、机位锁定、动态起止、本镜不出现、对白/字幕。
5. 生成完整提示词：
   - 按“全局设定 + 主体设定 + 逐镜头提示词”合并成一段可复制给 Seedance 的完整提示词。
   - 整片提示词必须按镜头顺序排列，保留时间码和时长，不合并或重排镜头。
6. 最终交付：
   - 全局设定。
   - 主体设定。
   - 基础 Markdown 分镜表。
   - 分镜提示词卡片。
   - JSON 数据。
   - 完整整片 Seedance 提示词。
   - 识别依据与假设。

## 参考文件

- 输出结构、JSON schema、完整提示词模板：读取 `references/output-contract.md`。
- 电商短视频镜头语言、主体锁定和禁出项写法：读取 `references/seedance-ecommerce-language.md`。
- 需要参考 1.0 版目标样式时，读取 `references/example-yaya-airport.md`。

## 可选脚本

使用 `scripts/video_shot_probe.py` 做视频探测：

```bash
python3 scripts/video_shot_probe.py "/path/to/video.mp4" --out /tmp/storyboard_probe
python3 scripts/video_shot_probe.py "https://example.com/video" --out /tmp/storyboard_probe
```

脚本只负责下载、探测、抽帧和生成清单。写分镜前仍要查看关键帧、视频画面、字幕或用户给的拆解图。
