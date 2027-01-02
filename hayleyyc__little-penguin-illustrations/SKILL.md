---
name: hayleyyc__little-penguin-illustrations
description: 生成「小黑企鹅 IP」手绘风格的中文正文配图 / 小红书小绿书图文卡片 / 产品宣传封面。固定企鹅造型锚点（黑身白肚 + 橙喙橙脚 + 白点眼 + deadpan 表情），多张配图保持造型一致；配色克制（黑主体 + 橙箭头 + 红高亮 + 蓝次级）；纯白底大留白。适用于：产品功能宣传、价格说明、概念隐喻、流程图、对比图、场景列表卡片。
version: 1.0.0
agent_created: false
license: CC-BY-4.0
---

# 小黑企鹅手绘配图 skill

为中文产品宣传 / 文章正文 / 小红书小绿书图文 生成 **风格统一的手绘配图**，主角是固定造型的「小黑」企鹅 IP。

## 适用场景

- **正文配图**：16:9 横版，为公众号文章、博客、Notion 文档配图
- **小红书 / 小绿书图文卡**：3:4 竖版（1024×1536），多张串成图文故事
- **产品宣传封面**：3:4 竖版海报，带主标 + IP + 金句
- **概念隐喻图**：把抽象产品能力（计费、流程、对比）画成具象动作
- **场景列表卡**：2×N 网格，每格一个图标 + 短中文标签

## 调用方式

把本 skill 的视觉规范作为提示词前缀，喂给文生图模型（OpenAI ImageGen、Hunyuan、SD、Midjourney 等都适用）。模型本身不暴露 LoRA / 参考图能力时，**靠提示词锁住小黑企鹅造型一致性**。

## 三步走

### 1. 读懂 IP DNA

先读 `references/xiaohei-ip.md` 了解小黑企鹅的造型锚点。任何一张图里，小黑的造型必须：

- 黑色椭圆身 + 清晰的白色椭圆肚皮
- 两个白点眼（不画瞳孔细节）
- 小橙色三角喙
- 两个小黑色翅膀
- 两个橙色脚
- 手绘 wobbly 笔触、deadpan（面无表情）

不能画：
- 任何其他颜色身体
- 圆眼带瞳孔的可爱卡通眼
- 加耳朵、加帽子等额外配饰
- 微笑、惊讶等强情绪表情

### 2. 套用结构食谱

读 `references/composition-patterns.md`，挑一个对应场景的构图模板：

- **概念隐喻**：小黑 + 一台奇怪的机器/容器，演示一个抽象概念
- **角色状态**：小黑陷入某种困境（夹在两物之间纠结、抱着东西吃力等）
- **前后对比**：左边小黑（之前）→ 橙箭头 → 右边小黑（之后）
- **方法分层**：小黑面对几个递增/分级的盒子，挑出最重要的那个
- **三阶段流程**：左 → 中 → 右，小黑在中间分叉
- **场景网格**：2×N 格图标 + 短标签，小黑在角落点缀
- **价格对比**：双栏或多档卡片，红圈高亮推荐项

### 3. 填入提示词模板

用 `references/prompt-template.md` 提供的英文 prompt 模板，填入：

- Theme（主题，中文 → 英文一句话）
- Structure type（用哪个构图食谱）
- Core idea（核心想说什么）
- Composition（具体怎么布置）
- Chinese handwritten labels（中文标注，5-8 个短词）
- Color use（按配色规则分配黑/橙/红/蓝）

### 4. QA 校对

生成后对照 `references/qa-checklist.md` 自检，常见问题：
- 小黑造型漂移（颜色、形状、表情走样）→ 重画
- 中文字写错（如「陪伴」写成「陆伴」）→ 提示词加 CRITICAL CHARACTER ACCURACY 章节重画
- 出现 TOP/MIDDLE/BOTTOM 等版式英文标签 → 删掉模板里的版式词重画
- 多张图造型不一致 → 提示词里把 IP 描述抽成 FIXED IP CHARACTER 段落强调

## 常见坑

1. **并行生图覆盖**：多个生图请求用同一 output_dir 会因为时间戳秒级撞名互相覆盖。**必须给每张图不同子目录**（或串行生成）。
2. **`revise` 参数**：如果你的图像 API 支持 `revise=false`（禁用提示词改写），一定打开——否则后台会把你精心调的描述改成它自己的版本，造成造型漂移。
3. **手绘字模糊**：模型对密集中文标注（>10 个）控制力差，每张图标注控制在 5-8 个短词。
4. **版式标签泄漏**：提示词里写 `TOP / MIDDLE / BOTTOM` 这些英文版式词，模型有时会直接画进图里。改写成 `Headline area / Middle illustration / Bottom area` 或用中文描述。

## 文件清单

```
SKILL.md                          # 你正在读的这份
LICENSE                           # CC BY 4.0
README.md                         # GitHub 仓库门面
references/
  xiaohei-ip.md                   # 小黑企鹅 IP 造型 DNA
  style-dna.md                    # 整体视觉风格规范
  composition-patterns.md         # 7 种构图食谱
  prompt-template.md              # 英文提示词填空模板
  qa-checklist.md                 # 生图后自检清单
assets/
  examples/                       # 风格校准示例图
```

## 致谢

本 skill 风格基于 [ian-xiaohei-illustrations](https://github.com/helloianneo/ian-xiaohei-illustrations) 启发，企鹅造型为本 skill 独立设计。
