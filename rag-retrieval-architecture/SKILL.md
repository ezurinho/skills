---
name: rag-retrieval-architecture
description: Use when building retrieval-augmented generation — chunking, embeddings, hybrid search, re-ranking, eval
---

# RAG Retrieval Architecture

## When to Use
- Building question-answering over a private corpus (docs, tickets, code, PDFs)
- Grounding an LLM in fresh or proprietary data that cannot fit in the context window
- Replacing keyword search with semantic retrieval
- Reducing hallucinations by citing source passages
- Combining structured and unstructured data in a single answer path
- Scaling a prototype RAG beyond a single file and naive top-k

## When NOT to Use
- The corpus is small enough to fit in the model's context window — pass it directly
- The task is closed-domain reasoning with no reference documents
- You need deterministic lookups — use a database or search engine without an LLM
- Compliance forbids sending private content to a hosted model and no self-host option exists

## Core Principles
1. **Retrieval quality dominates generation quality:** a strong prompt cannot save poor retrieval.
2. **Chunk for the question, not the document:** chunk size reflects the granularity of expected answers.
3. **Hybrid beats pure vector:** combine sparse (BM25) and dense (embeddings) retrieval; rerank the union.
4. **Re-rank before generating:** a cross-encoder rerank on top-50 usually beats a larger top-k.
5. **Evaluate retrieval separately from generation:** measure hit@k and MRR before blaming the LLM.
6. **Cite sources:** every generated claim must map to a retrieved chunk the user can inspect.
7. **Freshness is a feature:** design ingestion and re-indexing as first-class, not an afterthought.

## Step-by-Step Execution
1. Define the question distribution: what real questions do users ask? Collect 50+ examples.
2. Decide chunking strategy: fixed-size with overlap, semantic boundaries, or structure-aware (headings, code blocks).
3. Pick an embedding model with a known benchmark score on your domain; record its dimension and cost.
4. Build an ingestion pipeline: extract text, clean, chunk, embed, upsert with metadata (source, section, timestamp).
5. Store vectors in a vector index (pgvector, Qdrant, Weaviate, Pinecone) alongside a full-text index (BM25/Tantivy/Elastic).
6. Implement hybrid retrieval: run both indexes, merge with reciprocal rank fusion or weighted scores.
7. Rerank the top 20–50 results with a cross-encoder or LLM scorer; keep top 5–10 for the prompt.
8. Build an answer prompt that injects retrieved chunks with IDs and requires cited answers.
9. Measure retrieval metrics (hit@k, MRR, NDCG) on a labelled set; fix retrieval before tuning prompts.
10. Add re-indexing, drift detection, and a UI path for users to flag bad answers for training data.

## Key Patterns / Examples

```python
# Ingestion
def ingest(document: Document) -> list[Chunk]:
    sections = split_by_headings(document.text)
    chunks = []
    for section in sections:
        for window in sliding_window(section, size=800, overlap=150):
            chunks.append(Chunk(
                id=hash(window),
                text=window,
                metadata={
                    "source": document.uri,
                    "section": section.title,
                    "updated_at": document.updated_at,
                },
            ))
    return chunks

# Hybrid retrieval + rerank
def retrieve(query: str, k: int = 5) -> list[Chunk]:
    dense_hits = vector_index.search(embed(query), k=30)
    sparse_hits = bm25_index.search(query, k=30)
    fused = reciprocal_rank_fusion([dense_hits, sparse_hits], k=60)
    reranked = cross_encoder.rerank(query, fused, top_k=k)
    return reranked

# Grounded answer prompt
ANSWER_PROMPT = """
Answer the question using ONLY the sources in <sources>.
If the answer is not in the sources, say "I don't know".
Cite each claim with the matching [source_id].

<sources>
{sources}
</sources>

<question>{question}</question>
"""
```

## Anti-Patterns

**Bad:**
```python
chunks = [text[i:i+500] for i in range(0, len(text), 500)]  # blind fixed split
results = vector_index.search(embed(query), k=3)             # vector-only, no rerank
```

**Good:**
```python
chunks = structure_aware_split(text, target_size=800, overlap=150)
results = rerank(query, hybrid_search(query, k=30), top_k=5)
```

**Bad:** Generating answers without citations — no way to audit hallucinations.
**Good:** Prompt demands `[source_id]` tags per claim, and the UI shows the source on hover.

## Checklist
- [ ] Chunking strategy justified by question type and document structure
- [ ] Embedding model benchmarked on a representative set
- [ ] Hybrid (sparse + dense) retrieval implemented
- [ ] Reciprocal rank fusion or weighted merge in place
- [ ] Cross-encoder or LLM reranker on top-k
- [ ] Retrieval metrics (hit@k, MRR) measured on a labelled set
- [ ] Answers include citations to retrieved chunks
- [ ] Re-indexing pipeline with drift and freshness monitoring
- [ ] "I don't know" path tested when retrieval fails
- [ ] Source metadata (section, timestamp, permissions) stored per chunk
- [ ] Permission filtering applied at query time for multi-tenant data
- [ ] End-to-end evaluation separates retrieval and generation quality

## Common Pitfalls
- **Chunk too small** — loses context; chunk too large — dilutes the embedding signal.
- **Ignoring metadata filters** — returning cross-tenant data is a security incident.
- **No reranking** — raw vector scores are noisy; always rerank before the LLM.
- **Evaluating end-to-end only** — you cannot tell if retrieval or generation is broken.
- **Stale index** — users quote yesterday's answer; instrument staleness and re-index on edits.
- **Blind context stuffing** — more chunks is not more accurate; truncation and recency bias degrade quality.

## Further Reading
- "Retrieval-Augmented Generation for Knowledge-Intensive NLP" (Lewis et al.) — original RAG paper
- MTEB benchmark — current embedding model leaderboard
- Anthropic "Contextual Retrieval" post — contextual embedding and rerank techniques
- Qdrant, Weaviate, Pinecone, and pgvector documentation — indexing and filtering specifics
- Jo Kristian Bergum's blog (Vespa) — practical hybrid search and ranking patterns
