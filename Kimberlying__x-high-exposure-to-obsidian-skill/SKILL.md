---
name: Kimberlying__x-high-exposure-to-obsidian-skill
description: Use when the agent needs to batch collect high-view X/Twitter posts and X Articles from creator accounts and save them into an Obsidian vault (default "High-Exposure" folder) via the official Obsidian Web Clipper. Triggers on requests like "save viral tweets to obsidian", "archive top X posts", "clip high-exposure tweets to Obsidian", "抓取/扒取 X 推文到 Obsidian", "按浏览量筛选博主推文", "保存高曝光推文", or "归档对标博主爆款推文". Requires macOS, Chrome/Dia logged into X, and the Obsidian Web Clipper extension.
---

# X High Exposure to Obsidian

## Core Principles

1. **Web Clipper is Mandatory**: Always use the bundled Python script and official **Obsidian Web Clipper** for extraction. **Never synthesize or hand-craft tweet Markdown bodies.** The script only searches, filters, opens target URLs, triggers Web Clipper, organizes notes, strips noise, and updates frontmatter.
2. **Obsidian Vault is the Only Default Deliverable**: Output must be `.md` notes organized in the active Obsidian vault under `--vault-subdir "High-Exposure"` (unless the user specifies another subfolder). Do not offer CSV/JSON exports as the primary result.
3. **Strict View Threshold**: Never lower the `views > 90000` threshold automatically. If candidates are insufficient, expand the search window (30 ➔ 90 days, up to 80 pages). Only accept lower thresholds if the user explicitly supplies `--allow-low-view-save`.
4. **Minimal Interruption**: If the user provides an account URL and count, proceed directly. If count is missing, ask only "How many posts to save per account? (Default: 5)".

---

## Workflow Steps

1. **Intent & Preflight**:
   - Treat requests mentioning X URLs and archiving/saving as Obsidian-save tasks.
   - Verify environment with `--preflight`. If Web Clipper is missing, guide setup via `--setup` or `--open-web-clipper-install`.
2. **Candidate Discovery (Dry-Run)**:
   - Scan target accounts using local browser session cookies.
   - Filter by `views > 90000` (default 30 days).
   - If count < target, automatically expand to 90 days and 80 pages.
   - Sort eligible candidates by `views` descending (Top N performers).
3. **Obsidian Web Clipper Archival (`--save`)**:
   - Open tweet details (or `x.com/i/article/...` for X Articles to capture full article bodies).
   - Trigger Web Clipper (`Cmd+Shift+O` then Enter).
   - Validate frontmatter `source` URL against target URL to prevent mis-clips.
   - Move note to `Vault/High-Exposure/{Creator_Name}/`.
   - Strip noisy sections (trends, recommendations, unrelated reply chains).
   - Inject metadata (`tweet_id`, `views`, `author`, `handle`, `original_tweet_url`).
   - Automatically close verified opened tabs (`--close-after-save`).
4. **Reporting**:
   - Report saved count, skipped (deduplicated) count, failed count, and note paths.

---

## Prerequisites (macOS)

- macOS with Accessibility / System Events automation permissions.
- Google Chrome (Default profile) or Dia (Profile 1) logged into X.
- Obsidian running with target vault open.
- Official Obsidian Web Clipper extension installed. Default shortcut: `Cmd+Shift+O`.

---

## Quick Execution Commands

Script path:
```bash
python3 scripts/x_to_obsidian.py [OPTIONS]
```

### 1. Setup & Preflight Check
```bash
# Setup & extension install guidance
python3 scripts/x_to_obsidian.py --browser chrome --setup

# Environment validation
python3 scripts/x_to_obsidian.py --browser chrome --vault-subdir "High-Exposure" --preflight
```

### 2. Dry-Run (Preview Top Candidates)
```bash
python3 scripts/x_to_obsidian.py \
  --browser chrome \
  --accounts-text "$ACCOUNTS_TEXT" \
  --vault-subdir "High-Exposure" \
  --threshold 90000 \
  --days 30
```

### 3. Save to Obsidian (Execution Mode)
```bash
python3 scripts/x_to_obsidian.py \
  --browser chrome \
  --accounts-text "$ACCOUNTS_TEXT" \
  --vault-subdir "High-Exposure" \
  --threshold 90000 \
  --days 30 \
  --auto-expand-days 90 \
  --auto-expand-max-pages 80 \
  --save-required \
  --save \
  --clip-mode popup \
  --close-after-save \
  --limit-saves 5
```

---

## CLI Options Cheat Sheet

- `--browser chrome|dia`: Browser selection (default: `dia`).
- `--profile "Default"`: Browser profile directory name.
- `--accounts-text "..."`: Pasted creator names/URLs (supports multiline).
- `--accounts-file path/to/file.csv`: Account list file.
- `--vault-subdir "High-Exposure"`: Destination directory inside Obsidian vault.
- `--threshold 90000`: Minimum view count (default: `90000`).
- `--days 30`: Initial search period in days.
- `--auto-expand-days 90`: Expanded search window if candidates are fewer than requested.
- `--auto-expand-max-pages 80`: Pagination depth for auto-expansion retry.
- `--limit-saves 5`: Max posts to save per account (sorted by views descending).
- `--save`: Execute Web Clipper and write to Obsidian.
- `--save-required`: Fail fast if `--save` is accidentally omitted in save workflows.
- `--clip-mode popup|quick|auto`: Clipper activation mode (default: `popup`).
- `--close-after-save`: Close the opened browser tab upon verified save (default: true).
- `--allow-low-view-save`: Override view threshold guard only if explicitly asked by user.

---

## Acceptance Checks

Before marking a task complete, ensure:
- [ ] Notes were created via Web Clipper in `Vault/High-Exposure/{Creator_Name}/`.
- [ ] No synthesized/hallucinated markdown was created.
- [ ] X Articles captured the full article content rather than a short link.
- [ ] Unrelated replies and sidebar noise ("Discover more", "Trends") were stripped.
- [ ] Frontmatter contains `tweet_id`, `views`, `original_tweet_url`, `author`, and `handle`.
- [ ] Previously clipped `tweet_id`s were skipped (deduplication verified).
- [ ] Script-opened tabs were closed after successful save.
