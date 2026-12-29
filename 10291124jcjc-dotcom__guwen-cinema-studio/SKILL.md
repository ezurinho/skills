---
name: 10291124jcjc-dotcom__guwen-cinema-studio
description: 电影感 4:3 AI 古文微电影全流程制作 Skill（深度拆解对标抖音爆款号「陪宝贝磨耳朵」39 作品 134 万粉、合集破 9,000 万播放打法，并经《陋室铭》《记承天寺夜游》3 分钟完整版实测跑通）：采用「历史序幕 + 单镜慢呼吸连贯长镜头 + Google Flow 原生尾帧保存快照接力 + 角色声线锁（支持真实童声/文人原生宋音对白）+ 一条不中断古琴箫声连续配乐 + 零成本复用画面双语全文速记 + 渐显金框中考考点尾卡 + 统一杂志风封面」。原生支持「双后端」：1）内置浏览器操控 Google Flow（Nano Banana 2.1 + Omni 1.2 Flash，含零上传原生快照尾帧接力）；2）直连 Gemini Image + Omni 1.2 Flash API（scripts/omni_api_runner.py，含自动末帧提取接力）。内置免费本地旁白与古风电影配乐合成器、层次化极速 xfade 剪辑母带工具、6 套初中必背古文完整分镜蓝图与 10 条实测防跳切/避坑铁律。用户说「做一条古文微电影」「把文言文拍成 AI 短片」「陪宝贝磨耳朵同款」「中小学课本文言文视频」「古诗文动画速记」时使用，哪怕没提 Skill 名字。End-to-end 4:3 Cinematic Classical Chinese AI Short Film Studio (single-take anti-jump pacing, native Flow snapshot last-frame chaining, locked character voice profiles, uninterrupted guqin/xiao score with fast sidechain ducking, zero-cost dual-subtitle recitation, progressive exam study card, and editorial magazine cover).
---

# Guwen Cinema Studio · 电影感 AI 古文微电影全流程 Skill

本 Skill 基于对抖音古文赛道头部标杆号（39 条作品涨粉 134.2 万、单合集播放 9,017 万）的逐帧拆解，并结合我们实拍迭代《陋室铭》与《记承天寺夜游》（3 分 17 秒完整电影版）踩出来的全部工程教训提炼而成，专门批量生产**不跳切、不割裂、角色声线稳定、自带全文速记与中考考点尾卡**的 `1440×1080`（4:3 复古电影画幅）AI 古文微电影。

---

## 0. 开工前先确认 3 件事

1. **用中文与用户沟通**。
2. **先定课文篇目与成片篇幅**：
   - 问用户要拍哪篇中小学文言文/古诗词；没想好就直接从 [`templates/lesson_blueprints.json`](templates/lesson_blueprints.json) 推 3 篇高需求必背篇目（`记承天寺夜游` / `陋室铭` / `小石潭记` / `岳阳楼记` / `桃花源记` / `与朱元思书`）。
   - **精简版（约 1 分 45 秒）**：正文 8 镜 + 全文双语速记（适合快速试水）。
   - **完整电影版（推荐，约 3 分钟–3 分半）**：Act 0 历史背景序幕（4 镜）+ Act 1–3 正文慢拍长镜（10–12 镜）+ Part 2 零新增镜头成本全文双语速记 + Part 3 渐显金框中考核心考点尾卡。
3. **先定画面生成后端（二选一，用户没说直接问）**：
   - **后端 A（内置浏览器操控 Google Flow，推荐无 API Key 用户）**：在已登录 Chrome 的 Google Flow 中用 `Nano Banana 2.1` + `Omni 1.2 Flash` 跑通人物/场景母图、长镜视频与**原生尾帧「保存快照 → 生成动画」零上传无缝接力**，详见 [`references/flow_browser_sop.md`](references/flow_browser_sop.md)。
   - **后端 B（直连 Gemini Image + Omni 1.2 Flash API，适合全自动批量生产）**：配置 `GEMINI_API_KEY` 后用 `scripts/omni_api_runner.py` 一键生成母图、自动抽末帧接力并批量出片，详见 [`references/api_omni_guide.md`](references/api_omni_guide.md)。

> 必备本地依赖：Python 3.10+、`pip install edge-tts numpy scipy opencv-python pillow`（若走 API 后端再加 `google-genai`），以及命令行可用的 `ffmpeg` / `ffprobe`。

---

## 1. 铁律总纲：根治 AI 古文短片「跳切割裂」的 5 条法则

详细实测拆解与踩坑记录见 [`references/forensics_and_script_architecture.md`](references/forensics_and_script_architecture.md) 与 [`references/pitfalls_and_fixes.md`](references/pitfalls_and_fixes.md)：

1. **一条 10 秒视频只拍「一个慢呼吸长镜头」，严禁 MTV 式乱切**：
   - 早期把 3–4 个机位塞进 10 秒 Omni 提示词，会导致每秒 2–3 次闪切、人物瞬间换脸。
   - **铁律**：每条 10 秒视频只写**单一机位、单一缓慢运镜**（如 `ONE continuous uncut slow 10-second Steadicam tracking shot, NO internal cuts, NO montage`），画面像纪录片一样稳稳呼吸。
2. **能用「同一时空 + 尾帧接力」，绝不硬切 8 个毫不相干的场景**：
   - 正文尽量锁定**同一光影基调**（如《记承天寺夜游》全篇银白秋月夜）；需要连续推进的相邻两镜（如步入庭院 → 满地月影、金句抒怀 → 航拍升月），使用**尾帧接力**：
     - 后端 A（Flow）：在视频编辑页把进度条拖到最后一帧 `0:10`，点原生 **`保存快照`** → 切 **`生成动画`** 把快照放入 **`开始`** 框（`结束`留空），零上传达成像素级首尾无缝接力！
     - 后端 B（API）：在清单里写 `"chain_from_clip": "CLIP_05"`，`omni_api_runner.py` 自动抽取前一条视频末帧作为首帧参考。
3. **人物三视图 + 居中安全 4:3 构图 + 角色声线卡锁死**：
   - 先做第 1 层干净资产（主要人物三视图、核心场景图、关键道具图），再出视频，绝不混入多套冲突参考。
   - Omni 视频只支持 `16:9` / `9:16`，成片走经典复古 `4:3`（`1440×1080`）：所有 16:9 视频提示词必须加**居中构图锁**（核心人物与动作落在中间 75% 区域），后期无损居中裁成 `4:3`。
   - **原生对白镜头必须锁死角色声线卡**（尤其小孩角色必须显式写 `authentic bright high-pitched 10-year-old Chinese boy child voice, STRICTLY child timbre, NEVER adult`），同一角色跨镜原样粘贴同一段英文声线描述；非对白镜头一律写 `NO speech, NO talking, NO background music`。
4. **一条不中断的古风电影配乐做「声学胶水」**：
   - 严禁让每条 AI 视频各唱各的配乐！所有非对白镜头只留轻微环境底噪，全程由本地 `scripts/build_audio.py` 合成的一条贯穿始终的**古琴 + 竹箫 + 低音大提琴**电影配乐托底，旁白与角色原生对白出现时通过 `uniform_filter1d` 自动丝滑闪避，彻底消除切镜断层感。
5. **零额外镜头成本「双语全文速记」+ 渐显金框「中考考点尾卡」**：
   - Part 2 全文朗诵不花一分钱新生成视频，直接复用 Part 1 最惊艳的 5–7 段高光画面，叠加**上白大字古文原文 + 下金中字白话译文**双行字幕。
   - Part 3 截取片尾空镜做毛玻璃暗化 + 古典双金边框，配 18–25 秒渐显式「中考核心考点速记」，把收藏率和完播率拉满。

---

## 2. 五阶段工业化执行 SOP（含 3 道强制质量门禁）

开工时在项目目录复制 [`templates/project_manifest.example.json`](templates/project_manifest.example.json) 改写为当前课文的 `project_manifest.json`。

### Stage 1：定剧本结构 + 一次性生成本地音频与配乐（`build/`）
```bash
# 生成旁白、全文双语速记朗诵 + 时间轴 JSON、中考考点尾卡配音、贯穿全片的古风电影配乐
python scripts/build_audio.py project_manifest.json

# 若用外部真人录音 / MiniMax / CosyVoice，把 N01.wav 等放入目录直接导入：
python scripts/build_audio.py project_manifest.json --narration-dir audio/narration
```
- **门禁 1（听审防错字！）**：用 `read_file` 试听 `build/part2_recitation.wav` 和 `build/exam_summary.wav`，确认**零多音字读错、零课本常识口误**（如“藻荇(xìng)”、“不着一个‘月’字”绝不能误写成“影”字），再进入画面生成！

### Stage 2：第一层视觉资产圣经（`assets/`）
- 生成 2 张角色三视图（`CHAR_01`、`CHAR_02`）+ 2–3 张核心场景锚点图（`SCENE_01`、`SCENE_02`）+ 封面主图（可直接复用最出片场景或单独生成 `3:4` 竖版主视觉）。
- 后端 A 按 [`references/flow_browser_sop.md`](references/flow_browser_sop.md) 用 `Nano Banana 2.1` 出图；后端 B 跑 `python scripts/omni_api_runner.py project_manifest.json --stage assets`。
- **门禁 2**：用 `read_file` 逐张验收，确认朝代服饰考据准确（宋代襥头/东坡巾、圆领襕衫、素雅青灰道袍等，绝不出现清代辫子或网游仙侠塑料盔甲）、画风统一写实电影胶片感、零乱码文字。

### Stage 3：第二层（可选）按剧情定制分镜图 + 第三层慢呼吸长镜视频（`clips/`）
- **选配分镜图**：关键转场或复杂调度段落，可单独画 1 张贴合该段剧情的分镜静帧图（不强求硬塞固定宫格数，完全按剧情需要），先验构图再出视频。
- **逐镜生成视频（10 秒单镜慢呼吸）**：
  - 后端 A：按 [`references/flow_browser_sop.md`](references/flow_browser_sop.md) 在 Flow 用 `Omni 1.2 Flash` 720p 打样 → 验片 → 1080p 下载；需要像素级无缝推进的相邻镜头，务必用 Flow 原生 **`保存快照` → `生成动画` 首帧**。
  - 后端 B：跑 `python scripts/omni_api_runner.py project_manifest.json --stage videos --resolution 1080p`（自动识别 `chain_from_clip` 抽取前镜末帧接力）。
- **门禁 3**：每 4–5 条视频拉一次抽帧拼图（或用 `read_file` 审看关键帧 + 听审对白片段），确认无换脸、无穿帮字幕、对白音色与年龄性别完全匹配，不合格单条重抽。

### Stage 4：本地层次化极速剪辑、母带混音与字幕烧录（`output/`）
```bash
# 一键完成：16:9 居中裁 4:3 + 层次化丝滑 xfade 溶叠 + 原生对白与旁白混音
# + O(N) 极速古风配乐闪避 + 书法片头 + 双语全文速记 + 渐显考点尾卡 + -13.2 LUFS 母带 + QA 拼图
python scripts/assemble_guwen_film.py project_manifest.json -o output/final_4x3.mp4
```

### Stage 5：统一「故事说古文」杂志封面合成 + 最终音画双检
```bash
# 生成 3:4 主页统一杂志封面（可加 --also-4x3 同时输出 4:3 横版封面）
python scripts/generate_cover.py project_manifest.json -o output/cover_3x4.jpg --also-4x3
```
- **最终交付门禁**：
  1. 用 `read_file` 逐格审查 `output/final_4x3_qa.jpg`（核对片头书法、正片字幕不遮脸、双语速记上白下金清晰、考点金框排版端正）与 `output/cover_3x4.jpg`；
  2. 核对终端输出的 `ebur128` 综合响度位于 **`-12.0` 至 `-14.5 LUFS`** 电影级耐听区间，且编码为全平台兼容的 `H.264 High L4.1 + AAC-LC 48kHz stereo + faststart`；
  3. 交付最终成片 `.mp4`、杂志封面 `.jpg`，以及配套抖音/视频号/X 发布标题与标签。

---

## 3. 脚本与文档速查

- [`scripts/build_audio.py`](scripts/build_audio.py)：Stage 1 旁白、全文朗诵 + 双语时间轴、考点口播、以及贯穿全片的古琴/竹箫/大提琴电影配乐合成器（支持外部真人/AI 音频目录导入）
- [`scripts/omni_api_runner.py`](scripts/omni_api_runner.py)：Stage 2/3 Gemini Image + Omni 1.2 Flash API 批量执行器（内置居中 4:3 护栏、自动末帧抽帧接力 `chain_from_clip`、角色声线锁与禁声锁）
- [`scripts/assemble_guwen_film.py`](scripts/assemble_guwen_film.py)：Stage 4 层次化 5 路 `xfade` 极速剪辑、O(N) `uniform_filter1d` 配乐自动闪避、书法片头、双语速记字幕、渐显中考考点金框尾卡、`-13.2 LUFS` 母带与 QA 抽帧表一键生成器
- [`scripts/generate_cover.py`](scripts/generate_cover.py)：Stage 5 统一「故事说古文」杂志风封面生成器（支持 `3:4` 竖版主页格 + `4:3` 横版双出）
- [`scripts/extract_last_frame.py`](scripts/extract_last_frame.py)：视频精准末帧提取工具（供 API 接力与人工核验）
- [`references/forensics_and_script_architecture.md`](references/forensics_and_script_architecture.md)：百万粉古文号拆解与 3 段式电影剧本模板
- [`references/visual_bible_and_voice_lock.md`](references/visual_bible_and_voice_lock.md)：第 1 层资产圣经、居中 4:3 构图法、单镜慢拍提示词与角色声线锁（含童声锁）
- [`references/flow_browser_sop.md`](references/flow_browser_sop.md)：后端 A Google Flow 浏览器实操 SOP（含原生「保存快照 → 首帧动画」零上传无缝接力）
- [`references/api_omni_guide.md`](references/api_omni_guide.md)：后端 B Gemini Image + Omni 1.2 Flash API 接入指南
- [`references/pitfalls_and_fixes.md`](references/pitfalls_and_fixes.md)：10 条两部实测片踩出来的防跳切、声画与工程避坑铁律
- [`templates/project_manifest.example.json`](templates/project_manifest.example.json)：可直接跑通的《记承天寺夜游》3 分钟完整电影版工程清单
- [`templates/lesson_blueprints.json`](templates/lesson_blueprints.json)：6 套初中必背古文现成电影蓝图（含声线卡、单镜慢拍分场与中考核心考点）
