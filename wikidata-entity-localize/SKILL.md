---
name: wikidata-entity-localize
description: Translate proper nouns (place names, cities, countries, districts, airports, train stations, hotel/fashion/tech brands, artists and musicians, sports competitions, landmarks) into target languages using Wikidata's official multilingual labels and aliases. Use when the user asks to translate / localize / 翻译 / 本地化 a place name, brand, artist, or travel-related term into another language, wants the native or local name (当地翻译 / 本地化名称 / native name) and aliases (别名 / alias / 别称) for a proper noun, asks for a term in Japanese / Korean / 繁體中文 / 简体中文 / French / German / Spanish / Russian / Arabic / Thai etc., provides a CSV of words with target-language columns for batch translation (批量翻译 / CSV 翻译), or wants a per-language coverage / fill-rate report. Handles Latin / CJK / Cyrillic / Arabic / Thai input scripts. NOT for free-form sentence or paragraph translation — proper nouns and travel-related entities only.
license: MIT
compatibility: opencode
---

# Wikidata Entity Localize

Translate a word to any language using Wikidata's multilingual labels + aliases. Public API, no key. Two modes:

1. **Single-word lookup** — one term → translations in N languages.
2. **CSV batch** — a CSV of words × N target languages → translation CSV + coverage report.

Wikidata is the source. When a term has no Wikidata item (invented brand, obscure street) the skill reports `not_found` rather than guessing.

## When to use

- User gives a term + target languages: "把 Prada 翻译成日语和俄语和阿拉伯语"
- User asks for the local/native name of a place or brand
- User provides a CSV/list of terms and wants all translations + aliases
- User asks for a coverage report of how many terms have translations in each language

## When NOT to use

- Free-form sentence translation → use a general translation model, not this skill
- The term is not a proper noun (city / brand / person / event / landmark / travel noun) — Wikidata coverage is thin for generic nouns
- Real-time or paywalled brand names not yet on Wikidata

## Setup

Scripts require Python 3.8+ (stdlib only, no `pip install`). No environment variables. Wikidata API is public.

Rate limiting: the client paces requests at 2s each and respects 429 `Retry-After`. Batches of ~50 terms take ~2 minutes.

## Mode 1: single-word lookup

```
python3 lookup.py "WORD" --to "lang1,lang2,..." [--type HINT] [--qid QID] [--json]
```

Arguments:
- `WORD` — the term. Any script (Latin/CJK/Cyrillic/Arabic/Thai).
- `--to` — comma-separated target languages. Wikidata codes: `ja ko zh-hk zh-tw ru th ms vi ar fr it es de en`.
- `--type` (optional) — disambiguation hint: `place | city | country | airport | station | district | brand | hotel | artist | competition`. Strongly recommended for common words.
- `--qid` (optional) — skip search, use a specific Q-id (after user picks from candidates).
- `--json` — machine-readable output.

Exit code: 0 = resolved, 2 = ambiguous, 3 = not_found.

### Example — successful lookup

```
$ python3 lookup.py "Barcelona" --to "ja,zh-hk,fr,ru" --type city
[resolved]  Barcelona  ->  Q1492  (Barcelona)
  ja       バルセロナ  [aliases: バルセロナ市]
  zh-hk    巴塞隆拿  [aliases: 巴塞隆納市; 巴塞隆納]
  fr       Barcelone  [aliases: Ville de Barcelone]
  ru       Барселона  [aliases: Барселона (город); Барселона (Каталония)]
```

### Example — CJK input

```
$ python3 lookup.py "富士山" --to "en,ko" --type place
[resolved]  富士山  ->  Q39231  (Mount Fuji)
  en       Mount Fuji  [aliases: Fujiyama; Mt. Fuji; Fuji-san]
  ko       후지산  [aliases: 후지 산; 후지 야마]
```

### Example — ambiguous term (agent must ask user)

```
$ python3 lookup.py "Barcelona" --to "ja"
[ambiguous] Barcelona  ->  6 candidates:
  Q1492        Barcelona                    score=110  | city in Catalonia, Spain
  Q7156        FC Barcelona                 score=100  | football club
  Q174114      Barcelona                    score=95   | municipality in Philippines
  ...
Re-run with --qid QID to pick one.
```

When output is `[ambiguous]`, show the candidate list to the user, ask which one they mean, then re-run with `--qid Q1492`.

### JSON output

`--json` returns the full structure for programmatic use. Shape:

```json
{
  "input_word": "Barcelona",
  "status": "resolved",
  "wikidata_qid": "Q1492",
  "en_label": "Barcelona",
  "translations": {
    "ja":    {"name": "バルセロナ", "aliases": ["バルセロナ市"]},
    "zh-hk": {"name": "巴塞隆拿",   "aliases": [...]}
  },
  "candidates": []
}
```

## Mode 2: CSV batch

```
python3 batch.py INPUT.csv OUTPUT.csv --to "lang1,lang2,..." [--type-default HINT] [--coverage REPORT.md]
```

### Input CSV format

Required column: `word` (or the first column if `word` is absent).

Optional columns:
- `type` — per-row entity-type hint. If absent, uses `--type-default` (also optional).
- `qid` — force a specific Q-id for this row (skips search; used after user picks from ambiguous candidates).

Header synonyms auto-detected: `word|term|name|词|名称|地名|品牌`, `type|entity_type|类型`, `qid|q_id|wikidata_id`.

Example input (`input.csv`):
```csv
word,type
Tokyo,city
Barcelona,city
Prada,brand
Ritz-Carlton,brand
Mount Fuji,place
```

### Output CSV

Columns: `word, qid, status, en_label`, then interleaved `name_<lang>, alias_<lang>` per target language.

Example (`output.csv` with `--to ja,zh-hk,fr`):
```csv
word,qid,status,en_label,name_ja,alias_ja,name_zh_hk,alias_zh_hk,name_fr,alias_fr
Tokyo,Q7473516,resolved,Tokyo,東京,日本東京;東京都,東京,,Tokyo,
Barcelona,Q1492,resolved,Barcelona,バルセロナ,,巴塞隆拿,巴塞隆納市,Barcelone,Ville de Barcelone
Prada,Q193136,resolved,Prada,プラダ,,普拉達,,Prada,
```

`status` values: `resolved | ambiguous | not_found`. Ambiguous rows have empty `qid` and empty translations — flag those for user review.

### Coverage report

Written to `<output_csv>_coverage.md` (override with `--coverage`).

```markdown
# Localization Coverage Report

- Input rows: **5**
- Resolved to Wikidata: **5** (100%)
- Target languages: **ja, zh-hk, fr**

| Target lang | name filled | alias filled | name rate |
|-------------|-------------|--------------|-----------|
| ja | 5 | 2 | 5/5=100% |
| zh-hk | 5 | 3 | 5/5=100% |
| fr | 5 | 1 | 5/5=100% |

## Under-covered (<80%)
- (none)
```

## Files

- `scripts/wd_client.py` — Wikidata Action API client (rate-limited, 429-aware).
- `scripts/resolver.py` — pure resolution: search + score + disambiguate. See `references/disambiguation.md` for scoring rules.
- `scripts/lookup.py` — single-word CLI.
- `scripts/batch.py` — CSV batch CLI.
- `references/disambiguation.md` — scoring policy + supported entity types.
- `references/csv-formats.md` — full CSV column spec and examples.
- `tests/` — smoke test scenarios (see `tests/README.md`).

## Rules

1. **Never guess translations.** Only report what Wikidata returns. Missing lang → empty cell.
2. **Reject Wikimedia meta items** (disambiguation pages, list articles, templates) via P31 hard-reject.
3. **Ambiguous → user review.** Show candidates, ask user to pick, re-run with `--qid`.
4. **zh-hk / zh-tw fallback**: zh-hk → zh-hant → zh-hans → zh (and same order for zh-tw). Handled automatically.
5. **Entity type hint matters**: always ask the user for `--type` (or a per-row `type` column in CSV) when the term is a common word — improves accuracy dramatically (e.g. "Barcelona" the city vs FC Barcelona vs Freddie Mercury's album).
6. **Rate limits are real**: for batches >50 terms, warn the user this will take several minutes and run once (not re-invoke on each row).

## Agent workflow

For single-term requests:
1. Confirm target languages with the user.
2. If the term is common or generic, ask which entity type (city/brand/artist/...).
3. Run `lookup.py`; if ambiguous, present candidates and ask the user to pick.
4. Re-run with `--qid` if a pick was made.
5. Report translations back in a clean human format.

For CSV batch requests:
1. Preview the input file structure; confirm the `word` column and optional `type` column.
2. Confirm target languages.
3. Run `batch.py`; for large batches (>50 rows), note the ETA (~2s/row).
4. After completion, read the coverage report and highlight under-covered languages.
5. List `ambiguous` and `not_found` rows for the user to resolve manually (via `qid` column or drop).
