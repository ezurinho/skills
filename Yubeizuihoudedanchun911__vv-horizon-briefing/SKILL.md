---
name: Yubeizuihoudedanchun911__vv-horizon-briefing
description: Fetch tech news from configured sources, score and filter with AI, generate daily briefing with deep analysis
---

# Horizon Briefing

Generate a daily tech briefing from configured data sources (GitHub, HackerNews, RSS, official pages, Reddit, Telegram). Fetches content via a Python script, then uses AI to score, filter, summarize, and deeply analyze top items. No external AI API key required.

## Trigger

User types `/vv-horizon-briefing` or asks to "generate a briefing" / "run horizon briefing".

## Phase 1: Environment Check

1. Locate `config.json` in the current working directory. If not found:
   - Show the user two options:
     - **A)** Create a custom config — read `references/config-schema.md` from this skill directory and show the example
     - **B)** Use the built-in preset — copy `assets/presets/default-config.json` to `config.json` (current mix: first-party official AI pages and RSS, Google feeds, arXiv research, GitHub releases, community sources, and selected-article media)
   - If user chooses B, copy the preset file and continue
   - Stop until config exists
2. Select one Python interpreter for the entire run:
   - Build an ordered, deduplicated candidate list from a user-provided absolute path (when supplied), `/opt/anaconda3/bin/python`, `python3.13`, `python3.12`, `python3.11`, `python3`, and `python`.
   - For an absolute-path candidate, require `test -x <candidate>`. For a command-name candidate, resolve it with `command -v <candidate>` and skip it when resolution fails.
   - Run each resolved candidate as `<candidate> -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)"` in that order. Accept the first command for which `sys.version_info >= (3, 11)` is true, then save the command as `{python_cmd}` using its resolved absolute path.
   - If no Python 3.11+ interpreter is found, stop and tell the user to install Python 3.11 or newer before rerunning the skill.
3. Check dependencies with the selected interpreter only: `{python_cmd} -c "import httpx; import feedparser; import bs4; print('OK')"`.
4. If dependencies are missing, tell the user and ask whether to run `<skill_dir>/scripts/install_deps.sh {python_cmd}`. The installer must use the same `{python_cmd}`. If the user declines, stop and explain the equivalent manual command: `{python_cmd} -m pip install httpx feedparser beautifulsoup4`.

## Phase 2: Fetch Data

1. Ask the user: "抓取最近几天的内容？（默认 3 天，输入数字或直接回车）"
2. Read `config.json` and extract `output.output_dir` (if present). Determine the base output directory:
   - If `output.output_dir` is set, use it as `{base_dir}`
   - Otherwise, use `./data` as `{base_dir}`
3. Determine today's date as `{YYYY-MM-DD}`. Create the output directory `{base_dir}/{YYYY-MM-DD}/` if it does not exist.
4. Run with the user's input (default 3 if no input):
   `{python_cmd} <skill_dir>/scripts/fetch.py --config config.json --days N`
5. If the script exits with a non-zero code or `fetched.json` is not created, report the error output to the user and stop — do not proceed to Phase 3.
6. Move `fetched.json` to `{base_dir}/{YYYY-MM-DD}/fetched.json`. Read it from that path. The file is a JSON object with an `items` array and a `config_snapshot` object.
7. Report item count and source count to the user.

## Phase 3: Score and Filter

Read `references/scoring-criteria.md` from this skill directory before scoring.

Score each item 0–10 using the 5-dimension rubric (新颖性, 影响力, 技术深度, 社区信号, 时效性 — 2 points each). Sort descending, take top N from `config_snapshot.top_n` (default 10).

- **For 100+ items:** score in batches of ~30. After all batches are complete, merge all scores into one list, sort descending, and take the global top N. In case of a tie, prefer the item with higher 时效性.
- **If total items ≤ top_n:** skip the "other items" section in the summary (Phase 4) — there are no non-top items to list.

Output a scoring summary table to the user showing rank, title, and score.

Write `{base_dir}/{YYYY-MM-DD}/selected.json` with this exact structure. Copy `config_snapshot` from `fetched.json`, including its normalized `media` object, and preserve each selected source item unchanged under `item`:

```json
{
  "selected_at": "2026-07-23T10:00:00Z",
  "config_snapshot": {
    "time_window_hours": 72,
    "top_n": 10,
    "languages": ["zh"],
    "media": {
      "enabled": true,
      "mode": "hybrid",
      "summary_thumbnails": true,
      "article_hero": true,
      "max_inline_images": 5,
      "max_image_bytes": 5242880,
      "download_timeout_seconds": 20
    }
  },
  "items": [
    {
      "rank": 1,
      "score": 9,
      "article_slug": "01-codex-update",
      "item": {
        "id": "official_page:codex_changelog:6d0f8d2f93582854",
        "title": "Codex update",
        "url": "https://developers.openai.com/codex/changelog#update",
        "content": "Release notes",
        "source_type": "official_page",
        "published_at": "2026-07-23T08:00:00+00:00",
        "author": "OpenAI",
        "metadata": {
          "feed_name": "OpenAI Codex Changelog",
          "organization": "OpenAI",
          "category": "official-engineering",
          "official": true
        },
        "images": []
      }
    }
  ]
}
```

Set `selected_at` to the current UTC time in ISO 8601 format ending in `Z`. Build every `article_slug` deterministically:

1. Zero-pad the rank to two digits.
2. Lowercase the title, replace whitespace with `-`, remove characters outside ASCII letters, digits, and `-`, and collapse repeated `-`.
3. Truncate the title component to 50 characters, then strip leading and trailing `-`; use `article` if empty.
4. For duplicate title slugs, append `-2`, `-3`, and so on in rank order.
5. Prefix the result with the padded rank and `-`, for example `01-codex-update`.

## Phase 3.5: Source Analysis

After scoring, before generating summaries:

1. Count items and average score per source
2. Identify the top source (most high-scoring items)
3. Extract 3 trending themes from top-N item titles and content
4. Compose the `{source_analysis}` paragraph:

```
共抓取 {total} 条，来自 {source_count} 个源。
最活跃源：{top_source}（{n} 条，均分 {avg}/10）
今日热点主题：{theme_1}、{theme_2}、{theme_3}
```

## Phase 3.6: Download Media

1. Read `config_snapshot.media` from `selected.json`.
2. If `media.enabled` is false, do not run the downloader; set every media placeholder to an empty string.
3. If `media.enabled` is true, run this exact single-line command:

```bash
{python_cmd} <skill_dir>/scripts/download_images.py --selected {base_dir}/{YYYY-MM-DD}/selected.json --output-dir {base_dir}/{YYYY-MM-DD}
```

4. Read `{base_dir}/{YYYY-MM-DD}/media-manifest.json`.
5. A non-zero downloader exit or unreadable manifest is a media-only failure: report a warning, set every media placeholder to an empty string, and continue generating all text.
6. Per-image failures in the manifest do not stop generation. Never render a failed image or invent a local path.

Every successfully downloaded image for an article must be physically stored under `{base_dir}/{YYYY-MM-DD}/articles/{article_slug}/images/`.

For each successful manifest image, `summary_path` is relative to `{base_dir}/{YYYY-MM-DD}/`, while `article_path` is relative to `{base_dir}/{YYYY-MM-DD}/articles/`. Use only the path field for the document being generated.

## Phase 4: Generate Summary

Read `references/summary-writing-guide.md` from this skill directory before writing.

For each language in `config_snapshot.languages`, generate a summary following `assets/templates/summary.md`:
- Language handling: `"en"` = English, `"zh"` = Chinese
- **CRITICAL Pangu Spacing Rule for zh:** Every CJK character MUST have a space on both sides when adjacent to any ASCII character (letters, digits, punctuation, symbols). [Note: if the ASCII character is a single digit, then do not insert space.] This applies to ALL text: headings, body, links, metadata, source analysis. Examples: `Anthropic 发布了 Claude 4` (not `Anthropic发布了Claude4`), `评分 8/10` (not `评分8/10`). No exceptions — even in markdown link text and bullet points. After writing the summary, scan every line and fix any violations before writing the file.
- Each item gets a `{one_sentence_abstract}` — one complete sentence, not a title rewrite. **CRITICAL: Every abstract MUST contain at least one specific fact — a number, version, percentage, metric, or named entity.** Vague abstracts like "某公司发布了新模型" FAIL — write "某公司发布了 405B 参数的模型 X v3.1，性能提升 23%". If the source content is too short to extract specific data, infer from title keywords or note the significance explicitly (e.g. "首次开源" counts as a specific claim).
- Include the `{source_analysis}` paragraph from Phase 3.5
- For `{other_items_by_category}`: take all scored items NOT in top-N, group them by category (infer category from title/content, e.g. 模型发布、工具框架、研究论文、行业动态), render each group as a markdown section with bullet links: `- [{title}]({url}) · {source_type} · {score}/10`
- Set `{thumbnail}` only when `summary_thumbnails` is true and that article's manifest entry contains a successful image with `role` equal to `hero`. Render it with the successful image's `summary_path`:

  ```markdown
  ![{alt_or_title}]({summary_path})
  *图：{caption_or_alt}。来源：[原文]({source_url})*
  ```

  Use the image `alt`, falling back to the article title, for `{alt_or_title}`; use `caption`, falling back to `alt`, for `{caption_or_alt}`. If both `caption` and `alt` are empty, omit the empty `图：` portion and render only `*来源：[原文]({source_url})*`. Otherwise set `{thumbnail}` to an empty string.
- Every optional media placeholder must resolve to complete Markdown or an empty string; never leave a placeholder or broken local link.

Write to: `{base_dir}/{YYYY-MM-DD}/summary-{lang}.md`

## Phase 4.5: Pangu Spacing Self-Check

After writing `summary-zh.md` (if `zh` is in config languages), run a self-check:

1. Re-read the written `summary-zh.md` file
2. Scan every line for CJK characters directly adjacent to ASCII characters without a space
3. Fix all violations: insert a space between every CJK-ASCII boundary (both directions) [Note: if the ASCII character is a single digit, then do not insert space.]
4. Rewrite the corrected version to the same file path

For articles in Phase 5, the Pangu spacing rule is embedded in each sub-agent prompt — no separate check needed here.

## Phase 5: Deep Analysis (Parallel)

Before dispatching, read both reference files from this skill directory:
- `references/article-writing-guide.md` → store as `{writing_guide}`
- `assets/templates/article.md` → store as `{article_template}`

Dispatch one independent agent per top-N item using the Agent tool. All agents run concurrently — do NOT generate articles yourself, delegate entirely.

### Sub-agent prompt template

Construct the following prompt for each item (substitute all placeholders with actual values, including the full contents of `{writing_guide}` and `{article_template}`):

---
You are writing a deep analysis article for a tech briefing.

**Pangu Spacing Rule (CRITICAL):** Every CJK character MUST have a space on both sides when adjacent to any ASCII character (letters, digits, punctuation, symbols). [Note: if the ASCII character is a single digit, then do not insert space.] Examples: `Anthropic 发布了 Claude 4` (not `Anthropic发布了Claude4`), `评分 8/10` (not `评分8/10`). No exceptions — apply to headings, body text, inline code references, and all content. Scan the entire article for violations before writing the file.

**Item data:**
- Title: {title}
- URL: {url}
- Source: {source_type} · {sub_source}
- Score: {score}/10
- Published: {published_time}
- Content: {content}
- Comments: {comments}  ← omit this line entirely if no comments data

**Media manifest entry:**

{article_media_manifest}

**Normalized media config:**

{normalized_media_config}

Current Hero switch: `article_hero={true|false}`

**Article template** (fill every placeholder section):

{article_template}

**Writing guide** (follow strictly):

{writing_guide}

**Media rendering rules:**
- Use the successful Hero image as `{hero_image}` when `article_hero` is true, using its `article_path`.
- When `article_hero=false`, set `{hero_image}` to an empty string.
- Distribute each successful inline image at most once among `{core_content_images}`, `{methods_images}`, and `{impact_images}` according to its caption or alt text and the section meaning, using its `article_path`.
- Render every used image as Markdown followed by an italic caption with an original-source link:
  `![{alt_or_title}]({article_path})`
  `*图：{caption_or_alt}。来源：[原文]({source_url})*`
- If both `caption` and `alt` are empty, omit the empty `图：` portion and render only `*来源：[原文]({source_url})*`.
- Set every failed, unused, or unavailable media field to an empty string.
- Never reference a manifest failure or invent a local path.

**Output:** Write the completed article to:
`{base_dir}/{YYYY-MM-DD}/articles/{article_slug}-{lang}.md`

- `{article_slug}` = the current item's exact `article_slug` from `selected.json`
- `{lang}` = language code from config (e.g. `zh`)

Do not return the article text in your response. Write the file and confirm the path written.
---

### Dispatch

Call Agent once per top-N item with the above prompt (all calls in a single message, in parallel). Wait for all agents to complete before proceeding to Phase 6.

Collect each agent's reported output path and any errors for the Phase 6 report.

## Phase 6: Completion Report

- Total items fetched, items selected, `downloaded_count`, `skipped_count`, `failure_count`, generated file count and list of paths, any errors
- Read `downloaded_count`, `skipped_count`, and `failure_count` from `media-manifest.json`; use 0 for all three when media is disabled or the manifest is unavailable. `skipped_count` means candidates not requested because they exceeded `max_inline_images`; requested candidates rejected for MIME, size, timeout, or empty content remain failures.

## Notes

- The fetch script handles all network requests. Do not use WebFetch or curl for source data.
- All AI analysis is done by Claude in-context. No external AI API calls.
- If 0 items are fetched, skip phases 3–5.
- RSS `content` fields may contain multiple article snippets separated by `--- From rss ---`. When scoring or writing articles, use only the text before the first separator as the primary content.
