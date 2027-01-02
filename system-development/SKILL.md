---
name: system-development
version: 2026.04.04
description: |
  程式開發與除錯技能，涵蓋 Claude Code、AI 輔助開發、Debug、Code Review、測試。
  當 Peter 提到程式、開發、debug、錯誤、bug、測試、重構、code review 時，
  務必使用此技能。支援 TypeScript、Python、JavaScript、Apps Script 等。
last_updated: 2026-04-04T11:30:00+08:00
update_sources:
  - Anthropic Claude Code Documentation
  - GitHub Copilot Best Practices
  - Stack Overflow Developer Survey
  - JetBrains Developer Ecosystem Report
---

# 系統開發技能

## 一、核心框架：CRTSE

所有程式相關提示詞使用此結構：

```
<context>
專案背景、技術棧、相關檔案
</context>

<role>
你是 [具體角色]，專精於 [領域]
</role>

<task>
具體任務描述
</task>

<standards>
- 標準 1
- 標準 2
- 限制條件
</standards>

<examples>
[好的範例]
[不好的範例]
</examples>
```

---

## 二、除錯提示詞庫

### 2.1 根因分析（最常用）

```
<context>
技術棧：[語言/框架/版本]
環境：[本地/生產/測試]
</context>

<role>
你是資深除錯專家
</role>

<task>
分析以下錯誤並提供解決方案
</task>

<error>
[完整錯誤訊息]
</error>

<code>
[相關程式碼]
</code>

<expected>
[預期行為]
</expected>

<actual>
[實際行為]
</actual>

<tried>
- [已嘗試方案 1]
- [已嘗試方案 2]
</tried>

<requirements>
請提供：
1. 根本原因分析（不只是症狀）
2. 為什麼會發生
3. 最小修改的 diff
4. 預防措施
</requirements>
```

### 2.2 Stack Trace 分析

```
分析此 [語言] 的 stack trace：

[貼上完整 stack trace]

請：
1. 排名前 3 個最可能的原因
2. 每個原因提供修復程式碼
3. 說明如何避免此類問題
```

### 2.3 效能問題

```
<context>
程式碼：[貼上程式碼]
目前效能指標：[如執行時間、記憶體使用]
目標效能：[預期指標]
</context>

<task>
診斷效能問題並提供優化建議
</task>

<requirements>
請提供：
1. Big-O 複雜度分析
2. 瓶頸位置標示
3. 優化後的程式碼
4. Before/After benchmark 預估
</requirements>
```

### 2.4 併發/記憶體問題

```
找出此 [語言] 程式碼中的：
- Race conditions
- Memory leaks
- Deadlocks

程式碼：
[貼上併發程式碼]

請：
1. 標示問題位置
2. 解釋為什麼這是問題
3. 提供安全重寫版本
```

---

## 三、Code Review 提示詞

### 3.1 資深工程師審查

```
<role>
你是資深軟體工程師，專精於 [領域]
</role>

<task>
審查此程式碼變更
</task>

<diff>
[貼上 diff 或完整程式碼]
</diff>

<review_criteria>
1. 安全漏洞（SQL injection、XSS、敏感資料外洩）
2. 效能問題（N+1 查詢、記憶體洩漏、阻塞操作）
3. 錯誤處理（未捕獲異常、錯誤邊界）
4. 型別安全（TypeScript 嚴格模式相容）
5. 測試覆蓋（缺少的測試案例）
</review_criteria>

<output_format>
每個問題請標示：
- 嚴重程度：P0（必須修復才能合併）/ P1（應該修復）/ P2（建議改進）
- 問題描述
- 修復建議（含程式碼）
</output_format>
```

### 3.2 安全審查

```
審查此程式碼的安全性：

[貼上程式碼]

檢查項目：
- [ ] 輸入驗證
- [ ] SQL/NoSQL 注入
- [ ] XSS 漏洞
- [ ] CSRF 防護
- [ ] 敏感資料處理
- [ ] 認證/授權邏輯
- [ ] 硬編碼密鑰/憑證
- [ ] 日誌中的敏感資訊

對每個發現的問題，提供：
1. 風險等級（高/中/低）
2. 攻擊向量說明
3. 修復程式碼
```

---

## 四、測試撰寫提示詞

### 4.1 完整測試覆蓋

```
<task>
為此 [函式/模組/元件] 撰寫測試
</task>

<code>
[貼上要測試的程式碼]
</code>

<requirements>
測試框架：[Jest/Vitest/pytest/其他]

覆蓋範圍：
- Happy path（正常輸入）
- Edge cases（空值、null、undefined、極大值）
- Error conditions（無效輸入、網路錯誤）
- Boundary values（邊界值）

標準：
- 使用描述性測試名稱
- 遵循 Arrange-Act-Assert 模式
- 達到 90% 以上分支覆蓋率
- 每個測試獨立可執行
</requirements>
```

### 4.2 修復不穩定測試

```
此測試不穩定（flaky），有時通過有時失敗：

測試程式碼：
[貼上測試程式碼]

失敗訊息：
[貼上失敗訊息]

請：
1. 診斷不穩定原因（時序問題？非同步問題？外部依賴？）
2. 提供穩定版本的測試
3. 解釋修改原因
```

---

## 五、重構提示詞

### 5.1 程式碼改進

```
<task>
重構此程式碼以提高可讀性和可維護性
</task>

<code>
[貼上程式碼]
</code>

<constraints>
- 不改變功能行為
- 保持現有 API 介面
- 相容 [TypeScript strict mode / ESLint rules / 等]
</constraints>

<focus>
- 移除重複邏輯
- 改善命名
- 簡化條件判斷
- 分離關注點
- 提取共用函式
</focus>
```

### 5.2 現代化升級

```
將此程式碼升級為現代 [語言/框架] 最佳實踐：

原始程式碼：
[貼上程式碼]

目標版本：[如 ES2024、Python 3.12、React 18]

請：
1. 使用現代語法（如 optional chaining、nullish coalescing）
2. 套用框架最新 pattern
3. 改善型別定義
4. 保持功能不變
```

---

## 六、Claude Code 專用工作流

### 6.1 四階段開發流程

```
Phase 1 - Explore（探索）：
使用 Plan Mode，不修改程式碼
"解釋這個 repository 的整體結構。我想了解主要入口、依賴關係和資料流。"

Phase 2 - Plan（規劃）：
仍使用 Plan Mode
"我想要 [功能]。請建立實作計畫，考慮以下限制：
- [限制 1]
- [限制 2]
列出需要修改的檔案和修改順序。"

Phase 3 - Implement（實作）：
切換到 Normal Mode
"根據計畫，開始實作。從 [第一個檔案] 開始。"

Phase 4 - Verify（驗證）：
"執行測試。如果有失敗，修復它們並確認所有測試通過。"
"審查變更，檢查：
1. 邊界情況處理
2. 安全考量
3. 效能影響
4. 向後相容性"
```

### 6.2 檔案參照

```
使用 @ 直接參照檔案：
"讀取 @src/auth/handler.ts 並解釋完整認證流程"

使用 CLI 工具而非 API：
"使用 gh issue list 取得 GitHub issues"
"使用 aws s3 ls 檢查 S3 bucket"
```

---

## 七、文件生成提示詞

### 7.1 API 文件

```
為此 API 生成文件：

[貼上 API 程式碼]

要求：
- 描述每個端點的功能
- 列出請求/回應格式
- 提供 curl 範例
- 說明錯誤碼
- 標示認證需求

格式：Markdown with code blocks

目標讀者：[技術/非技術]
```

### 7.2 README 生成

```
為此專案生成 README.md：

專案結構：
[貼上目錄結構]

主要功能：
[描述]

請包含：
- 專案簡介
- 功能列表
- 安裝步驟
- 使用範例
- 設定說明
- 貢獻指南
- 授權資訊
```

---

## 八、DO NOT 清單（避免常見錯誤）

在重要提示詞中加入：

```
<do_not>
- 不要使用已棄用的 API
- 不要硬編碼敏感資訊
- 不要假設環境變數存在
- 不要忽略錯誤處理
- 不要產生 console.log 除錯碼
- 不要使用 any 型別（TypeScript）
- 不要跳過輸入驗證
</do_not>
```

---

## 九、Peter 專案快速參照

### 9.1 常用技術棧

```yaml
裸肌帳務系統:
  - TypeScript
  - Node.js
  - Git Worktrees
  - Claude Code

勞報單系統:
  - Google Apps Script
  - HTML/CSS/JS
  - Google Sheets

BarWish Checklist:
  - Firebase Realtime Database
  - GitHub Pages
  - Vanilla JS

倩女幽魂 RPG:
  - Blender MCP
  - Game Logic (TBD)
```

### 9.2 專案結構慣例

```
Claude Code 專案：
/home/claude/[專案名]/
├── .claude/
│   └── commands/           # Slash Commands
│       ├── debug.md
│       ├── explain.md
│       └── optimize.md
├── src/
├── tests/
└── CLAUDE.md              # 專案說明
```

---

## 十、品質檢查清單

```markdown
## 提示詞檢查
- [ ] 包含明確的技術棧資訊
- [ ] 任務描述具體
- [ ] 有限制條件
- [ ] 指定輸出格式
- [ ] 包含 DO NOT 清單（如需要）

## 程式碼審查
- [ ] 無安全漏洞
- [ ] 效能可接受
- [ ] 錯誤處理完整
- [ ] 測試覆蓋足夠
- [ ] 文件清晰

## 部署前檢查
- [ ] 環境變數已設定
- [ ] 依賴已更新
- [ ] 測試全部通過
- [ ] 無敏感資訊外洩
```

---

## 十一、版本更新記錄

| 日期 | 版本 | 更新內容 |
|------|------|----------|
| 2026-04-04 | 1.0.0 | 初始版本建立 |

---

## 十二、參考資源

需要最新開發資訊時，請搜尋：
- `site:docs.anthropic.com Claude Code`
- `site:platform.openai.com/docs best practices`
- `site:dev.to AI coding 2026`
- `site:stackoverflow.com/questions [具體技術問題]`
