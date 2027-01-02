---
name: douyin-media
description: This skill should be used when downloading Douyin (抖音) videos, extracting subtitles/transcripts, or organizing Douyin content. It provides workflows for video downloading via OpenCLI browser bridge and subtitle extraction via Whisper. Triggered by requests like "download Douyin video", "extract Douyin subtitles", or when a Douyin video/profile link is shared.

**Default Behavior**: When given a profile URL, automatically scan all videos, sort by play count, and download the **top 5 most-played videos** (unless user specifies a different number). When given a single video URL, download that video only.
---

# Douyin Media Downloader

Download Douyin videos and extract subtitles/transcripts using OpenCLI browser bridge and Whisper.

## Workflow

### Phase 1: Video Download

**Step 0: Ensure Chrome is running (with verification)**
```bash
# Check if Chrome is already running
if ! tasklist | findstr /I "chrome.exe" > nul; then
  echo "Chrome not running, starting Chrome..."
  start chrome
  echo "Waiting for Chrome to start..."
  sleep 5
else
  echo "Chrome is already running"
  sleep 2
fi

# Verify Chrome is running before proceeding
if ! tasklist | findstr /I "chrome.exe" > nul; then
  echo "ERROR: Chrome failed to start. Please open Chrome manually."
  exit 1
fi

echo "Chrome is ready. OpenCLI bridge should be connected."
```

**Step 1: Open Douyin profile or video page**
```bash
opencli browser open "<douyin_url>"
```
- For profile: `https://www.douyin.com/user/<user_id>`
- For single video: `https://www.douyin.com/video/<video_id>`

**Step 2: Wait for page load**
```bash
sleep 4
```

**Step 3: Auto-select top 5 by play count (profile page)**

When on a profile page, automatically extract all videos, sort by play count, and select the top 5 for download. Use this JS:
```javascript
opencli browser eval "
(() => {
  const videoLinks = Array.from(document.querySelectorAll('a[href*=\"/video/\"]'));
  const seen = new Set();
  const results = [];

  videoLinks.forEach(a => {
    const href = a.href.split('?')[0];
    if (seen.has(href)) return;
    seen.add(href);

    const text = a.textContent || '';
    const match = text.match(/^(\\d+\\.?\\d*万?)/);
    let playCount = 0;
    if (match) {
      const num = match[1];
      playCount = num.includes('万') ? parseFloat(num) * 10000 : parseInt(num);
    }

    results.push({ href, text: text.slice(0, 80), playCount });
  });

  results.sort((a, b) => b.playCount - a.playCount);
  return JSON.stringify(results.slice(0, 5), null, 2);
})()
"
```

**Step 4: Extract video direct URL (single video page)**

```javascript
opencli browser eval "
(async () => {
  const awemeId = window.location.pathname.split('/').pop();
  const resp = await fetch('https://www.douyin.com/aweme/v1/web/aweme/detail/?aweme_id=' + awemeId + '&aid=6383&channel=channel_pc_web&pc_client_type=1&version_code=190600&version_name=19.6.0&cookie_enabled=true&screen_width=1440&screen_height=900&browser_language=zh-CN&browser_platform=MacIntel&browser_name=Edge&browser_version=146.0.0.0', {credentials:'include'});
  const data = await resp.json();
  const aweme = data.aweme_detail;
  if (!aweme) return JSON.stringify({error: data.filter_detail?.filter_reason || 'unknown'});
  return JSON.stringify({desc: aweme.desc.slice(0,60), aweme_id: aweme.aweme_id, video_url: (aweme.video.play_addr.url_list || [])[0] || 'no_url'});
})()
"
```

Returns: `{"desc":"视频标题","aweme_id":"123456789","video_url":"https://v26-web.douyinvod.com/..."}`

**Step 5: Download video with curl**
```bash
curl -s -o "<output_path>.mp4" \
  -L "<video_url>" \
  -H "User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36" \
  -H "Referer: https://www.douyin.com/"
```

### Phase 2: Subtitle/Transcript Extraction

**Important:** Douyin typically uses burned-in subtitles (hardcoded in video). There is no separate subtitle file. Two options:

**Option A: Whisper Transcription (Recommended)**
```bash
whisper "<video_path>" --language Chinese --output_format txt --output_dir "<output_dir>"
```

**Option B: OCR from screenshot**
If subtitles are visible on screen, capture screenshot and use OCR to extract text.

### Phase 3: Content Deduplication for Publishing

When repurposing content for publishing (e.g., using the transcript for voiceover/dubbing), make slight modifications to avoid being flagged by Douyin's duplicate detection system.

**Rules:**
1. Keep 95-99% of original text unchanged
2. Only replace a few words with synonyms or similar expressions
3. Do not change sentence structure or overall flow
4. Examples: "疲惫无力" → "疲惫没力气", "掉链子" → "出问题", "百倍奉还" → "百倍归还"

**Output format** - Append below the original transcript in the same txt file:
```
--- 原稿 ---
[original whisper transcript]

--- 防重复改写 ---
[rewritten version with different expressions to avoid platform duplicate detection]
```

### Phase 4: Organize Output

Create folder structure:
```
<creator_name>/
├── 视频/
│   └── <rank>_<title>.mp4
└── 稿件/
    └── <rank>_<title>.txt
```

## Important Notes

1. **Video URL时效性**: 抖音视频直链有效期约几分钟，获取后立即下载
2. **等待防风控**: 每次open页面后等待3-5秒再执行eval
3. **登录态复用**: OpenCLI browser 模式复用本机Chrome/Edge cookies，抖音无法区分自动化操作
4. **内嵌字幕**: 大多数抖音视频字幕是烧录在画面里的，无法通过API提取，只能用Whisper语音转文字
5. **平台消重**: 防重复改写用于二次发布时，需用不同表达方式重写内容，避免被抖音去重机制判定为重复搬运

## Prerequisites

- OpenCLI installed (`npm install -g @jackwener/opencli`)
- OpenCLI browser extension installed in Chrome/Edge
- Whisper installed (`pip install whisper`)
- Chrome or Edge browser (will be auto-started by the skill if not running)

## Auto-Startup Logic

The skill now automatically:
1. **Starts Chrome** if it's not already running (Step 0)
2. **Waits 3 seconds** for the OpenCLI extension to connect
3. **Executes the opencli commands** once the bridge is ready

This eliminates the need to manually open the browser before using the skill.
