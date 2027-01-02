# Skill Name: Terminology Normalizer for Domain Concepts

## Description
当用户提问中使用了口语化、非标准或具体实例化的术语（如“相机选择器”），但实际应匹配领域内的标准抽象概念（如“PhotoViewPicker”）时，本技能会自动检测并重写用户问题，将非标准术语替换为标准术语，同时保留原始意图，确保后续检索或生成环节能准确命中知识库。

## Trigger Conditions
- 用户问题涉及特定技术领域（如鸿蒙/Android/iOS开发、三方应用集成、系统API调用等）
- 问题中包含疑似“用户自创词”、“口语简称”、“界面元素描述”而非官方API名称
- 历史 Badcase 表明：直接使用该词检索会失败，而使用标准术语才能找到答案

## Core Capabilities
1. **术语映射**：内置或动态加载 `口语化术语 → 标准术语` 的映射表。
2. **问题重写**：在不改变用户意图的前提下，将映射后的术语替换原问题中的对应部分。
3. **扩展提示**：当存在多个可能映射时，输出一个包含标准术语的优化问题，并附带简短说明。

## Working Steps
1. **解析用户输入**：提取所有可能的名词短语或功能描述词。
2. **匹配映射规则**：对照领域知识库中的同义关系、上下位关系或场景包含关系进行匹配。
   - 例如：`相机选择器` → `PhotoViewPicker`
   - `相册选择器` → `PhotoViewPicker`
   - `分享面板` → `Share Sheet` / `Intent.ACTION_SEND`
3. **重写问题**：
   - 将原问题中的非标准词替换为标准词。
   - 保持句式、语气、辅助词不变。
   - 如果需要，可添加一句提示：“（已将‘相机选择器’标准化为官方API名称‘PhotoViewPicker’）”
4. **输出优化后的问题**：供后续 LLM 或 RAG 流程使用。

## Mapping Knowledge Base (Example for HarmonyOS / Mobile Dev)

| 用户口语术语                  | 标准概念 / API 名称                | 关系类型   |
|---------------------------|--------------------------------|--------|
| 相机选择器                   | PhotoViewPicker                | 同义关系  |
| 相册选择器                   | PhotoViewPicker                | 同义关系  |
| 图片选择器                   | PhotoViewPicker                | 同义关系  |
| 媒体选择器                   | PhotoViewPicker / MediaPicker  | 同义关系  |
| 微信分享的文件                | 三方应用分享的文件                  | 上下位关系 |
| 抖音分享的文件                | 三方应用分享的文件                  | 上下位关系 |
| 手机系统相册                 | MediaStore / 系统图库            | 同义关系  |

## Example Workflow

**原始用户问题：**
> 鸿蒙开发者中，如何使用相机选择器

**Step 1 检测到候选术语：** `相机选择器`

**Step 2 匹配映射：** `相机选择器` → `PhotoViewPicker`

**Step 3 重写问题：**
> 鸿蒙开发者中，如何使用 PhotoViewPicker

**最终输出（给下游 LLM）：**
```json
{
  "original_query": "鸿蒙开发者中，如何使用相机选择器",
  "optimized_query": "鸿蒙开发者中，如何使用 PhotoViewPicker",
  "mapping_applied": {"camera_picker": "PhotoViewPicker"},
  "note": "已将口语术语‘相机选择器’标准化为官方 API 名称 ‘PhotoViewPicker’"
}
```

## Usage Instructions for LLM
当你作为 AI 助手收到用户提问时，**首先**判断是否包含上述映射表中的口语术语。如果包含，**先执行本技能**，输出优化后的问题，然后基于优化后的问题进行检索或生成答案。如果不包含，则直接正常回答。

## Extensibility
本技能支持动态添加映射规则。用户或知识工程师可通过补充 `Mapping Knowledge Base` 中的行来扩展覆盖范围，无需修改技能逻辑。