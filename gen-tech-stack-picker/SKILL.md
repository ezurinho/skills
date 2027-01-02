---
name: gen-tech-stack-picker
description: Trigger this Skill whenever a user needs to choose between 2-3 technologies, libraries, frameworks, architectures, databases, caches, queues, deployment approaches, or implementation strategies for a concrete requirement. Use it for phrases such as “which should I use,” “compare Redis vs in-memory cache,” “choose a tech stack,” “SQL or NoSQL,” “framework comparison,” “implementation option A vs B,” or “what is the best approach for this requirement.” The Skill balances functional fit, performance, scalability, reliability, complexity, team familiarity, cost, security, operability, migration cost, and reversibility. It should produce a weighted comparison, pros and cons, risks, trade-offs, and a recommendation with reversal conditions. Not used for open-ended research without a concrete decision, pure opinion polling, or recommending tools without requirements and constraints. Do not use it when the user only wants a feature breakdown or time estimate.
---

# Tech Stack Balancer

Users provide a concrete requirement, constraints, candidate options, or a technical trade-off. This Skill compares 2-3 implementation options across functional fit, performance, scalability, reliability, complexity, team familiarity, cost, security, operability, migration cost, and reversibility. It produces an evidence-based recommendation, key trade-offs, risks, and reversal conditions.

## When to Use This Skill

Use this Skill when the user asks questions such as:

- “Redis or in-memory cache?”
- “SQL or NoSQL?”
- “Which technology should I use for this feature?”
- “Compare option A and option B”
- “Which framework fits this requirement better?”
- “Is this architecture over-engineered?”
- “Build it ourselves or use a third-party service?”
- “Use a queue or call directly?”
- “Monolith or microservices?”
- “JWT or session auth?”

Do not use this Skill for vague technology discussions without a concrete requirement, generic tool rankings, brand preference debates, or requests that only list features without a decision goal.

## Core Decision Workflow

### 1. Define the Decision Goal

Confirm what the decision must solve:

| Check | Purpose |
|-------|---------|
| Business goal | What feature or user experience must be supported |
| Technical constraints | Language, framework, deployment environment, data scale |
| Non-functional requirements | Performance, availability, security, compliance, cost |
| Team capability | Whether the team knows the candidate options |
| Time window | Whether fast delivery is more important than long-term flexibility |
| Long-term maintenance | Evolution, migration, and vendor lock-in concerns |

If the goal is unclear, ask clarification questions before recommending.

### 2. Limit Candidate Options

Compare only 2-3 options.

Recommended candidate sources:

| Type | Examples |
|------|----------|
| Simplest option | Local memory cache, synchronous call, monolithic module |
| Standard option | Redis, PostgreSQL, RabbitMQ, REST API |
| High-scale option | Kafka, Elasticsearch, microservices, distributed cache |

**CRITICAL**: Do not compare 10 options just to look comprehensive. The goal is to eliminate poor fits, not list every possible tool.

### 3. Define Scoring Criteria

Common criteria:

| Criterion | Focus |
|-----------|-------|
| Functional Fit | Whether it satisfies the core requirement |
| Performance | Latency, throughput, resource usage |
| Scalability | Data volume, concurrency, horizontal scaling |
| Reliability | Fault tolerance, persistence, recovery |
| Complexity | Implementation, debugging, and maintenance burden |
| Team Familiarity | Whether the team can deliver confidently |
| Ecosystem | Documentation, community, libraries, plugins |
| Cost | Infrastructure, licensing, and labor cost |
| Security / Compliance | Security model, auditability, compliance |
| Operability | Monitoring, deployment, backup, scaling |
| Migration Cost | Future replacement or upgrade cost |
| Reversibility | Whether the decision can be rolled back or changed |

Use a 1-5 rating scale:

| Score | Meaning |
|-------|---------|
| 1 | Clearly unsuitable |
| 2 | Barely usable with major drawbacks |
| 3 | Usable with normal trade-offs |
| 4 | Strong fit |
| 5 | Excellent fit with low risk |

### 4. Calculate a Weighted Conclusion

Use simple weighted scoring:

```text
Score = Σ(weight × rating)
```

Weights do not need to be mathematically perfect, but they must reflect the current project priorities.

Example:

| Criterion | Weight |
|-----------|--------|
| Functional Fit | 0.25 |
| Performance | 0.20 |
| Complexity | 0.15 |
| Reliability | 0.15 |
| Team Familiarity | 0.10 |
| Cost | 0.10 |
| Operability | 0.05 |

### 5. Identify Risks and Reversal Conditions

Every recommendation must include:

- Main risks
- Biggest trade-off
- When the option is not recommended
- When another option becomes better
- Whether a spike or prototype is needed

**CRITICAL**: Do not only say “recommend A.” Explain “recommend A under these conditions.”

## Output Template

```markdown
## Tech Stack Decision: <Decision Name>

### Recommendation

Recommended option: <Option Name>

Reason: Explain in 2-4 sentences why it best fits the current requirements and constraints.

### Candidate Options

| Option | Short Description | Best For |
|--------|-------------------|----------|
| A |  |  |
| B |  |  |
| C |  |  |

### Weighted Comparison

| Criterion | Weight | Option A | Option B | Option C |
|-----------|--------|----------|----------|----------|
| Functional Fit | 0.25 | 4 | 5 | 3 |
| Performance | 0.20 | 3 | 5 | 4 |
| Complexity | 0.15 | 5 | 3 | 2 |
| Reliability | 0.15 | 2 | 5 | 4 |
| Team Familiarity | 0.10 | 5 | 3 | 2 |
| Cost | 0.10 | 5 | 3 | 2 |
| Operability | 0.05 | 5 | 3 | 2 |
| **Total** | **1.00** | **4.10** | **4.25** | **2.85** |

### Pros and Cons

#### Option A

Pros:
-

Cons:
-

#### Option B

Pros:
-

Cons:
-

### Key Trade-offs

-
-

### Risks

-

### Reversal Conditions

Re-evaluate the recommendation if:

-
-

### Final Recommendation

<clear final recommendation>
```

## Decision Principles

- Default to the simplest option that satisfies the requirement.
- Choose a more complex option only when the added complexity provides clear value.
- Prefer options that are reversible, replaceable, and observable.
- Separate technical preference from project constraints.
- Recommend a spike or prototype for high-risk decisions.
- For performance, reliability, or security claims, include a validation method.
- If the team is unfamiliar with an option, include learning cost and operational risk.
- For vendor or cloud services, evaluate lock-in and exit cost.

## Common Decision Trees

| Decision | Primary Consideration | Recommendation |
|----------|-----------------------|----------------|
| Local in-memory cache vs Redis | Cross-process, cross-instance, persistence, shared cache | Prefer memory for single-instance low-concurrency use; prefer Redis for multi-instance or shared cache state |
| SQL vs NoSQL | Data relationships, transactions, query patterns, scaling style | Prefer SQL for strong relationships and transactions; prefer NoSQL for flexible documents and horizontal scale |
| Synchronous call vs message queue | Coupling, peak load, async processing, retries | Use sync for simple flows; use a queue for async work, retries, and backpressure |
| Monolithic module vs microservice | Team size, independent deployment, domain boundaries | Prefer modular monolith early; split services when deployment and domain boundaries are clear |
| Session vs JWT | State management, stateless API, revocation needs | Prefer sessions when server-side control and revocation matter; consider JWT for stateless cross-domain APIs |
| Database search vs dedicated search | Search complexity, ranking, tokenization, scale | Use DB search for simple filters; use dedicated search for full-text, fuzzy matching, and relevance ranking |

## Common Pitfalls

### Pitfall 1: Choosing by Popularity

Bad:

```markdown
Use Kafka because it is popular.
```

Good:

```markdown
Use Kafka only when high throughput, durable logs, multiple consumers, async processing, and replay are required. Otherwise, a simpler queue may be enough.
```

### Pitfall 2: Ignoring Team Capability

Bad:

```markdown
Kubernetes is the best choice because it is the industry standard.
```

Good:

```markdown
If the team lacks container operations experience, Kubernetes operational cost may exceed its benefits. A managed platform or simpler deployment may be better for the first release.
```

### Pitfall 3: Over-Engineering

Bad:

```markdown
Start with microservices so we can scale later.
```

Good:

```markdown
If the team is small, deployment is simple, and domain boundaries are unclear, prefer a modular monolith. Split services only when independent deployment, independent scaling, and organizational boundaries justify it.
```

### Pitfall 4: Ignoring Reversal Conditions

Bad:

```markdown
Recommend Redis.
```

Good:

```markdown
Recommend Redis if multiple instances need shared cache state. If this is a single-process cache with cheap misses and no cross-instance consistency requirement, fall back to local in-memory caching to reduce complexity.
```

## Quick Reference

| Situation | Method | Note |
|-----------|--------|------|
| User asks A vs B | Define decision criteria first | Do not pick a side immediately |
| Many options exist | Limit to 2-3 candidates | Avoid decision paralysis |
| Requirements are vague | List assumptions | Assumptions can change the recommendation |
| Performance is critical | Add benchmark or prototype | Do not rely only on intuition |
| Team is unfamiliar | Add learning cost | Advanced technology is not always suitable |
| Cost-sensitive | Include infrastructure and labor cost | Open source does not mean free |
| High availability required | Evaluate failure modes and recovery | Focus on operational complexity |
| Future change likely | Evaluate reversibility | Prefer replaceable options |

## Automation

Use the included script to generate a weighted comparison Markdown draft from JSON input:

```bash
python3 scripts/compare-options.py --input decision-input.json
```

The script has no external dependencies and runs by default on Ubuntu 24 aarch64 with Python 3.

## References

| Reference | When to Read |
|-----------|--------------|
| `references/decision-criteria.md` | When defining scoring dimensions, weights, or rating standards. |
| `references/comparison-template.md` | When standardizing the technology comparison report format. |
| `references/examples.md` | When you need examples for Redis vs in-memory cache, SQL vs NoSQL, queues, sessions vs JWT, and search options. |
