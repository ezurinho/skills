---
name: goodnotes-sync
description: 从 macOS 版 GoodNotes 的本地数据库提取笔记索引与手写识别（OCR）文字，输出 JSON + Markdown。当用户想「读取/同步/搜索 GoodNotes 笔记」「把 GoodNotes 笔记接入 Agent」「导出 GoodNotes 数据」，或询问 GoodNotes 有没有开放 API / 自动备份 / iCloud 同步取数时启用。
version: 1.0.0
category: productivity
type: skill
tags: [GoodNotes, 笔记, 同步, OCR, macOS, 数据提取, 索引]
platforms: [macos]
allowed-tools: Bash, Read, Write
---

# goodnotes-sync

从 macOS 版 GoodNotes 的本地 SQLite 数据库中，稳定提取**文档/文件夹索引**和**手写识别文字**，
输出机器可读的 `index.json` 和人读的 `notes.md`。

## 先搞清楚：官方途径为什么走不通

在动手前，先向用户说明限制，避免重复踩坑：

| 途径 | 可用性 | 原因 |
|---|---|---|
| 官方 API | ❌ | GoodNotes 没有开放 API |
| AppleScript | ❌ | 应用未带脚本字典（sdef） |
| URL scheme | ⚠️ | `goodnotes://` / `goodnotes6://` 只能打开文档，不能导出 |
| 自动备份 Auto Backup | ❌ | **仅 iOS/iPadOS**，macOS 版不支持 |
| iCloud 取文件 | ❌ | 同步走 CloudKit 私有库，`Mobile Documents` 里是空目录 |
| 云存储集成 | ⚠️ | Pro 功能，但「保存回云盘」仅 iOS |

结论：**只能从本地数据取**。

## 执行步骤

### 第一步：确认环境

```bash
# 容器目录（默认路径，可用 GOODNOTES_HOME 覆盖）
ls ~/Library/Containers/com.goodnotesapp.x/Data/Library/Databases/projection.sqlite
```

- 文件存在 → 继续
- 不存在 → 确认装的是 macOS 版 GoodNotes 7（bundle id `com.goodnotesapp.x`），
  或让用户指定 `GOODNOTES_HOME`

### 第二步：运行同步脚本

```bash
python3 scripts/goodnotes_sync.py
```

输出到 `~/goodnotes-sync/out/`（可用 `-o` 或 `GOODNOTES_SYNC_OUT` 覆盖）：

- `index.json` — 文档列表、文件夹、页数、时间、OCR 文字
- `notes.md` — 可读索引
- `.snapshot/` — 本次数据库快照（临时，可被下次覆盖）

常用参数：

```bash
python3 scripts/goodnotes_sync.py -o /path/to/out   # 指定输出目录
python3 scripts/goodnotes_sync.py --no-ocr           # 只要索引，不提取 OCR
```

### 第三步：把结果交给用户

- 直接读 `notes.md` 回答「我有哪些笔记」「某篇笔记写了什么」
- 需要结构化检索时用 `index.json` 过滤 `name` / `folder` / `updated_at`
- 结果文件通过 `present_files` 呈现给用户

### 第四步：需要完整内容时走导出

脚本拿不到原始笔迹和页面图。若用户要完整内容：

1. 在 GoodNotes 里打开笔记 → 分享 → 导出 → **PDF**（可选「可编辑」或「扁平化」）
2. 导出整个文件夹会生成 `.zip`，保留目录结构
3. 把 PDF 放到指定目录，再按 PDF 解析流程处理

## 关键原理（出问题时看这里）

1. **必须连 WAL 一起复制**：GoodNotes 用 WAL 模式，只复制主库会拿到旧 schema 和缺失数据。
   脚本会把 `xxx.sqlite` + `-wal` + `-shm` 一起复制到 `.snapshot/` 再查询。
2. **只读 + 短超时**：App 运行时持有写锁，用 `timeout=2.0` + `PRAGMA query_only=1`
   查询快照，既不会挂死也不会干扰 App。
3. **模板过滤**：内置模板/贴纸的 `created_at` 与 `updated_at` 都是 0，真实笔记一定有非 0 的
   `created_at`。脚本据此过滤，只输出真实笔记。
4. **文件夹归属**：`documents.category` 是纸张规格（a4/letter 等），**不是文件夹**。
   真正的归属在 `folder_to_folder_items`（`item_type=1` 为文档，`0` 为文件夹）。

数据结构细节见 `references/data-schema.md`。

## 自动化（可选）

用户希望定期同步时，可设置定时任务，例如每小时跑一次并保留最新结果：

- WorkBuddy 定时任务，或
- launchd / cron：`python3 <skill_dir>/scripts/goodnotes_sync.py`

注意：脚本是**全量快照**，不是增量；频繁运行时注意 `.snapshot/` 占用（每次约几 MB）。

## 注意事项

- OCR 是手写识别引擎的猜测，**存在误识别**，只能当检索线索，引用时需向用户标注不确定
- 未触发手写识别的页面没有 OCR 文字，`ocr_pages` 会小于 `page_count`
- 加密笔记（`passwordProtected=1`）的正文无法读取
- 回收站内容（`deleted=1`）默认不输出
- 本 skill 只读，不修改 GoodNotes 数据；但请只在用户自己的设备上使用
