---
name: sensory-render-verify
description: >-
  【主动必执·交付前渲染与视听检查】交付网页 UI、3D/WebGL 画布、PDF、图片、macOS 界面或音视频成品前自动执行。含亮度标准差检查、pdf-press 逐页看图、3D 三级门禁与音视频指标核验。
---

# Sensory Render Verify — 交付前渲染与视听检查（主动必执）

> **触发属性：主动必执（Proactive / Mandatory Gatekeeper）**
> 无需用户点名。凡是做给人看、给人听的成果（网页、3D 画布、PDF/Word/PPT 文档、macOS 界面、图表、修图、音视频），**绝不能因为代码没报错、命令返回 0 就直接汇报“已完成”**（防事故 004 / 007 / 008）。交付前必须主动走完以下四步。

## 1. 强制检查流程

```text
[0. 前置空间/布局断言 (0.2s)] ──► [1. 渲染转图/抽样] ──► [2. 跑数值指标] ──► [3. 全图 + 1:1 局部特写看图] ──► [4. 当场修好重看]
```

任何一步没过，状态就是 `UNVERIFIED`，当场修好确认后再交付给用户。

### 通用四条防错底线（跨 3D / 网页 / PDF / 修图 / 桌面 UI / 音视频全部生效）
1. **能 0.2 秒算出来的空间错，绝不等渲染完靠肉眼挑刺**：启动慢渲染（Blender Cycles、视频合成、长文档出图）前，先跑代码级几何/布局断言——3D 用 `evaluated` 渲染态包围盒查接地悬空、穿模与附属件包覆，再跑 1 秒 `BLENDER_WORKBENCH` 快拍查弧面贴合；Web/UI 用 `getBoundingClientRect()` 查按钮遮挡与溢出；桌面画布先导控件树查坐标重合。
2. **禁止只看全图缩略版（强制 1:1 局部特写）**：全图缩放会吃掉帽檐漏缝、小字重影、边框错位和肩缝折痕。凡主体在全图占比 $< 30\%$ 或含精细接缝/密集小字/核心交互控件，必须额外输出或裁切 **1:1 局部特写图**（如 3D 的 `geo_head_closeup.png` / `closeup_head.png` / `closeup_feet.png`、UI 局部高分截屏、PDF 公式区放大），再用 `read_file` 亲眼核验。
3. **有参考基准时强制“左右 1:1 拼图对照”**：孤立看自己的成品图容易大脑自动脑补合理性。凡复刻电影剧照、参考海报、目标 UI 或精修对比，必须把**参考基准图与成品图拼成左右 1:1 对比图**（如 `lookdev_gate.py --ref` 或 Pillow 拼接）再一起用 `read_file` 审查光比、比例与自然度。
4. **机械指标全绿 $\neq$ 体验合格（Accident 011 反假绿灯铁律）**：零 `pageerror`、亮度 $\sigma > 2.0$、Draw Call 达标、`-14/-16 LUFS` 过关、100 条 E2E 全绿，只证明“程序没崩”，不代表“好看、好用、好玩”。看图/试听/试玩时必须跳出工程师视角直面真实观感——Web 查是否仍像换皮模板、3D/游戏查光影是否灰平发雾/资产是否稀疏/操控是否发木、视频/音频查节奏是否沉闷。一旦大方向不对，立刻停手重定方案或向用户摊牌，严禁在烂地基上靠刷微调和补测试交差。

## 2. 各类成果的具体检查指标

### A. 网页、3D 游戏与 Canvas/WebGL（防黑屏、防文字遮挡与排版破绽）
1. **真机加载 + 报错/样式探针 + 亮度标准差计算**：
   在 Playwright / Headless Chrome 里打开真实页面，检查四件事：
   - `pageerror` 和未捕获的 `console.error` 数量为 `0`；
   - **字体与排版 DOM 探针**：断言 `[...document.fonts].every(f => f.status !== 'error')`（无字体跨域加载失败）、`document.documentElement.scrollWidth <= document.documentElement.clientWidth`（无意外横向滚动条溢出），且未违规使用 `#6366f1` / `#8b5cf6` 蓝紫渐变或中文标题负字距；
   - 截取桌面端（如 `1440x900`）和移动端（`390x844`）PNG；
   - **非黑屏/非白屏检查**：算截图的 RGB 均值与标准差（如果均值 $< 5$ 或标准差 $\sigma \le 2.0$，说明是黑屏或纯色死屏，严禁交付）。
2. **用 `read_file` 看截图**：
   检查按钮文字有没有折行、浮层有没有挡住主画面、滚动条是否截断、深浅色对比是否看得清。

### B. PDF、文档与讲义试卷（防乱码、防跨字体混拼、防铁窗格与半空页）
1. **用 `pdf-press` 编译并调用 macOS `PDFKit` 逐页导出 2x PNG**（见 [`pdf-typesetting-master`](../pdf-typesetting-master/SKILL.md)，禁用只转第 1 页的 `qlmanage`）：
   ```bash
   pdf-press input.html target.pdf
   # 对已有 PDF 直接逐页转图并审计空间填充率（输出到 /tmp/pdf_preview/）：
   pdf-press target.pdf
   ```
2. **用 `read_file` 逐页看图**：
   每一页都看一遍，检查同一句与行内公式内无跨字体跳变（允许经典结构性字体搭配）、表格是否为干净轻线表（非试卷零四框铁窗格）、无脏灰框/粗彩左条/虚线/孤尾页、公式与图注无孤字折行或重叠。

### C. 视频与音频成品（防黑边、防 HDR 发灰、防切丢尾音与字幕错位，Accident 010）
1. **检查画幅、原生帧率、PTS 连续性、色彩空间与多节点预览**：
   ```bash
   # 1. 核对分辨率、帧率、色彩空间（Rec.709）及音视频流各自时长（|V_dur - A_dur| < 0.04s）
   ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,color_space,color_transfer,duration -of default=noprint_wrappers=1 output.mp4
   # 2. 抽取 4x2 跨时间轴预览图并用 read_file 查看有无黑边、切头、原生 UI 残留或画面变形；含小角标/卡片时额外切 1:1 局部特写看锐度
   ffmpeg -y -i output.mp4 -vf "fps=1/2,scale=360:-1,tile=4x2" -frames:v 1 /tmp/video_contact_sheet.jpg
   ```
2. **检查响度、剪辑切点串联听检与烧录字幕同步**：
   - 用 `ebur128` 检查整体响度（短视频 `-14 LUFS` / 播客讲道 `-16 LUFS`）和真峰值（True Peak $\le -1.0\text{ dBFS}$）；
   - **切点与片尾必用 `read_file` 真听**：凡做过多处气口/口癖精剪或片尾卡点收束，必须导出**全部切点串联听检带**及**片尾收束段音频**用 `read_file` 亲耳核验，确认无弱尾音截断（如 `-ty / -ll`）、无“咯噔”硬接、无歌词渗入；
   - **烧录字幕核验**：经多次剪辑或变速的成片，抽检前/中/后多处时间点比对画面烧录字幕、`.srt` 与实际口播，确认时间零漂移且已删口癖词同步从画面字幕剔除。

### D. 桌面原生应用与画布界面
1. 对应用窗口截取实际渲染画面（如 macOS `screencapture` 或桌面自动化工具）并用 `read_file` 查看窗口实际长相；
2. 配合 Accessibility / 控件树工具核对控件状态与全局元素数量（如 6 张图 + 6 段图注 = 12 个元素都在，零重叠、零残留选中框），确认符合对应平台设计规范（如 Apple HIG 单色 SF Symbols、无彩色 Emoji 堆砌）。

### E. 3D / Blender 多镜头场景渐进看图门禁（Accident 009）
严禁跳过中间预览直接渲染整片或一次堆完所有镜头再返工，必须按四级顺序推进并逐级用 `read_file` 肉眼确认：
0. **0.2 秒空间断言 + 1 秒 Workbench 几何快拍**：进 Cycles 慢渲染前，先跑 `lookdev_gate.py --ground-z <Z> --fast-geo`，0.2 秒拦截悬空/浮帽/偏心，并用 1 秒 `BLENDER_WORKBENCH` MatCap+Cavity 出 `geo_front.png`、`geo_side.png`、`geo_head_closeup.png`、`geo_feet_closeup.png` 肉眼确认弧面贴合与零穿模；
1. **单资产材质与 1:1 特写门禁**：几何确认零穿帮后，再出材质特写与 `--ref` 左右对比图（`compare_vs_ref.png`），核对轮廓剪影、光比反差与皮肤/布料质感；
2. **贴图与材质门禁**：贴图/徽标生成后即用 `read_file` 核对文字正反、UV `CLIP/REPEAT` 边界与金属/透明材质无黑块；
3. **镜头关键帧门禁**：合进多镜头场景后，先用单帧/抽样列表（如 `--keyframes`）渲染每个机位的 1 张代表帧并逐张用 `read_file` 检查机位、遮挡、穿帮与亮度分布（$\sigma > 2.0$）；任一级不过门禁，原地修好再写下一段或开全量渲染。
