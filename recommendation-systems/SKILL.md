---
name: recommendation-systems
description: Build recommender systems with collaborative filtering, content-based, and hybrid approaches, handling cold start and evaluation
---

# Recommendation Systems

## When to Use
- Users face too many items and need personalised suggestions (e-commerce, media, news, learning).
- You want to surface long-tail content that users would not find via search.
- You have engagement data (clicks, watches, purchases, ratings) to learn from.
- You need product features like "you may also like", "because you watched X", or a personalised feed.
- You want to increase discovery, time-on-site, or cross-sell without extra search queries.

## When NOT to Use
- Catalogue is small enough that a human-curated list works better (under a few hundred items).
- You have no usable signal (no logins, no interaction logs).
- The domain has hard compliance constraints that outweigh personalisation gains.
- A simple popularity or recency sort would already satisfy users.

## Core Principles
1. **Model the business goal, not the click:** Optimise for the downstream outcome (purchase, retention), not the surface metric.
2. **Candidate generation and ranking are separate problems:** Retrieve a few hundred candidates cheaply, then rank with a richer model.
3. **Cold start is a product problem:** Content-based features, onboarding questions, and contextual bandits beat waiting for data.
4. **Serendipity and diversity matter:** Pure relevance collapses into a bubble. Explicitly diversify.
5. **Offline metrics lie:** NDCG and recall@k are directional only; the truth is A/B tests and long-run retention.
6. **Recency and staleness:** Models drift daily. Retraining cadence is part of the architecture.
7. **Avoid feedback loops:** A model that only trains on what it showed collapses over time. Use exploration and counterfactual logging.

## Step-by-Step Execution
1. Define the objective function: what are you optimising (CTR, watch time, revenue, retention) and what are the guardrails.
2. Instrument implicit feedback (views, dwell, clicks, completions) and explicit (ratings, likes) with consistent IDs.
3. Build a baseline: popularity by segment. Every new model must beat it or ship is denied.
4. Start with a content-based model using item features (embeddings of title, description, tags) for cold start.
5. Layer a collaborative-filtering retriever (matrix factorisation, ALS, or two-tower neural model) for warm users.
6. Add a ranking layer (gradient-boosted trees or a neural ranker) with user, item, and context features.
7. Guarantee candidate generation recall: if the right item is not in the top N candidates, ranking cannot save you.
8. Add diversity, freshness, and business rules as post-processing (MMR, re-ranking constraints).
9. Evaluate offline on temporally split data (train past, evaluate future) and online via A/B tests.
10. Ship with logging that captures the exact slate shown, model version, and user context for counterfactual analysis.

## Key Patterns / Examples

```text
Two-stage architecture:
  [Candidate Generation]     [Ranking]              [Post-processing]
  popularity by segment  ->  GBDT ranker        ->  diversity (MMR)
  two-tower embeddings        features:              business rules
  recent-interaction similar  user profile            freshness boost
  (top ~500)                  item features           slate dedupe
                              context (device, time)
```

```python
# Candidate generation via approximate nearest neighbour on user embedding
user_vec = two_tower.user_embedding(user_id, context)
candidates = ann_index.search(user_vec, k=500)             # FAISS / ScaNN / HNSW

# Feature assembly for ranker
features = build_features(user_id, candidates, context)

# Ranker produces calibrated score
scores = ranker.predict(features)

# Post-process: MMR diversification + business rules
slate = mmr(candidates, scores, diversity_lambda=0.3, k=20)
slate = apply_rules(slate, user_id, context)
log_slate(user_id, slate, model_version, context)         # for counterfactual eval
```

```text
Cold-start ladders:
  Brand-new user:    popular-by-segment  + onboarding quiz answers
  Few interactions:  content-based       + contextual bandit exploration
  Warm user:         collaborative       + content hybrid
  Power user:        full personalised ranker
```

```text
Evaluation matrix:
  Offline:  Recall@k, NDCG@k, MAP on temporally held-out data
  Online:   CTR, conversion, session depth, revenue per session, long-horizon retention
  Guardrail: diversity, novelty, fairness across segments, coverage of catalogue
```

## Anti-Patterns
**Bad:**
```
Train on (user clicked item) data only. Ignore that you showed them only 10 items
and the "correct" item was never shown.
```
**Good:**
```
Use counterfactual logging and inverse propensity scoring, or explore with epsilon-greedy.
```

**Bad:**
```
Ship a new model because offline NDCG improved by 2%. Users hate it.
```
**Good:**
```
Offline gates the candidate set; online A/B decides ship.
```

**Bad:**
```
Top-10 is all from the same creator/brand; users churn.
```
**Good:**
```
Diversify with MMR or constraints (at most 2 per creator).
```

## Checklist
- [ ] Business objective defined and linked to measurable metrics.
- [ ] Popularity baseline exists and is beaten by new models.
- [ ] Candidate generation recall measured.
- [ ] Ranker features versioned and reproducible.
- [ ] Cold-start strategy documented for new users and new items.
- [ ] Diversity / freshness / fairness constraints applied post-ranking.
- [ ] Slate, model version, and features logged for every impression.
- [ ] Temporal train/test split (no future leakage).
- [ ] A/B testing framework in place with guardrails.
- [ ] Retraining cadence automated with monitoring for drift.
- [ ] Feedback loops mitigated via exploration.
- [ ] Privacy review of user features and retention.

## Common Pitfalls
- **Leakage in offline eval:** Random splits include future data. Mitigation: always split by time.
- **Popularity bias:** Models recommend already-popular items, starving the long tail. Mitigation: inverse propensity weighting or exploration.
- **Cold start ignored:** New items never get a chance. Mitigation: content-based retrieval and reserved exploration slots.
- **Filter bubbles and echo chambers:** Users see more of the same. Mitigation: diversity constraints and novelty boosts.
- **Over-personalisation scares users:** Recommendations feel creepy. Mitigation: restrict signals, provide controls, explain "why this was shown".
- **Offline metric chasing:** Team optimises NDCG at the cost of user experience. Mitigation: treat offline as a gate, not a goal; ship on online wins.

## Further Reading
- "Recommender Systems Handbook" (Ricci, Rokach, Shapira) — comprehensive reference on classical and modern methods.
- Google's "Rules of Machine Learning" — rule set applies directly to recommender projects.
- Spotify, Netflix, YouTube tech blogs — production architectures with hard-won lessons.
- "Two Tower" and "Wide and Deep" papers from Google — foundational neural retrieval/ranking designs.
- "Counterfactual Evaluation of Slate Recommendations" — how to measure off-policy without A/B traffic.
