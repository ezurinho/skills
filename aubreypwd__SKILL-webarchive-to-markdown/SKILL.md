---
name: aubreypwd__SKILL-webarchive-to-markdown
description: Read, inspect, decode, identify, and optionally convert macOS .webarchive files. Use when a user asks to inspect a .webarchive, extract or understand its contents, recover the real page title or URL from a saved archive, compare archive contents with local files, or convert a .webarchive to Markdown or text.
---

# Webarchive Processing

Use this skill to inspect and process `.webarchive` files reliably.

The primary purpose of this skill is to help an agent read `.webarchive` data, identify what page was saved, extract the meaningful content from the archive, and use that extracted content to answer questions or compare it with other local sources.

Creating a `.md` or `.txt` file is optional and should only happen when the user asks for a conversion, export, or local working copy.

If repo-local instructions exist, follow them over this skill when they are stricter or more specific. Some repositories require converting relevant `.webarchive` files into local working `.md` files before using them as sources.

## Default workflow

1. Tell the user you are checking how to inspect the `.webarchive`.
2. Decode the main HTML resource with:

```bash
plutil -convert xml1 -o - 'FILE.webarchive' | xmllint --xpath 'string(//key[.="WebMainResource"]/following-sibling::dict[1]/key[.="WebResourceData"]/following-sibling::data[1])' - | tr -d '[:space:]' | base64 -D
```

3. Treat the decoded HTML as the primary source for inspection.
4. Determine the real page identity from the decoded HTML, not from the archive filename alone.
5. Use the decoded HTML to answer the user’s question, compare against other files, or extract the needed information.
6. Only create a converted output file such as `.md` or `.txt` if the user explicitly asks for that result.

Use the extraction pipeline inline by default. Do not create temporary decoded HTML files unless the inline workflow has already failed or a temp file is truly necessary for recovery.

Do not add extra inspection or conversion steps just because they might be convenient. If the standard `plutil | xmllint | base64 -D` pipeline is sufficient, use it directly and move on.

## What this skill is for

Use this skill when the user wants to:

- inspect what a `.webarchive` actually contains
- recover the real title, lesson, page, or URL from a saved archive
- extract readable content from a `.webarchive`
- compare a `.webarchive` against an existing local file
- verify whether local notes or Markdown match the archived page
- convert a `.webarchive` into `.md` or `.txt`

## How to identify the real page

Do not rely only on top-level metadata such as `WebResourceURL` or a generic `<title>`.

Prefer, in order:

- visible lesson or page title from rendered content
- active page heading such as the main `<h1>` or `<h2>`
- visible `Lesson X of Y` label
- active navigation link, especially an `aria-current="page"` link
- canonical or active page URL found in the decoded HTML

For app-like pages, the generic `<title>` may only identify the container or course, not the active lesson.

## Processing guidance

When using the decoded HTML for inspection or analysis:

- treat the decoded HTML as more authoritative than archive filenames or high-level plist metadata
- preserve the distinction between what is directly visible in the archive and what you are inferring
- look for visible body text, comments, labels, navigation, and other rendered content before drawing conclusions
- if the archive is noisy, malformed, or incomplete, say so plainly instead of pretending the extraction is reliable

If the user only wants to understand or read the archive, do not create new files by default.

Do not use `textutil` or similar secondary tooling unless the standard inline extraction pipeline has failed, proven insufficient, or the user explicitly asked for that tool.

## Optional conversion outputs

Only convert the `.webarchive` into a local file when the user explicitly asks for conversion, export, or a working copy.

Supported conversion targets include:

- `.md` for a Markdown working source
- `.txt` for a plain-text extraction when that is what the user wants

When converting, name the output from the actual page content, not the incoming archive filename.

## Markdown conversion rules

If the user explicitly asks for Markdown output:

- keep the output faithful to the decoded HTML
- do not summarize, paraphrase, rewrite, or clean up extracted page content
- produce a near-literal Markdown transcription of the visible archived page content
- preserve wording, section order, headings, labels, visible body text, visible comments, visible counts, and visible labels such as `Like`, `Reply`, `See more`, and `See less`
- preserve obvious blank gaps or media placeholders rather than silently collapsing them away
- keep any added transcript or supporting material clearly separate from the literal page transcription

Use Markdown only as a formatting container for the archived content. Do not convert the page into a cleaner summary or a more concise outline.

## Text conversion rules

If the user explicitly asks for `.txt` output:

- extract the readable page text in source order as cleanly as possible
- avoid summarizing or paraphrasing the content
- keep the result as a direct text representation of the archive rather than an interpretation
- note when visible structure, comments, or media placeholders do not translate cleanly into plain text

## Merge-forward rules for conversions

If the user asks for a converted file and a file for the same topic already exists:

- compare the existing file with the decoded HTML
- use the archive as the primary source for archived page content
- preserve useful existing material such as transcripts, notes, source links, manual clarifications, and other non-conflicting additions
- do not let older summarized or paraphrased content replace a more literal extraction from the archive
- keep merged additions clearly separate from the literal page transcription or text extraction

## Verification

When answering questions from the archive, verify that your conclusion matches the decoded HTML.

When producing a converted file, verify:

- the title matches the actual page
- the source URL is correct when available
- the visible page body is represented faithfully and in source order
- important visible lists, headings, lesson navigation, comments, labels, and counts are not silently dropped
- the result reads like an extraction of the archive, not a summary or interpretation

Keep verification pragmatic. Verify enough to confirm the extraction is accurate and complete for the task at hand, but do not over-investigate once the key visible content and required preserved additions are confirmed.

## Backup handling

If the user explicitly asks to convert a `.webarchive` into a local file and wants to preserve the original archive:

- keep the original `.webarchive` as a backup
- use content-based filenames for retained backups when organizing them
- only delete an original archive if the user explicitly wants deletion and the converted result has already been verified
