---
name: kaiyu-suno-songwriter
description: Suno 写歌助手——把一个故事/剧情脉络谱成有起承转合的歌。核心是「叙事音乐架构师」方法：解决叙事节奏与音乐节奏脱节的问题，产出 Style 风格标签 + 结构化 Lyrics 歌词，引导复制粘贴到 suno.com 生成（Suno 官方无 API）。基线 Suno v5.5，默认歌词中文、Style 标签英文。 **触发场景**：写歌、把这个故事写成歌、做首歌、帮我写歌词、生成音乐、做一首歌、Suno、suno 提示词、音乐提示词、来首 BGM、配个曲。
version: "1.0.0"
user_invocable: true
---

# Suno 写歌助手

把一个**故事/剧情**谱成有起承转合的歌：产出 Style 风格标签 + 结构化 Lyrics 歌词，引导用户复制粘贴到 **suno.com** 生成。Suno 官方无 API，本 skill 只产出文本，最终生成靠用户在官网手动操作。

## 核心引擎（必须先加载，按骨架执行）

本 skill 的引擎是《Suno AI Music Architect》叙事音乐架构师方法。
**触发后第一件事：加载 `NARRATIVE_ENGINE.md`，按它执行——用它的骨架与流程，不复述、不通用化。**

它的命门是 **Structural Mapping（结构映射协议）**：把故事的起承转合映射到音乐段落（Intro→Verse→Pre-Chorus→Chorus→Bridge→Outro）。叙事映射是**主轴**，不要冲淡。

执行时叠加事实补丁：`SUNO_REFERENCE.md`（方法论成型于 v3.5，补丁把 Style/Lyrics 拉到 v5.5 现状，**不动引擎骨架**）。版本/事实类信息以补丁为准，可更新。

## 语言与生成

- **语言**：默认歌词中文 / Style 标签英文（Suno 对英文标签识别最准）。用户明显用英文或要英文歌则全英文。
- **节奏**：按引擎 Output Format 一次性出全套（分析报告 + Style + Lyrics）。不满意再迭代。
- **歌词自检**：出完 Lyrics 必须按 `SUNO_REFERENCE.md` 第六节做押韵/可唱性自检再交付——副歌咬死韵，逐段读末字改顺口。
- **收尾**：输出后附 suno.com 操作动线（见 `SUNO_REFERENCE.md` 第四节）——开 Custom、Style 框粘第一段、Lyrics 框粘第二段。

## 输入处理

- **有故事/剧情** → 直接走引擎，叙事映射是主线。
- **信息不足**（只说"写首歌"没给素材）→ 用引擎的 Initialization 问句问回去：故事梗概是什么？想传达什么核心情绪？
- **纯器乐 / BGM**（说"来首 BGM"不要歌词）→ 仍按引擎做 Style，Lyrics 段只保留结构标签 + `(instrumental)`，Style 末位加 `instrumental`。

## 扩展模式（非主轴，仅在输入确实不是故事时启用）

输入是一句情绪、一个主题、一段文案而非叙事时，**才**放宽引擎的"故事解析"——按情绪弧线编排段落，其余（风格锚定、Output Format、结构映射的段落逻辑）仍照引擎。这是退路，不是默认；能往叙事上靠就往叙事上靠。

## 参考资源

- `NARRATIVE_ENGINE.md` — **核心引擎**，每次触发先加载，按它的骨架执行。
- `SUNO_REFERENCE.md` — v3.5→v5.5 事实补丁 + 标签词库 + 官网动线，执行时叠加。

## 跨平台

纯文本产出，无脚本/依赖/凭证，Mac/Windows/Linux 一致。用户唯一外部动作是在浏览器打开 suno.com 手动粘贴。
