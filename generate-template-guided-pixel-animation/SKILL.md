---
name: generate-template-guided-pixel-animation
description: 从纯文字角色设定和完整帧动作模板 fresh 生成可用于 Godot 的全彩像素角色 right-walk 动画。用于没有现成角色图，或需要固定角色身份并生成 restrained/readable 四帧行走序列时；只接受 identity reference 与 arm-aware motion/layout reference，禁止上一版输出回流，并输出透明 RGBA spritesheet、无损 APNG、schema v4 生成溯源和确定性验证。不用于其他方向、其他动作、骨骼拼装、逐帧独立生图或调色板量化。
---

# 生成模板引导像素角色动画

## 支持范围和原则

- 当前稳定支持 right-walk 四帧，以及 `restrained` / `readable` 两个摆臂 profile；其他方向、动作和任意数值 `custom` profile 不属于已验证范围。
- 从文字先建立角色身份，再生成动作；不要让一次调用同时决定身份和动作。
- 每个动作 attempt 只生成一张完整 2x2 sheet，不逐帧生成后拼接。
- 每个动作 attempt 必须是 `fresh_dual_reference`：只使用同一 identity reference 和所选 profile 的 motion/layout reference；不得使用上一版生成结果、缩略图或 `edit_source`。
- 使用完整帧绘制，不旋转、变形或拼装身体部件。
- 保留 full-color RGB，只二值化 alpha；不要使用 DB32 或其他有限调色板。
- 正式资产使用 RGBA PNG，预览使用无损 APNG。
- 将摆臂标准化为 `restrained` 或 `readable`；用户语义不清时询问，不静默代选。
- 每个宣称支持的 profile 必须至少有一个真实完整 sheet forward test；不承诺单次 AI 调用必成。
- 将远侧 anatomical-left 手臂保持在身体后层，但要求其在 Contact A 后缘和 Contact B 前缘形成可识别轮廓；近侧 anatomical-right 手臂继续作为主轮廓。
- 链式 edit attempt 只能标为 `invalid_methodology` 并保留审计，不能作为 accepted bundle、forward-test 或 promotion 证据。

## 工作流

1. 阅读 [prompting.md](references/prompting.md)，把文字设定保存为 `identity-contract.json`。
2. 用 image generation 生成 front/right/back/left 身份板；保存 prompt、raw output 和 SHA-256。
3. 阅读 `assets/arm-swing-profiles.json`，根据用户语义选择 `restrained` 或 `readable`。
4. 运行 `scripts/build_motion_template.py`，从已认可 right-walk APNG 生成对应 profile 的去身份化 arm-aware 2x2 reference 和 JSON 契约。
5. 将身份板标为 identity reference，将动作模板标为 motion/layout reference；按 [prompting.md](references/prompting.md) fresh 一次生成完整 2x2 right-walk sheet，并记录两张图片输入、基础四项与自然可读四项人工动作检查。
6. 运行 `scripts/process_template_sheet.py`，显式传入 profile 和 generation manifest。失败时保留 raw attempt，但不要逐帧修补或降低验证门槛。
7. 使用相同 raw sheet 独立处理第二次，再运行 `scripts/verify_template_bundle.py --compare-dir`。
8. 阅读 [output-contract.md](references/output-contract.md)，检查正式 bundle 和生成溯源。
9. 运行 `scripts/compare_profile_bundles.py` 生成两档同速并排 APNG，再与既有认可动画一起交给用户审阅；单次输出未获认可时将该 attempt 标为 rejected，不降低门槛或回流修改。

## 命令

```powershell
python scripts/build_motion_template.py `
  --input approved-right-walk-preview.png `
  --profile-contract assets/arm-swing-profiles.json `
  --arm-swing-profile restrained `
  --output-image assets/right-walk-motion-template-restrained.png `
  --output-json assets/right-walk-motion-template-restrained.json

python scripts/process_template_sheet.py `
  --input raw-right-walk-sheet.png `
  --template assets/right-walk-motion-template-restrained.json `
  --arm-swing-profile restrained `
  --generation-manifest generation-attempts-restrained.json `
  --output-dir outputs/character/bundle `
  --baseline-preview approved-right-walk-preview.png

python scripts/verify_template_bundle.py `
  --bundle-dir outputs/character/bundle `
  --arm-swing-profile restrained `
  --compare-dir outputs/character/bundle-repeat
```

## 决策门禁

- 身份板已经包含行走动作：重生成身份板，不把它作为动作帧来源。
- 四格缺失、触边、多主体或角色身份不一致：整张生成新 attempt，不拼接单帧。
- Contact A/B 不是相反 marker 腿领先：重生成整张 sheet，不镜像同一条腿伪装交替。
- 手臂没有与对侧领先腿反向、幅度不属于所选 profile 或穿过躯干/藤篮：拒绝整个 attempt 并记录原因。
- 左臂在 Contact A 后缘或 Contact B 前缘不可读、右臂不再是主轮廓，或双臂交叉/重复：拒绝整个 attempt；不要用“mostly hidden”掩盖左臂缺失。
- template、manifest、CLI profile 或哈希不一致：显式失败，不猜测或改写 provenance。
- 原始 sheet 干净而正式帧出现异色点：检查是否引入非原图 RGB 或有限调色板，不先加去噪滤镜。
- 自动 QA 通过但纸片感、关节或步态不可接受：将该输出报告为 `needs-user-review` 或 `rejected`；skill 支持状态不能替代单次资产的人工验收。
