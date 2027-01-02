---
name: legal-citation-comprehensive
description: 全面法学引注诊断、补全与格式化工具。用于检查混乱脚注、识别缺失要素、说明应去哪里查找缺失信息，并在用户提供来源文件、法条、案例或网页信息时生成符合《法学引注手册（第二版）》的中文/外文法律脚注。适用于法学引注、脚注检查、引注修正、引用格式转换、法律文献引用、法条脚注、案例脚注、论文引注。
---

# Legal Citation Comprehensive

## Role

This skill is the citation brain. It diagnoses and generates citation text. It does not edit Word files directly; use `legal-citation-automator` for DOCX insertion.

Primary rule: never invent missing bibliographic facts. If a required element is absent and cannot be extracted from a provided source, mark it as `[待补: 要素名]` and tell the user where to find it.

格式初筛可以直接运行。需要核对原文时可直接查看随附的[《法学引注手册（第二版）》](assets/Law_Journal_Citation_Handbook_2025.pdf)。按条号查询可直接运行 `python3 scripts/handbook_lookup.py --rule 13`，也可以[浏览全部规则](references/handbook_rule_index.md)。

随附索引覆盖第 1 至 150 条，保有条文、示例和原书 PDF 页码。按本稿涉及的体例一次查齐适用条文，同一批引注共用这次查询，再逐条核对各自的格式和上下文。索引中的 OCR 若有重影、标点冲突或示例版式不清，直接打开标注的 PDF 页。常见体例的内置配置见 `scripts/citation_profiles.py`。

Weak-agent guardrail: if you are unsure, do not improvise. Follow `references/operator_guardrails.md` exactly. A citation answer is not complete unless it states the source type, missing elements, lookup path, suggested format, and relevant handbook rule numbers.

## Quick Workflow

1. Classify the citation type.
   - 已知条号时用 `python3 scripts/handbook_lookup.py --rule 51 55` 一次取出相关条款的完整索引正文、示例及对应 PDF 页序。按实际体例替换条号。同一批相同体例可复用已读规则。知道文献类型时，可用 `python3 scripts/handbook_lookup.py --type 期刊论文 网络文献` 一次取得两种体例所列的条文和示例，重复条号只返回一次。还可加 `--rule 8 10` 补充本次适用的通用规则。
   - Use the built-in profiles in `scripts/citation_profiles.py` or optional local `references/citation_rules.json` for required elements, templates, and handbook anchors after locating the relevant full rules.
   - Use `references/handbook_rule_index.md` to browse the text; use `assets/Law_Journal_Citation_Handbook_2025.pdf` for final verification when OCR ambiguity matters.
2. Extract existing elements from the messy footnote or supplied source.
3. Diagnose missing required and optional elements.
4. Give source lookup guidance from `references/source_lookup_guide.md`.
5. Generate a standard citation.
   - If complete: output the final footnote.
   - If incomplete: output a placeholder version and a precise checklist.
6. If the assignment explicitly requires statutory text in footnotes, apply its course-specific instructions:
   - If正文 only names a statute article, the footnote should include the article text.
   - If正文 already quotes the full article and the footnote adds nothing, omit the footnote.
7. Run `python scripts/self_test.py` after changing this skill or before distributing it.

网络文献按第51、53、55条核对。需要列出网址时，把核准的原文网址完整列在相应脚注的上传日期之后，以逗号隔开。用户指定脚注和书目均列网址时，两处逐一核对。第55条对过长网址另有规定。作业字数另行核算，不能据此省去核准稿的引注要素。

同注并列多个案例时，先把已核准的案名和网址逐项配对。可在整篇检查时加 `--case-urls pairs.json`，文件内容采用 `[{"case_name":"甲诉乙案","source_title":"案例合集","url":"https://example.org/a"}]`。同一案例引用不同发布稿时填写各自的 `source_title`，取出处书名号内的文字。扫描会比较脚注、尾注与书目中同案同一出处的链接，报告互换或待核差异。核准清单进入整篇复核记录，修改清单后重新生成记录。

期刊论文按第43条核对刊年、卷期等信息。适用第45条的杂志或第47条的台湾地区特殊体例，可在该来源的复核记录写 `periodical_basis`，说明所据的刊物类型或版式。多来源分别填写。

脚注和文末书目分别按其实际载体核对出版信息。期刊的刊年、期次取自刊名之后，报纸的日期、版次取自报纸出处，文章题名中的相同数字不能代填。刊名的版别按第43条写在书名号内。集刊按第44条核对卷辑、出版社、出版年及版权页署名；台湾地区期刊的卷期按第47条从原刊。网页区分上传日期与访问日期。确定的中文纸质出版物若仅记录外文专门条款，应重新核对所用中文著录条款。

## Deterministic Helper

For a first-pass report, run:

```bash
python scripts/citation_diagnose.py --text "王名扬《美国行政法》第18页"
```

Or:

```bash
python scripts/citation_diagnose.py footnotes.txt --json
```

The script provides classification, present/missing elements, source lookup hints, and a source-preserving suggestion. For DOCX run `python3 scripts/citation_diagnose.py --docx final.docx --json`. For plain body text use `--body-file`; use `--notes-json` and `--current-note` for repeat references when the display numbering is known. DOCX checks require `lxml`.

单条引注和正文纯文本检查的 `checked` 表示已运行的静态检查未发现问题。Word 格式检查和可选复核记录见下文。

## 整篇文章交付

先查《法学引注手册》适用条款，按正文引注、脚注、尾注和文末书目的位置检查格式。按第8条，学术文献的概括引用使用“参见”。直引一般省略引领词，法条、案例可以省略。按第13条检查略引指向，再按第8条处理引用方式。引号内仅是术语时，仍可能属于概括引用。一注多来源时，结合引领词作用范围核对。

```bash
python3 scripts/citation_diagnose.py --docx final.docx --json
```

引用方式由调用方在复核记录对应的脚注或尾注条目填 `citation_use: direct` 或 `citation_use: paraphrase`。程序按输入的引用方式检查引领词。一注混用直引与转述时，按来源顺序填写数组，例如 `["direct", "paraphrase"]`。数组长度应与诊断报告的来源段数一致。没有引领词的学术文献需要判定引用方式。合乎第13条条件的“同上注”可以沿用前注的“参见”。若引注意图已清楚，可按书后《编写说明》第140页记录省略引领词的格式例外。

`static_checks_passed` 表示静态扫描未发现问题。整篇定稿由调用方按手册复核正文、每条脚注、每条尾注和每条书目。脚注和尾注分别填入记录中的 `footnotes` 和 `endnotes`，即使两处 ID 相同也分别核对。文本框内有书目标题时，按框内段落逐条复核。用报告内 `handbook_review.record` 填核对意见、适用条号及例外，回读实际交付文件。书目按段落索引编号，未自动识别的区域在相应分区核对意见内逐条补核。一条脚注、尾注或书目并列多个来源时，报告按原文顺序生成 `sources`。调用方为每个来源填写 `confirmed` 和 `finding`；适用条号可以在整条的 `handbook_rules` 合并填写，也可分别填在各来源。单一来源沿用整条记录。报告会指出哪些来源尚未复核，或所列条号与已识别的著录体例明显不符。只有该文件的格式复核记录完整且没有未处理的问题，`citation_format_passed` 才为真。原文、资料真实性和出处能否支持正文由调用的 AI 单独核对。

```bash
python3 scripts/citation_diagnose.py --docx final.docx --review-record format-review.json --json
```

普通 `--docx` 定稿命令在缺少复核记录时返回 2，确定错误返回 1，复核完成返回 0。开发或初筛时用 `--scan-only` 单独查看静态结果。记录绑定成稿、诊断版本和实际复核依据。通常直接使用全条文索引；使用同版本原版 PDF 也可复核。依据变化时，重新核对成稿。已确认的格式错误需要改正后重新扫描。当页眉、页脚、图片或非标准格式含引注时，调用方还要按手册核对这些位置。

## Standard Answer Shape

When responding to a user, use this shape unless they ask for something else:

```text
识别结果：
- 类型：
- 置信度：

已有要素：
- ...

缺失/需确认要素：
- ...

去哪里找：
- ...

建议格式：
...

注意：
- ...
```

## Source Extraction Rules

- PDF book: inspect cover, copyright page, title page, table of contents area. Use copyright page for publisher, year, edition.
- PDF article: inspect first page and page headers/footers. Use article first page for author, title, journal, year, issue, start page.
- Statute or judicial interpretation: prefer official databases or PKULaw MCP when available. Capture full official name, article number, paragraph/item, current validity, and article text if needed.
- Case: capture case name, court, docket number, document type, source series/database. Public bulletin, guiding case, and People’s Court Case Library entries use their own formats.
- Web source: capture author if available, article title, platform/site, publication date, URL, and access date.

## Important Rules

- Chinese books: `作者：《书名》，出版社年份年版，第X页。`
- Chinese journal articles: `作者：《论文名》，载《期刊名》年份年第X期，第X页。`
- Edited collections: `作者：《文章名》，载编者主编：《书名》，出版社年份年版，第X页。`
- Statutes: `《法律名称》第X条第Y款第Z项。` Use Arabic numerals.
- Normative documents: include document number when available, e.g. `《文件名称》（发文字号）。`
- Cases: cite by actual source. Use the People’s Court Case Library entry number for Case Library citations under rule 90; ordinary judgments generally use the docket number.
- 按第87—91条判别案例的实际出处。裁判文书核对法院、案号和文书类型，行政处罚或复议决定核对机关、决定文号和文书类型。案例来自报刊或纸质选编时，核对报道或选编的出版信息。指导性案例核对发布机关、案例序号和发布年份；入库案例核对完整入库编号。正文已经交代案名时，脚注可以省略，由调用方结合实际脚注标记确认。
- 评注按文献引用，区分被评注条号和评注边码。页码等连续数字区间用短横线。首引司法解释结合正文与相应脚注核对文号，不拿文末书目替代。
- 再次引用按第13条核对。两注紧邻、所引文献完全相同且没有其他文献干扰时，可写“同上注”。其他略引按“同前注〔X〕”后接作者、题名和定位的顺序，概括引用在略引前加“参见”。
- Direct quotation: no `参见`; indirect or conceptual borrowing: use `参见`; secondary citation: use `转引自`.

## Full Handbook Coverage

Use the bundled index or the original PDF to review the applicable rules:

- Rules 1-24: general citation principles, citation placement, repeat citation, punctuation, article metadata.
- Rules 25-49: printed Chinese publications, authors, editors, translators, titles, editions, publisher/year, pages, chapters.
- Rules 50-58: online, electronic, broadcast, television, and audiovisual materials.
- Rules 59-65: unpublished materials, interviews, private correspondence, internal materials, conference papers, theses, archives.
- Rules 66-86: Chinese legal and official documents, laws, regulations, normative documents, standards, reports, white papers, Hong Kong/Macau/Taiwan legal documents, foreign law, treaties, UN documents.
- Rules 87-91: judicial cases.
- Rules 92-94: statistical data and charts.
- Rules 95-115: foreign-language principles, English sources, English law, English cases.
- Rules 116-122: French sources.
- Rules 123-128: German sources.
- Rules 129-134: Italian and Roman law sources.
- Rules 135-142: Russian sources.
- Rules 143-150: Japanese sources.

For any source type not explicitly represented in `citation_rules.json`, search `handbook_rule_index.md` by rule number or source name and reason from the indexed handbook text. If the OCR text is unclear, verify against the PDF asset.

## Reference Navigation

- `references/handbook_rule_index.json`: full machine-readable index of rules 1-150. Load/search this for exhaustive coverage.
- `references/handbook_rule_index.md`: readable version of the full index with raw line ranges.
- `references/citation_rules.json`: optional locally generated execution profiles; consult the indexed original rule for applicable details.
- `references/missing_elements_matrix.md`: quick checklist for missing elements by type.
- `references/source_lookup_guide.md`: where to find missing bibliographic facts.
- `references/operator_guardrails.md`: strict operating rules for other AI agents.
- `references/common_errors.md`: common mistakes and course-specific footnote traps.
- `references/citation_handbook_structured.md`: optional locally generated digest of the handbook.
- `assets/Law_Journal_Citation_Handbook_2025.pdf`: original handbook PDF for final verification when needed.

## Relationship to Other Skills

- `legal-citation-automator`: use after this skill has produced or approved footnote text; it handles DOCX insertion and compatibility checks.
- `legal-homework-formatter`: use for overall Civil Law homework layout, footnote style, and Word/WPS formatting.
- `pkulaw-legal-search`: use when missing law or case source facts require legal database retrieval.
