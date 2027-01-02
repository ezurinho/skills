---
name: src-r-r__bibliocommons-search-skill
description: Search any BiblioCore-powered public library catalog (Seattle, Austin, Boston, San José, Multnomah County, ...), check per-branch availability, look up single titles, and discover facet values — via the gateway's public JSON API. Use when the user asks to find a book at a BiblioCore/BiblioCore-based public library, check availability at any branch, look up a record by metadataId, or work with a library slug on gateway.bibliocommons.com.
---

# BiblioCore Catalog (any library)

BiblioCore powers hundreds of public-library catalogs. Each library's SPA
catalog has a public JSON gateway:

    https://gateway.bibliocommons.com/v2/libraries/{SLUG}

Reads need only `Accept: application/json` — no auth, no cookies. This
skill ships **`scripts/bcg.py`**: a stdlib-only (urllib) client + CLI,
parameterized by slug, no third-party dependencies (Python 3.8+).

## CLI

```bash
SCRIPT=scripts/bcg.py   # from this skill's directory

python3 $SCRIPT info <slug>            # validate slug + library record
python3 $SCRIPT search <slug> <query> [--type T] [--sort S] [--limit N]
                                       [--page N] [--filter FIELD=VALUE]...
python3 $SCRIPT new <slug> [--limit N]             # newly-acquired titles
python3 $SCRIPT bib <slug> <metadataId>            # full details, one bib
python3 $SCRIPT avail <slug> <metadataId>          # per-branch availability
python3 $SCRIPT branches <slug> <metadataId>       # branch code → name map
python3 $SCRIPT facets <slug> <FIELD> <query> [--type T]
python3 $SCRIPT help
```

`--type` is one of: `keyword` (default), `title`, `author`, `subject`,
`series`, `tag`, `bkw` (ISBN/identifiers), `smart`, `catalogue`, `bl`.
`--sort`: `RELEVANCY` (default), `TITLE`, `AUTHOR`, `PUBLISHED_DATE`,
`UGC_RATING`, `NEWLY_ACQUIRED`.

## Python API

```python
import sys; sys.path.insert(0, "<this skill>/scripts")
import bcg

bcg.info("seattle")                          # library record or CatalogError
bcg.search("seattle", "river town", limit=10)
    # -> {"count","page","limit","pages","results":[flattened bibs],
    #     "did_you_mean","facets","sort_options"}
bcg.search("seattle", "murakami", search_type="author",
           filters={"FORMAT": ["BK", "EBOOK"]})   # scalars auto-wrap in []
bcg.new_arrivals("seattle")                 # browse, last ~180 acquisitions
bcg.bib("seattle", "S246C...")              # full id required
bcg.availability("seattle", "S246C...")     # -> {"overall", "branches", "digital_formats"}
bcg.branches("seattle", "S246C...")         # {code: name} from one response
bcg.facet_values("seattle", "FORMAT", "murakami")
bcg.CatalogError                            # non-2xx; has .status
```

Flattened result fields: `id, title, subtitle, author, year, publisher,
series, isbn, description, cover, formats, super_formats, call_number,
subject_headings, genres, edition, rating,
availability:{status,status_type,available,held,total,on_order}`.

## Discovering a new library (workflow)

1. **Validate the slug** — `python3 $SCRIPT info <slug>` (or `bcg.info`).
   `GET /v2/libraries/{slug}` returns 200 + the library record
   (`longName`, `shortName`, `siteId`, `domain`, `id`) for a valid slug;
   404 `SiteNotFoundError` for an unknown one; 410 Gone if the site was
   decommissioned.
2. **Record-id format** — per-library: `S{libraryId}C...` (e.g. Seattle
   id 246 → `S246C...`; multcolib id 152 → `S152C...`). Use full ids
   everywhere; numeric-only ids 500.
3. **Branch codes** — there is no branch list endpoint (`/locations`
   500s on many gateways). Discover codes from any `avail` response:
   `bcg.branches(slug, <any bib id>)` → `{code: name}`.
4. **Facet values** — `bcg.facet_values(slug, FIELD, <query>)` (the
   gateway 422s without `query`+`searchType` params, so always pass a
   query). Field ids: FORMAT, SUPERFORMAT, TOPIC_HEADINGS,
   GENRE_HEADINGS, GEO_HEADINGS, PUBLISHED_DATE, LANGUAGE, LANGUAGES,
   PRIMARY_LANGUAGE, AUTHOR, AUDIENCE, FICTION_TYPE, CIRC, UGC_RATING,
   STATUS, ON_ORDER ("true"), NEWLY_ACQUIRED, TAG_GENRE, TAG_ABOUT,
   TAG_TONE, TECHNICAL_DIFFICULTY.

Known-good slugs (verified 2026-12): `multcolib` (Multnomah County),
`seattle` (SPL), `austin` (APL), `bpl` (Boston Public), `sjpl` (San José
Public).

## Gateway facts (verified live)

- Search: `POST .../bibs/search`; body **requires** `query` +
  `searchType`. Filters are `f_<FIELD>` keys with **array** values (OR
  within a field). Sort: body key `sort`, **uppercase**.
- `searchType` `bl` = browse: new arrivals = `query: "nw:[0 TO 180]"` +
  `sort: "NEWLY_ACQUIRED"`. `contributor`/`identifier`/`genre`/
  `callnumber` 500 — don't use.
- Single bib: `GET .../catalogbibs/{metadataId}`. `entities.bibs[id]` =
  full briefInfo + availability; `entities.catalogBibs[id].fields` →
  `PUBLICATION` item = publisher string; top-level
  `catalogBib.manifestations` = sibling editions. (`GET .../bibs/{id}`
  is 404.)
- Per-bib availability: `GET .../bibs/{metadataId}/availability` →
  `entities.bibItems` (per copy: `branch.{code,name}`, status, dueDate,
  callNumber, collection) + `entities.availabilities` (bib-level
  aggregate, keyed by metadataId).
- Did-you-mean: `didYouMeanQuerySuggestion` / `didYouMeanResultCount` in
  search responses.
- Events are disabled on at least multcolib (`GET .../events` → 403).
- The gateway read-timeouts under load: `bcg.py` retries 3 attempts with
  1s/3s backoff on network errors (non-2xx is not retried).
