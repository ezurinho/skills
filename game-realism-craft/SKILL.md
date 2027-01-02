---
name: game-realism-craft
description: 【被动触发·写实游戏与WebGL渲染工艺】编写 Three.js / WebGL / WebGPU 3D 网页或 Godot / Unity / Unreal 写实游戏时激活。禁止裸基本体加泛光冒充成品，串联真实资产库、HDRI 环境光、PBR 物理材质、ACES/AgX 色调映射与 10 项视觉评分门禁。
---

# Game Realism Craft — 写实游戏与 WebGL 实时渲染工艺（被动触发）

> 提炼整合自 [`majidmanzarpour/threejs-game-skills`](https://github.com/majidmanzarpour/threejs-game-skills)（`threejs-aaa-graphics-builder`）与 [`CloudAI-X/threejs-skills`](https://github.com/CloudAI-X/threejs-skills)（r186+ `materials` / `lighting` / `textures` / `postprocessing` / `asset-pipeline`）。
> **核心铁律：泛光（Bloom）与迷雾绝不能把简陋方块变成大作。必须严格按“实形结构 $\rightarrow$ PBR 材质 $\rightarrow$ 物理布光与环境反射 $\rightarrow$ 克制后期”顺序推进。**

---

## 配套参考索引（按阶段按需读取）

| 参考文档 | 何时读取 |
| :--- | :--- |
| [`threejs-pbr-lighting-r186.md`](./references/threejs-pbr-lighting-r186.md) | 编写 Three.js r186+ WebGL/WebGPU 渲染器、HDRI 环境光、PBR 材质配方、阴影调参、后期管线、`onBeforeCompile` 着色器与新版 API 避坑 |
| [`aaa-visual-scorecard.md`](./references/aaa-visual-scorecard.md) | 规划游戏画面层级、做视觉自检、控制桌面/移动端渲染预算、设计模块化工件与 10 项 0–3 分视觉验收 |
| [`realtime-asset-sources.md`](./references/realtime-asset-sources.md) | 检索拉取 Poly Haven / ambientCG / Sketchfab / Mixamo / Fab / Freesound 写实素材，或用 `gltf-transform` 压缩优化 GLB 资产 |

---

## 0. 先定对路线与 30 秒核心切片（Accident 011 硬纪律）

动工前先守住三条防返工与防烧额度铁律：
1. **严禁对强视觉、强手感游戏直接上 `/teamwork` 通宵盲跑**：多智能体瀑布流会自发把 80% 算力烧在写几千行 Mock/E2E 测试和修无关边缘指标上。必须先单线做一个 **200–300 米 / 30 秒可玩核心切片（Vertical Slice）**——只聚焦核心光影反差、成片资产密度、最爽的操控与镜头手感，让用户亲眼看图并试玩 30 秒确认味儿对了，才允许铺完整地图和补自动化测试。
2. **核心切片未获确认前，禁止编写大套 E2E / Mock 测试**：测试代码量不得反超核心玩法与渲染代码；自动化检查只管“不报错、不黑屏”，绝不能用来证明画面好看或手感好玩。
3. **浏览器 WebGL 与原生引擎实事求是分流**：
   - 在浏览器 Three.js / WebGL 里，**禁止拿 4 层数学噪点山 + 浓白雾 + 1 棵稀疏树硬伪装 *Steep* 级照片写实大雪山**。浏览器路线优先选**高反差清晰风格化或紧凑高密场景**（如 *Lonely Mountains: Snow Riders* 的斜射暖阳 + 深冷蓝阴影 + 成片厚实松林 + 跳台滚坡强节奏）。
   - 若用户明确追求照片级开放大地形与实景植被，直接建议使用本机原生引擎（如免费轻量的 Godot 4，或 Unity / Unreal 5）配 Fab / Poly Haven 实景扫描资产。

---

## 1. 资产优先路线（消灭“代码拼乐高”与“稀疏牙签树”）

写游戏主循环前，先区分哪些必须用外部真实资产、哪些用程序化工件：

1. **主角、载具、武器、写实植被与关键地标**：优先从 [`realtime-asset-sources.md`](./references/realtime-asset-sources.md) 拉取现成 CC0/扫描模型（Poly Haven / ambientCG / Sketchfab / Fab / Mixamo），或用图生 3D 工具（Tripo3D / Meshy）生成带 PBR 贴图的 `.glb`；入引擎前统一核验米制尺度、朝向、原点落地、独立碰撞体（Collision Proxy）并用 `gltf-transform` 压包。
2. **禁止稀疏单资产硬撑大地图**：植被与岩石必须成片成群布置（多尺度/多朝向/积雪与地表色融合），赛道或关卡两侧形成清晰的高速掠过参照带；每 100–150 米必须有明确地形节奏变化与视觉地标（跳台、滚坡、窄道、岩壁、桥梁或建筑群），严禁 1 公里光秃秃单调凹槽上稀拉拉插几十棵树。
3. **操控手感优先于纸面物理公式**：物理参数为“好玩、跟手”服务，严禁照抄教科书公式导致低速转不动、系统跟玩家抢方向、或高速轻微失误就强制摔倒停顿；必须做出即时转向响应、深压立刃/漂移回弹加速、近景高速参照物与粒子/音效/镜头震动反馈。

---

## 2. 实时写实四件套（缺一即发塑）

无论用 Three.js、Godot 4、Unity 还是 Unreal 5，启动渲染后第一步立刻锁死以下四项：

| 写实环节 | Three.js (r186+) 标配 | Godot 4 / Unity / Unreal 对应 | 常见塑料感元凶 |
| :--- | :--- | :--- | :--- |
| **1. 物理环境反射 (IBL)** | `HDRLoader` 载入 Poly Haven HDRI 并设 `EquirectangularReflectionMapping` 赋给 `scene.environment`；无图时用 `PMREMGenerator` + `RoomEnvironment()` | Godot `WorldEnvironment` + `PanoramaSkyMaterial`；Unity Reflection Probe + Skybox HDRI；UE `SkyLight` Real Time Capture | 只放 `AmbientLight` + `DirectionalLight`，金属和漆面没有环境反射显得死灰发闷 |
| **2. PBR 贴图与色彩空间** | 颜色图（`map`/`emissiveMap`）设 `SRGBColorSpace`；数据图（`roughnessMap`/`normalMap`/`metalnessMap`/`aoMap`）保持 `NoColorSpace` | 严格区分 Albedo (sRGB) 与 Roughness/Normal/ORM (Linear)；按角色区分粗哑橡胶、拉丝金属、清漆、织物 | 颜色贴图忘设 sRGB 发白发灰；全场景共用单一均匀 `roughness: 0.5` 纯色材质 |
| **3. 电影色调映射** | `renderer.outputColorSpace = THREE.SRGBColorSpace` + `ACESFilmicToneMapping`（或 `AgX`），接 `EffectComposer` 时末尾必放 `OutputPass` | Godot `AgX` / `ACES`；Unity Post-Processing ACES；UE 默认 ACES Filmic | 默认线性直出导致高光死白过曝、暗部死黑 |
| **4. 阴影接地与克制后期** | `PCFShadowMap` + 紧贴场景的阴影视锥 + 调好 `normalBias`/`bias`；小道具补径向渐变接触影（Contact Shadow）；`UnrealBloomPass` 阈值 $\ge 0.85$ 只作用于自发光 | 开启软阴影与 SSAO/接触影；Bloom 仅高于 1.0 阈值触发，禁用全局强泛光 | 物体悬空无接触暗影、阴影锯齿粉刺、全屏糊一层强 Bloom |

---

## 3. 场景架构与性能预算底线

- **模块化拆分**：把材质角色库（`MaterialLibrary`）、程序化贴图与贴花（`ProceduralTextures`）、模型工厂（`Hero/Obstacle/WorldPropKit`）、布光（`LightingRig`）、后期管线（`RenderPipeline`）与性能探针（`QualityDiagnostics`）分开维护，避免单文件堆成一锅粥。
- **共享材质角色而非临时乱配色**：全项目统一维护 `bodyPrimary`、`bodySecondary`、`trim`、`hazard`、`reward`、`glass`、`emissiveSignal`、`groundContact`、`decalDark` 等命名材质，并让 HUD 信号色与场景信号色保持同源。
- **桌面 / 移动端预算红线**：桌面端实玩最重视角控制在 `draw calls <= 300`、`triangles <= 750k`、`shadow-casting lights <= 2`、`DPR <= 2`；移动端减半（完整预算表见 [`aaa-visual-scorecard.md`](./references/aaa-visual-scorecard.md)）。API Key 与临时生成链接严禁写进前端运行代码。

---

## 4. 交付前实玩验收（协同 `sensory-render-verify`）

1. **必须截实玩画面，不拿静态标题页充数**：启动真实页面并用 Playwright / 浏览器截取实玩中状态（桌面端 + 移动端视口），确认 `pageerror === 0` 且亮度标准差 $\sigma > 2.0$。
2. **跑 10 项视觉评分卡并记录渲染诊断**：对照 [`aaa-visual-scorecard.md`](./references/aaa-visual-scorecard.md) 逐项自评（艺术方向、主角、障碍、交互物、世界层次、材质贴图、光照渲染、事件 VFX、游戏 HUD、性能数据），输出 `renderer.info` 真实读数。
3. **命中一票否决立刻返工**：若主角仍是裸基本体加泛光、HUD 是丑陋的调试卡片框、界面遮挡游玩路径、或靠黑雾和强泛光掩盖空场景，判定不达标，原地修完重新截实玩图核验。
