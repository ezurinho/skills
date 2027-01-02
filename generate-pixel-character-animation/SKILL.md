---
name: generate-pixel-character-animation
description: 从文字角色设定或角色参考图生成可用于 Godot 的全彩像素角色动画。用于创建角色身份四视图、四方向行走或动作 spritesheet、透明 RGBA PNG、无损 APNG 预览，或诊断生图到游戏资产之间的抠图、帧对齐、调色板噪点和动画背景问题；不用于地图、地块、建筑、道具、特效或 UI 资产。
---

# 生成像素角色动画

## 核心原则

- 先锁定角色身份，再生成动作；不要让一次生图同时决定身份、方向、动作相位和最终排版。
- 使用身份中立动作模板表达 Contact A、Passing A、Contact B、Passing B。
- 默认保留 full-color RGB，只把 alpha 二值化。不要对连续色生图默认执行 DB32 或其他有限调色板量化。
- 正式 Godot 资产使用 RGBA PNG spritesheet；动画预览使用无损 APNG。GIF 仅用于明确要求的兼容导出。
- APNG 使用 `disposal=0`、`blend=0`，每帧完整替换画布，避免背景闪烁。
- 左方向优先由右方向确定性镜像；角色存在方向性文字或不可镜像道具时，单独生成并验证左方向。

## 工作流

1. 阅读 [references/prompting.md](references/prompting.md)，把文字设定整理为身份契约。
2. 用 image generation 工具生成角色 front/right/back/left 四视图；将其作为 identity reference。
3. 运行 `scripts/make_neutral_walk_guides.py` 生成 right/down/up 的身份中立四相位动作模板；将其作为 motion/layout reference。
4. 分别生成 right/down/up 的 2x2 sheet。要求相同身体高度、中心、脚底基线和配件位置，背景使用平坦 `#ff00ff`。
5. 对每个 sheet 运行 `scripts/process_generated_sheet.py`：移除色键背景、选择最大主体、共享缩放、脚底对齐、保留 full-color RGB、二值化 alpha。
6. 运行 `scripts/build_four_direction_bundle.py`，从 right/down/up 生成 down/left/right/up 四方向包。
7. 运行 `scripts/verify_character_bundle.py`。任何失败都应触发定向重生成或修正输入，不得通过放宽阈值掩盖身份、轮廓或基线漂移。
8. 按 [references/godot-import.md](references/godot-import.md) 导入 Godot。

## 命令

生成动作模板：

```powershell
python scripts/make_neutral_walk_guides.py --output-dir work/guides --frame-size 96
```

处理一个 2x2 生图 sheet：

```powershell
python scripts/process_generated_sheet.py `
  --input raw-walk-right-2x2.png `
  --output-dir work/right `
  --direction right `
  --frame-size 160 `
  --durations 150,110,150,110
```

处理 `right`、`down`、`up` 后打包：

```powershell
python scripts/build_four_direction_bundle.py `
  --right-dir work/right `
  --down-dir work/down `
  --up-dir work/up `
  --output-dir outputs/character
```

验证：

```powershell
python scripts/verify_character_bundle.py --bundle-dir outputs/character
```

## 决策门禁

- 原始角色看起来平滑、最终 PNG 出现散落异色点：检查是否执行了有限调色板量化；先用 full-color 控制组验证，不要立即加去噪滤镜。
- GIF 或 APNG 背景闪烁：逐帧检查四角 RGBA 和 disposal/blend；不要把预览编码问题归因于角色帧。
- Contact A/B 始终同一条腿领先：用解剖学左右 marker 重生成，不要仅通过轮廓 IoU 判断。
- 高分辨率结果只是放大旧帧：从原始生成 sheet 直接处理到目标网格，并验证无法由低分辨率最近邻往返重建。
- 自动区域合并破坏衣物体积或五官：回退；局部色块统计不能代替视觉语义判断。

输出和 QA 契约见 [references/output-contract.md](references/output-contract.md)。第三方来源与许可见 [references/third-party-notices.md](references/third-party-notices.md)。
