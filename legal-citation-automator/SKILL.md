---
name: legal-citation-automator
description: 法学脚注 DOCX 执行器。用于把已经由 legal-citation-comprehensive 诊断、补全或确认过的法学引注插入 Word 文档，并进行 Word/WPS 脚注结构兼容性检查。适用于自动添加脚注、批量脚注修复、DOCX footnotes.xml 处理、脚注编号检查、脚注引用标记插入。不要把它当作引注规则大脑；复杂引注规则必须先交给 legal-citation-comprehensive。
---

# Legal Citation Automator

## Role

This skill is the DOCX execution layer. It inserts or repairs footnotes only after citation text has been diagnosed and approved by `legal-citation-comprehensive`.

Do not invent citation content here. Do not rely on this skill to decide legal citation format. Use the comprehensive skill first for source type, missing elements, and final footnote wording.

The calling AI reviews the cited content and sources. This skill takes approved citation text and handles citation placement, preservation and DOCX integrity.

## Safe Workflow

1. Run `legal-citation-comprehensive`.
   - Diagnose each messy footnote or citation candidate.
   - Search the full handbook index for non-trivial or unusual sources.
   - Produce either final citation text or a `[待补]` checklist.
2. Prepare a citation insertion plan.
   - Each item must include the exact body text anchor or paragraph/run location.
   - Each item must include final footnote text, the applicable handbook rule numbers.
   - 用户或核准稿要求列出的原文网址填入可选字段 `required_urls`，并逐条保留在 `footnote_text` 里。
   - 同注列多个有网址的案例时，填写 `case_urls`，例如 `[{"case_name":"甲诉乙案","source_title":"案例合集","url":"https://example.org/a"}]`。从核准稿取对应关系。对同名案件的不同发布稿，分别填入出处标题和网址。
   - 期刊按第43条。采用特殊杂志或台湾地区体例时，可用 `periodical_bases` 按来源序号说明，如 `{"2":"原刊版权页标为时事杂志，按第45条著录"}`，并在 `handbook_rules` 列对应条号。
3. Insert footnotes using OOXML, preserving the existing document structure.
4. Verify:
   - every `w:footnoteReference` has a matching `w:footnote`;
   - separator IDs remain `-1` and `0`;
   - existing footnotes keep their original text and actual repeat-citation destinations;
   - existing endnotes keep their text, order and body anchors when a footnote is added;
   - the saved footnote text and anchor match the approved plan;
   - footnote text style matches the target document/template;
   - DOCX zip, content types, and relationships are valid.
5. 成稿交付时，用格式技能的 `--docx` 和 `--review-record` 核对实际输出文件。执行器的写入成功只确认本次写入和相应检查。

## Input Contract

The safe input to an insertion script is a JSON array:

```json
[
  {
    "anchor_text": "依《民法典》第153条第1款",
    "placement": "after_anchor",
    "footnote_text": "《中华人民共和国民法典》第153条：“……”",
    "handbook_rules": [66, 70]
  }
]
```

Required fields:

- `anchor_text`: exact text in the body. Use `paragraph_index` or `occurrence` to disambiguate when the location is confirmed.
- `placement`: `after_anchor`. Put the complete sentence in the anchor when the marker belongs at its end.
- `footnote_text`: final text from `legal-citation-comprehensive`.
- `handbook_rules`: record the applicable format rules. 学术引注的引领词无法表明引用方式时，由调用方在 `citation_use` 填 `direct`、`paraphrase`，混合引用可按来源顺序列出两者。 See `references/api_reference.md`.

## When to Refuse Editing

Do not modify the DOCX when:

- the footnote text contains `[待补: ...]`;
- the comprehensive skill has not supplied handbook rule numbers;
- the anchor appears multiple times and the user has not clarified which instance;
- the source is a PDF/book/article but required bibliographic facts are absent;
- the requested citation format conflicts with the handbook and no user override is explicit.

Instead, produce a citation repair report using the comprehensive skill output.

## Scripts

- `scripts/diagnose_with_comprehensive.py`: wrapper that calls the comprehensive skill diagnostic script when available.
- `scripts/add_footnotes.py` (or `scripts/automate_citations.py`): approved-plan insertion. Run `--help` for the CLI. DOCX operations require `lxml`.
- `scripts/docx_compat_check.py`: final DOCX compatibility gate.
- 旧版识别、解析和示例命令会提示当前入口。单独修复已有脚注编号时，先检查引用对应关系。

## Important DOCX Rules

- The clean template pattern is separator footnotes `-1` and `0`; a regular note ID `1` is valid.
- 保留原件，输出到单独的 DOCX。会改变既有略引指向的插入停止；执行器检查通过后，再按课程或模板核验实际渲染。
- Never create a body `footnoteReference` without a matching `footnote` definition.
- Never add footnote definitions without confirming the body reference was actually inserted.
- If multiple anchors match, pause and ask for clarification.
- For Civil Law homework, combine with `legal-homework-formatter` so footnote style remains 小五、左对齐、单倍行距、段前后 0、首行不缩进.

网址随所在引注排在同一段内。保留日期后的逗号和完整网址，由 Word 自然折行。写入脚注或书目时，不在网址前插入手动换行或新段落，不在网址中插入空格或软回车。检查实际成品中的可见文字；如已设为超链接，再核对点击目标。最终渲染页用于确认实际折行效果。

长网址随文折行的检查使用 `python3 scripts/check_url_pages.py 成稿.docx --pdf 同稿导出.pdf --images 待查看的页面`。优先使用从最终排版软件导出的同稿 PDF；省略 `--pdf` 时工具用 LibreOffice 渲染一份临时副本。页面读取需要 PyMuPDF，重新渲染还需要可运行的 `soffice`。默认定位至少40个字符的网址，可用 `--min-length` 调整选页范围。查看报告列出的页图，检查网址开始处、上一行留白及折行后的可读性。退出码 2 提示定位不全、可能有较大留白或渲染失败；退出码 0 表示定位检查结束，版面观感以相应页图为准。

## Relationship to Comprehensive Skill

Use `legal-citation-comprehensive` as the authoritative source for:

- source classification;
- missing element diagnosis;
- full handbook rule lookup;
- standard footnote wording;
- direct/indirect quotation analysis;
- repeat citation forms.

This skill is successful only when the final DOCX structure is valid and the citation content has already been validated.
