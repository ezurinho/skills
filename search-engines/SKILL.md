---
name: search-engines
description: Build and tune full-text search with inverted indexes, analyzers, relevance scoring, and synonyms
---

# Search Engines

## When to Use
- Users need to find items by typing words, not by navigating categories or filters alone.
- `LIKE '%query%'` has outgrown its welcome and is either slow or returns poor matches.
- You need relevance ranking (the best match first), not just "contains the string".
- Typo tolerance, stemming, synonyms, or multi-language support matter.
- You want faceted search, autocomplete, "did you mean?", or geo-search alongside text search.

## When NOT to Use
- Your data is small and already fits an in-memory filter.
- Users always know the exact ID or key they want (use a KV lookup).
- You need strong transactional consistency on search results (search indexes are typically eventually consistent).
- The dataset is highly structured and SQL predicates are enough.

## Core Principles
1. **Tokenization is the foundation:** A bad analyzer destroys recall and relevance no matter how clever the ranker.
2. **Indexing time is where relevance is built:** Field boosts, analyzers, and synonyms applied at index time dominate query-time hacks.
3. **Separate recall and precision:** First cast a wide net (recall), then rerank with richer signals (precision).
4. **Measure relevance, don't eyeball it:** Use judgement lists, NDCG, MRR, and online metrics (CTR, zero-result rate).
5. **Business logic belongs in boosts and filters, not in the ranker:** Recency, popularity, stock-in, and personalisation should be expressible as boosts or a function score.
6. **The query is user intent, not a string:** Parse, classify, and rewrite before it hits the index.
7. **Keep the index a derivative store:** The database remains the source of truth; reindexing from scratch should be routine.

## Step-by-Step Execution
1. Define the search use cases: what users search for, top 20 queries, top 20 zero-result queries.
2. Pick an engine (Elasticsearch, OpenSearch, Meilisearch, Typesense, Postgres full-text, Vespa) based on scale and features.
3. Design one index per document type; flatten joins into nested or parent-child sparingly.
4. Choose analyzers per field: standard, language-specific (english, french), edge n-gram for autocomplete, keyword for exact facets.
5. Define synonym and stopword lists; prefer synonym filters at search time so you can tune without reindexing.
6. Configure field-level boosts (title >> description >> body) and a function score for recency and popularity.
7. Build the indexing pipeline from the system of record with versioning and reindex support (alias swap).
8. Build a judgement list (query -> known relevant docs) and baseline NDCG before tuning.
9. Add autocomplete with a dedicated index or suggester; never reuse the main index as a prefix store.
10. Monitor zero-result rate, p99 latency, and top queries; iterate weekly on synonyms and boosts.

## Key Patterns / Examples

```json
// Elasticsearch index with analyzer, synonyms, and field boosts
{
  "settings": {
    "analysis": {
      "filter": {
        "en_synonyms": { "type": "synonym_graph", "synonyms": ["laptop, notebook", "tv, television"] },
        "en_stop":     { "type": "stop", "stopwords": "_english_" },
        "en_stem":     { "type": "stemmer", "language": "english" }
      },
      "analyzer": {
        "en_text": {
          "type": "custom",
          "tokenizer": "standard",
          "filter": ["lowercase", "en_stop", "en_stem"]
        },
        "en_search": {
          "type": "custom",
          "tokenizer": "standard",
          "filter": ["lowercase", "en_stop", "en_stem", "en_synonyms"]
        }
      }
    }
  },
  "mappings": {
    "properties": {
      "title":       { "type": "text", "analyzer": "en_text", "search_analyzer": "en_search" },
      "description": { "type": "text", "analyzer": "en_text", "search_analyzer": "en_search" },
      "brand":       { "type": "keyword" },
      "price_pence": { "type": "integer" },
      "in_stock":    { "type": "boolean" },
      "popularity":  { "type": "float" }
    }
  }
}
```

```json
// Query: multi-match with field boosts, filter, and recency/popularity boost
{
  "query": {
    "function_score": {
      "query": {
        "bool": {
          "must":   [{ "multi_match": { "query": "running shoes",
                                        "fields": ["title^3", "description"] } }],
          "filter": [{ "term": { "in_stock": true } }]
        }
      },
      "functions": [
        { "field_value_factor": { "field": "popularity", "modifier": "log1p", "factor": 1.2 } }
      ],
      "score_mode": "sum",
      "boost_mode": "sum"
    }
  }
}
```

```text
Reindex via alias swap (zero downtime):
  1. Create products_v2 with new settings.
  2. Backfill from DB.
  3. Catch up with incremental updates since backfill start.
  4. Switch alias `products` from v1 to v2 atomically.
  5. Delete v1 after a grace period.
```

## Anti-Patterns
**Bad:**
```sql
SELECT * FROM products WHERE name ILIKE '%' || $1 || '%' LIMIT 50;
```
**Good:**
```
Use a proper search engine with analyzers, stemming, and BM25 ranking.
```

**Bad:**
```
Synonyms baked into documents at index time, requiring full reindex for every change.
```
**Good:**
```
Synonyms applied at search time via the search analyzer; edit and reload without reindex.
```

**Bad:**
```
Autocomplete queries the main index with wildcard prefix (slow, bad relevance).
```
**Good:**
```
Dedicated edge n-gram index or completion suggester optimised for the prefix case.
```

## Checklist
- [ ] Analyzer chosen per language and per field.
- [ ] Stopwords and stemming configured correctly.
- [ ] Synonyms applied at search time for hot iteration.
- [ ] Field boosts reflect importance (title over body).
- [ ] Filters separated from full-text to enable caching.
- [ ] Function score for popularity/recency tuned and measured.
- [ ] Autocomplete on a dedicated structure.
- [ ] Zero-result and low-result queries monitored.
- [ ] Judgement list and NDCG baseline exist.
- [ ] Reindex with alias swap is routine and rehearsed.
- [ ] Query latency p99 under SLO.
- [ ] PII and access control honoured by document filters.

## Common Pitfalls
- **Wrong analyzer per language:** Using `standard` for English kills stemming recall. Mitigation: use language-specific analyzers.
- **Relevance tuned by eyeball:** Team argues without metrics. Mitigation: maintain a judgement list and compute NDCG/MRR.
- **Hard-coded boosts everywhere:** Query string packed with inline boosts no one understands. Mitigation: move logic into function scores or rescorers.
- **Reindex is scary:** Nobody dares touch mappings. Mitigation: invest in one-click alias-swap reindex and practice it.
- **Ignoring zero-result queries:** Top zero-result query should drive synonym and product work. Mitigation: weekly review.
- **Autocomplete reusing main index:** Slow and noisy suggestions. Mitigation: a dedicated completion index.

## Further Reading
- "Relevant Search" by Doug Turnbull and John Berryman — practical relevance engineering with Lucene-family engines.
- Elasticsearch / OpenSearch "Definitive Guide" and current docs — analyzers, query DSL, function scores.
- Lucene scoring docs — BM25 and TF-IDF foundations.
- Algolia and Meilisearch relevance blogs — product-oriented ranking patterns.
- "Search User Interfaces" by Marti Hearst — UX patterns that interact with ranking.
