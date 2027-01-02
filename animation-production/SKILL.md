---
name: animation-production
version: 2026.04.04
description: AI 動畫製作技能，涵蓋 2D/3D 動畫、Motion Graphics、AI 影片生成。 支援工具：Midjourney、Runway、Sora、Stable Diffusion、Blender、After Effects。 當 Peter 提到動畫、影片、Midjourney、Runway、Sora、角色、分鏡、motion graphics 時， 務必使用此技能。
last_updated: 2026-04-04T11:30:00+08:00
update_sources:
  - Runway Documentation
  - OpenAI Sora Cookbook
  - Midjourney Documentation
  - Adobe Firefly Blog
---

# 動畫製作技能

## 一、工具選擇指南

| 需求 | 推薦工具 | 備註 |
|------|----------|------|
| AI 影片生成 | Sora、Veo 3、Runway Gen-4 | Sora 對話最佳 |
| 角色一致性 | Midjourney + --cref | 搭配 LoRA 更穩定 |
| Motion Graphics | Hera、After Effects + Firefly | |
| 3D 動畫 | Blender + MCP | Peter 熟悉 |
| 圖生影片 | LTX Studio、Runway | |

---

## 二、AI 影片生成提示詞

### 2.1 通用六層框架

```
<prompt_structure>
1. 主體 (Subject): 誰/什麼在畫面中
2. 動作 (Action): 具體的動態描述
3. 鏡頭 (Camera): 景別、角度、運動
4. 燈光 (Lighting): 光源、氛圍
5. 風格 (Style): 視覺風格參考
6. 音效 (Audio): 環境音、對話（如適用）
</prompt_structure>
```

### 2.2 Sora 2 專用模板

```
<sora_prompt>
[場景描述，使用散文體]

Cinematography:
Camera shot: [景別和角度，如 wide establishing shot, eye level]
Mood: [整體氛圍，如 cinematic and tense, playful and suspenseful]

Actions:
- [動作 1: 清晰具體的動態]
- [動作 2: 另一個明確動態]
- [動作 3: 額外動作或對話]

Dialogue:
[角色名]: "[對話內容]"
[角色名]: "[對話內容]"

Style: [視覺風格描述]
</sora_prompt>
```

**Sora 最佳實踐**：
- 短片更可靠：4 秒 × 2 拼接優於 8 秒單片
- 對話需分開區塊，與視覺描述明確區分
- 解析度越高，細節和光影越準確

### 2.3 Runway Gen-4 專用模板

```
<runway_prompt>
[主體] [動作動詞] [方向/方式]

❌ 避免：The tall man with black hair wearing a blue suit reaches out
✅ 正確：The man extends his arm to shake hands, then nods politely

❌ 避免：No camera movement (負面詞會產生相反效果)
✅ 正確：Static shot, camera holds steady
</runway_prompt>
```

**Runway 最佳實踐**：
- 簡潔優先，從簡單開始迭代
- 不要重複描述圖片中已有的元素
- 使用視覺動詞，避免概念性語言

### 2.4 Veo 3 專用模板（Google）

```json
{
  "scene": "[場景描述]",
  "subject": "[主體描述]",
  "action": "[動作描述]",
  "camera": {
    "shot": "[景別]",
    "movement": "[運動方式]",
    "angle": "[角度]"
  },
  "lighting": "[燈光描述]",
  "style": "[風格描述]",
  "audio": "[音效描述]"
}
```

---

## 三、角色一致性技巧

### 3.1 Midjourney 參數

```
基礎角色生成：
[角色描述], multiple poses and expressions, character sheet, full colour --ar 16:9

使用角色參考：
[新場景描述] --cref [角色圖片URL] --cw 80

參數說明：
--cref: Character Reference（角色參考）
--cw: Character Weight（角色權重）
  - 100: 完全保持臉部+服裝
  - 80: 保持臉部，服裝可變
  - 60: 允許更多變化
  - 0: 不參考

--sref: Style Reference（風格參考）
--seed: 固定隨機種子，重現結果
```

### 3.2 角色表建立流程

```
步驟 1: 生成角色表
[角色詳細描述], character sheet, multiple angles, front view, side view, 
three-quarter view, expressions sheet, full body, [風格], --ar 16:9

步驟 2: 上傳並取得 URL
在 Discord 上傳圖片 → 右鍵 Copy Link

步驟 3: 使用角色創作新場景
[新場景描述] --cref [URL1] [URL2] --cw 80 --sref [風格URL]

步驟 4: 保持回到原始參考圖
永遠使用原始角色表作為 --cref，不要用衍生圖
```

### 3.3 Stable Diffusion LoRA 方案

```
訓練資料準備：
- 10-20 張高品質圖片
- 不同角度但風格一致
- 無雜訊、背景乾淨

Img2Img 去噪參數：
- 0.3-0.5: 保持角色身份（推薦）
- 0.6-0.8: 允許更多變化
```

---

## 四、鏡頭語言速查

### 4.1 景別 (Shot Size)

| 英文 | 中文 | 用途 |
|------|------|------|
| Extreme Wide Shot (EWS) | 大遠景 | 建立環境 |
| Wide Shot (WS) | 遠景 | 展示全身+環境 |
| Medium Wide Shot (MWS) | 中遠景 | 膝蓋以上 |
| Medium Shot (MS) | 中景 | 腰部以上 |
| Medium Close-Up (MCU) | 中近景 | 胸部以上 |
| Close-Up (CU) | 近景 | 臉部 |
| Extreme Close-Up (ECU) | 大特寫 | 眼睛/嘴唇 |

### 4.2 鏡頭運動 (Camera Movement)

| 英文 | 中文 | 描述 |
|------|------|------|
| Pan | 搖鏡 | 水平旋轉 |
| Tilt | 俯仰 | 垂直旋轉 |
| Dolly | 推軌 | 前後移動 |
| Truck | 橫移 | 左右移動 |
| Crane/Jib | 升降 | 上下移動 |
| Orbit | 環繞 | 繞主體旋轉 |
| Zoom | 變焦 | 焦距變化（非移動）|
| Handheld | 手持 | 自然晃動 |
| Steadicam | 穩定器 | 平滑跟隨 |

### 4.3 燈光術語

| 英文 | 中文 | 效果 |
|------|------|------|
| Golden Hour | 黃金時刻 | 日出日落暖光 |
| Blue Hour | 藍調時刻 | 日出前日落後冷光 |
| High Key | 高調 | 明亮均勻 |
| Low Key | 低調 | 戲劇性陰影 |
| Backlight | 逆光 | 輪廓光 |
| Rim Light | 邊緣光 | 分離主體與背景 |
| Practical Light | 實景光 | 畫面內光源 |

---

## 五、Meta Token（進階）

用於生成超寫實電影質感：

```
高端攝影機：
- RED RAPTOR V
- ARRI ALEXA 35
- Sony Venice
- IMAX Film Camera
- Panavision Millennium DXL2

鏡頭規格：
- 35mm lens, f/1.4
- 85mm lens, shallow depth of field
- Anamorphic lens, cinematic flares

觸發詞：
- stills archive (高度寫實)
- shot on [攝影機名稱]
- [導演名] style (如 Terrence Malick style)
- 90s documentary
- IMAX quality
```

---

## 六、省錢技巧：5-10-1 法則

```
階段 1 (低成本測試)：
- 低解析度生成 5 次
- 找出最佳構圖和動態方向

階段 2 (中度投資)：
- 選擇最佳版本
- 中解析度微調 10 次
- 確認細節和時間節奏

階段 3 (高品質輸出)：
- 確定最終版本
- 高解析度輸出 1 次
```

---

## 七、Motion Graphics 提示詞

### 7.1 產品展示

```
[產品] rotating slowly in mid-air, holographic UI projections appear around it,
smooth orbit camera movement, cool white lighting, clean aesthetic, 
hyper-detailed textures, black reflective studio floor, 
spotlight glides slowly across the [產品]
```

### 7.2 解說動畫

```
Floating digital blocks connect dynamically in a dark futuristic space,
smooth orbit camera rotates around the structure revealing 3D depth,
blue neon glow illuminates edges, subtle reflections add realism,
background minimal and sleek, motion flowing and continuous,
mood high-tech, futuristic, visually immersive
```

### 7.3 標題動畫

```
Text "[文字內容]" materializes from particles,
letters assemble one by one with subtle bounce,
golden metallic texture, dramatic rim lighting,
camera slowly pushes in, cinematic depth of field,
dark gradient background with subtle grain
```

---

## 八、品質檢查清單

```markdown
## 提示詞檢查
- [ ] 動作描述具體（動詞明確）
- [ ] 鏡頭運動清晰
- [ ] 燈光氛圍定義
- [ ] 風格參考明確
- [ ] 無矛盾指令（如同時要快又要慢）
- [ ] 元素數量 ≤ 3 個同時動態

## 角色一致性檢查
- [ ] 使用原始參考圖（非衍生圖）
- [ ] --cw 權重設定適當
- [ ] 風格參考 --sref 一致

## 輸出檢查
- [ ] 解析度符合需求
- [ ] 時長適當（短片拼接優於長片）
- [ ] 無明顯物理錯誤
```

---

## 九、版本更新記錄

| 日期 | 版本 | 更新內容 |
|------|------|----------|
| 2026-04-04 | 1.0.0 | 初始版本建立 |

---

## 十、快速參考連結

- Runway Gen-4 官方指南: `help.runwayml.com`
- Sora 2 Prompting Guide: `cookbook.openai.com/examples/sora`
- Midjourney 參數大全: `docs.midjourney.com`
