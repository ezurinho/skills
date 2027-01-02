---
name: LeonLeeLi__anima-prompt-skills
description: 根据用户意图生成、改写或翻译 Anima（circlestone-labs/Anima，ComfyUI 原生支持的 2B 动漫插图文生图模型）提示词，支持 Danbooru 风格标签、自然语言描述及两者混合。当用户要求为 Anima 编写 prompt、把想法/描述转成 Anima 提示词、优化或扩写 Anima 提示词，或需要推荐正向/负向提示词与生成参数时使用本 skill。无参数或信息不足时先提问澄清；生成前主动指出用户可能遗漏的点（角色外貌、画风、安全标签、版本、文字渲染、写实预期等），等待用户修改或补充后再输出。
---

# Anima Prompt

## 概述

Anima 是 CircleStone Labs 与 Comfy Org 合作的 2B 参数文生图模型，专注动漫概念、角色和画风，也能生成其他非写实插画内容，不适合写实风格。它同时接受 Danbooru 风格标签、自然语言描述以及两者的混合。

## 工作流程

1. 判断输入是否足以生成：是否有明确的画面主体（角色/物件/场景）与风格方向。信息不足或无参数调用时，先读取 [references/interview.md](references/interview.md) 并提问澄清，不要直接编造提示词。
2. 信息足够后，生成前先做“遗漏点检查”：对照 interview.md 中的检查清单，主动指出用户没提到但会影响结果的点（角色外貌、画风/艺术家、安全标签、版本选择、文字渲染、写实预期等），逐条说明原因与建议，等用户修改或确认。
3. 用户确认或补充后，读取 [references/anima-prompting.md](references/anima-prompting.md)，按完整规则组织标签顺序、质量/安全/年份标签、艺术家标签和自然语言写法。
4. 输出正向提示词；用户需要时再输出负向提示词与生成参数建议。
5. 每轮输出后主动询问是否需要调整，根据反馈迭代，而不是一次性给完就不管。

## 交互要求

- 无参数调用时：先提问。一次最多问 3-5 个关键问题，按重要性排序，问题给出选项或默认建议。
- 遗漏点提示要具体、可操作：说明为什么需要、不处理的后果，以及建议怎么做。
- 用户说“你决定”或明显不想细化时，采用合理默认并明确说明假设，不要反复追问。
- 提问和提示使用用户当前使用的语言。

## 核心规则

详细规则与示例见 references/anima-prompting.md，生成前必须读取。以下是最常用规则：

- 标签使用小写，用空格分隔，不要用下划线（唯一例外：`score_*`）。
- 标签顺序：`[quality/meta/year/safety] [1girl/1boy/1other] [character] [series] [artist] [general tags]`，每个区块内部可任意排序。
- 艺术家标签必须以 `@` 开头，例如 `@big chungus`，否则效果很弱。
- 推荐正向前缀：`masterpiece, best quality, score_7, safe, `；推荐负向：`worst quality, low quality, score_1, score_2, score_3, artist name, blurry, jpeg artifacts, chromatic aberration`（Aesthetic 版去掉 score 标签）。
- 提示词加权有效，但数值需要高于 SDXL 常用值，例如 `(chibi:2)`。
- 模型训练时使用随机标签 dropout，不需要穷举所有相关标签。
- 纯自然语言描述尽量详细，至少两句话；多角色时必须逐个描述外貌，否则模型容易混淆。

## 生成参数参考

- 分辨率：512² ~ 1536² 像素。
- Base / Aesthetic：30-50 步，CFG 4-5。
- Turbo：CFG 1，8-12 步。
- 常用 sampler：`er_sde`（默认，中性风格）、`euler_a`（柔和细线）、`dpmpp_2m_sde_gpu`（更多变）、`euler`（更有创造性，适合 Turbo/Aesthetic）。

## 资源

- `references/interview.md`：无参数时的提问清单、遗漏点检查清单与交互规则。
- `references/anima-prompting.md`：完整提示词规则、标签分类、官方示例与自然语言写法。
