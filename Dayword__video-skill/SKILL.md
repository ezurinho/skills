---
name: Dayword__video-skill
description: 用手绘涂鸦风 UI 做 30–90 秒横屏动画短片（米黄纸底、粗墨线面板、贴纸气泡、拟声字、手机预览、时间轴）。适合产品/App/AI 工具的宣传片、功能演示、片头、教程片。用户说「做个 xx 风格的宣传片」「照着这个视频做一个」「做一个功能演示动画」「做一支手绘风短片」时使用。
---

# 手绘风 UI 动画短片生成器

用一句话的视频描述，产出**同款画风**的 1080p 横屏短片：一个卡通角色在一个「手绘剪辑软件界面」里操作，把要讲的功能演出来。

模板是一个**能直接渲染的完整工程**（Remotion + 纯代码 SVG）：跑 `npx remotion render` 就能出片，
所以永远从「能跑的成片」开始改，而不是从零搭。

## 产物

| 文件 | 说明 |
|---|---|
| `<项目> 1080p.mp4` | 成片，H.264 / 30fps / 1920×1080 |
| `<项目>（无音轨）.mp4` | 无音轨版，方便后期换乐 |
| `分镜样张.jpg` | 关键帧总览，用来核对分镜 |
| `工程/` | 全部源码，可复渲 |
| `README.md` | 这个项目的换素材/换文案说明 |

## 工作流（顺序不要跳）

1. **需求问询**（最多 4 个问题，一次问完）：画幅/时长、要讲的功能点（3–5 条）、
   品牌名与角色名、有没有指定参照视频或参考图。**没确认前不要动工程。**
2. **写分镜表**：按 120BPM 把时间切成段落，每段一件事（见 `references/05-timing.md`）。
3. **搭工程**：复制 `template/` → `<输出目录>/工程/`，跑 `python scripts/setup.py` 装字体纹理，
   `npm i`（或复用已有 node_modules），先渲染一次确认基线能跑。
4. **改素材**：新插画写在 `src/art/Illust*.tsx`，注册到 `MediaLibrary` 的 `SCENES` 与 `ASSETS`（见 `04-assets.md`）。
5. **改剧情**：`src/timing.ts` 定事件时间，`src/scenes/*` 演动作，`src/Promo.tsx` 排镜头与音频。
6. **先出静帧再渲全片**：`node scripts/stills.mjs <秒数...>` 逐段核对，再 `remotion render`。
7. **自检 + 交付**：`python scripts/verify.py`（参数/音轨/黑帧）、`python scripts/deliver.py`。

## 三条铁律

- **纯代码绘制**：所有画面都是 SVG/CSS/Canvas，不引入位图素材，不用参考片的任何素材；字体除外。
- **卡点**：默认 120BPM（一拍 0.5s、一小节 2s），所有剪辑点落在拍点或半拍上。
- **先静帧后全片**：一次静帧几十秒，一次全片十几分钟；错误要在静帧阶段修完。

## 目录

```
video-skill/
├── SKILL.md               ← 你正在读的入口
├── README.md              ← GitHub 首页说明
├── template/              ← 可直接渲染的 Remotion 工程（改这个）
│   ├── src/config.ts      ← 品牌/文案总开关
│   ├── src/timing.ts      ← 事件时间
│   ├── src/timing2.ts     ← 第二幕事件时间
│   ├── src/lib/theme.ts   ← 色板与字体
│   ├── src/art/           ← 插画、贴纸、角色
│   ├── src/ui/            ← 界面零件（面板/手机/时间轴/素材库）
│   ├── src/scenes/        ← 分镜与剧情
│   └── scripts/           ← 建环境、出图、自检、交付
├── references/            ← 按需读，不要一次全读
├── preview/               ← 成品参考图
└── template/scripts/setup.py  ← 一键装字体/纸纹
```

## 参考文件（按需加载）

| 文件 | 什么时候读 |
|---|---|
| `references/01-workflow.md` | 开工第一件事：问询清单、分镜模板、验收标准 |
| `references/02-style-guide.md` | 定色板、字体、线宽、贴纸与拟声字规范 |
| `references/03-ui-kit.md` | 用现成组件（Panel/Phone/Timeline/MediaLibrary/Inspector/贴纸） |
| `references/04-assets.md` | 要新画插画或角色的时候 |
| `references/05-timing.md` | 排时间轴、写事件表、写运镜 |
| `references/06-audio.md` | 接 BGM、生成音效、混音与响度 |
| `references/07-render.md` | 装环境、渲染命令、常见参数 |
| `references/08-troubleshooting.md` | 报错、崩溃、字体/浏览器/TMP 问题 |
| `references/09-example-60s.md` | 想看一条完整成片的真实分镜（60 秒范例） |

## 不要做

- 不要跳过需求问询直接做。
- 不要把 `node_modules/`、`out/`、字体文件、音频文件提交进仓库。
- 不要在 `public/` 里塞版权不明的图；所有画面自己画。
- 不要在没跑静帧的情况下直接渲染全片。
