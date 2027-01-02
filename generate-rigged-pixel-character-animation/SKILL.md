---
name: generate-rigged-pixel-character-animation
description: 使用一次 AI 分层部件生成和确定性刚性骨架渲染来创建像素角色动画。用于从角色参考图生成 exploded-puppet 部件 sheet、骨骼约束 right-walk、full-color RGBA PNG spritesheet、无损 APNG、Godot 离屏渲染验证，或诊断逐帧生图的身份漂移、同腿重复和关节不稳定；这是实验性路线，不修改或替代 generate-pixel-character-animation，也不用于 Spine、mesh deformation、地图、道具或 UI。
---

# 生成骨骼约束像素角色动画

## 状态和边界

- 将本 skill 视为实验性独立路线；不要修改 `generate-pixel-character-animation`。
- 只让 image generation 生成一次分层部件，不对每个骨骼姿态重新生成整帧。
- 默认使用 Python/Pillow 刚性渲染；Godot 仅用于离屏能力验证或已通过原型的第二实现。
- 保留 full-color RGB，只二值化 alpha；不要执行 DB32 或其他有限调色板量化。
- 使用整数 pivot、整数平移和 nearest-neighbor 旋转，不使用 mesh weights。

## 工作流

1. 运行 `scripts/make_rig_layout_guide.py` 生成 4×4 exploded-puppet 布局参考。
2. 阅读 [prompting.md](references/prompting.md)，将角色参考标为 identity reference，将布局图标为 layout reference。
3. 只调用一次 image generation，生成平坦 `#ff00ff` 背景的部件 sheet。
4. 运行 `scripts/process_rig_parts.py`，按 [rig-contract.md](references/rig-contract.md) 提取部件、保留 full-color RGB 并生成 manifest。
5. 运行 `scripts/make_demo_rig.py`，从固定骨架模板和 parts manifest 建立 `rig.json`。
6. 运行 `scripts/render_rigged_animation.py`，输出 right-walk 帧、spritesheet、无损 APNG 和现有版本并排预览。
7. 运行 `scripts/verify_rigged_animation.py`。失败必须定位到部件、pivot、动作、编码或 renderer；不得通过放宽硬门槛掩盖。
8. 按 [godot-renderer.md](references/godot-renderer.md) 运行 Godot smoke test。`--headless --version` 成功不等于像素渲染成功。

## 快速命令

```powershell
python scripts/make_rig_layout_guide.py --layout assets/parts-layout.json --output-dir work/rig-guide
python scripts/process_rig_parts.py --input raw-parts-sheet.png --layout assets/parts-layout.json --output-dir work/parts
python scripts/make_demo_rig.py --parts-manifest work/parts/parts-manifest.json --template assets/rig-template.json --output work/rig.json
python scripts/render_rigged_animation.py --rig work/rig.json --output-dir outputs/rigged-character --baseline-preview right-fullcolor-preview-v2.png
python scripts/verify_rigged_animation.py --bundle-dir outputs/rigged-character
```

## 决策门禁

- 部件缺失、同 cell 多主体、关节 pivot 错位：修正或定向重生成整张 parts sheet，不逐帧生图。
- Contact A/B 不是相反腿领先：修正 `rig.json` 动作数据，不镜像同一条腿伪装交替。
- 角色稳定但出现断肢或明显纸片感：减少旋转、合并部件或增加 contact/passing attachment swap。
- Python 输出失败源于部件或动作：不要切换 Godot；Godot 不会修复错误资产。
- Python 视觉和 QA 通过，或证据证明是 renderer 限制：才进入 Godot 第二实现。
- 只有 forward test 达到可用标准后，才从 experimental 提升为稳定生产 skill。
