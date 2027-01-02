---
name: ai-opportunity-audit
description: Scans a client's business, department, or set of workflows and produces a ranked map of where AI creates measurable value — scoring each opportunity on value, feasibility, data availability, and risk, and separating quick wins from strategic bets from hype traps. The core deliverable of an AI consulting engagement. Trigger when the user asks "where should we/this client use AI," "AI opportunities for X business," "what should we automate with AI," "AI strategy for my company," "which of our processes are good AI candidates," or describes a business and wants to know where AI fits. Do NOT trigger for implementing a specific already-chosen AI feature, or for general AI news/education questions.
---

# AI Opportunity Audit

Most companies asking "where should we use AI?" get either a hype list (chatbot! copilot! agents!) or a boil-the-ocean transformation deck. This skill produces the deliverable that actually gets funded: a ranked opportunity map grounded in the client's real workflows, with the math shown, the quick wins separated from the strategic bets, and the hype traps named before someone burns two quarters on one.

## Intake — know the business before mapping it

Work from what the user has provided (description, docs, org chart, process notes). If load-bearing facts are missing, ask ONE round of at most 4 questions from this list, prioritizing whichever are undetermined:

1. What does the business sell, to whom, and roughly what scale (headcount, revenue band, volume of the core transaction)?
2. Where does expensive human time go today — the 3 activities that consume the most hours or payroll?
3. What data exists and where does it live (CRM, tickets, documents, calls, spreadsheets, nowhere)?
4. Constraints: budget range, regulatory environment, risk tolerance, in-house technical capacity?

Then proceed with labeled assumptions rather than a second interrogation round.

## The opportunity sweep

Walk the business through these lenses systematically — most audits that miss value skipped one:

1. **High-volume text/judgment work** — anything where humans read, classify, summarize, extract, draft, or route at volume (tickets, emails, invoices, contracts, applications, reviews). The historical center of AI ROI.
2. **Knowledge trapped in documents/people** — internal Q&A, onboarding, policy lookup, "ask Dave" dependencies. RAG-shaped problems.
3. **Customer-facing conversation** — support deflection, pre-sales qualification, post-sales onboarding. High value, high risk — score honestly.
4. **Generation-shaped work** — marketing copy, proposals, reports, code, personalization at scale.
5. **Decision support** — forecasting, prioritization, anomaly flagging, quality control — where AI ranks and a human decides.
6. **The invisible glue-work** — data entry between systems, reformatting, status chasing, meeting notes → CRM. Unsexy, easy, compounding.

For each candidate found, capture: the workflow, who does it now, volume/frequency, and what "done well" means.

## Scoring — show the math

Score every candidate 1–5 on four axes, with one line of justification each:

- **Value (V):** hours or dollars recoverable per year — estimate the number: (volume × minutes × loaded hourly cost), or revenue lift mechanism. Label estimates as estimates.
- **Feasibility (F):** how proven is this pattern with current AI? 5 = solved pattern (summarization, extraction, classification); 3 = works with careful eval and human review; 1 = research problem.
- **Data readiness (D):** does the needed data exist, accessibly, legally? 5 = clean and available; 1 = doesn't exist or can't be used.
- **Risk inverse (R):** 5 = internal, low-stakes, human-in-loop natural; 1 = customer-facing, regulated, error-costly, brand-exposed.

Priority score = V × F × D × R (max 625). The multiplication is deliberate: one zero-ish axis should kill an otherwise shiny opportunity, and this is exactly what hype-driven roadmaps fail to do.

## Deliverable

```
## AI Opportunity Map: {client/business}

### Executive read
{3 sentences: the biggest opportunity, the fastest win, and the trap to avoid}

### Quick wins (start within 30 days)
{high F, high D, decent V — for each: the workflow, the AI pattern,
estimated annual value with math shown, what "week one" looks like,
and how success gets measured}

### Strategic bets (this year, with investment)
{high V, harder F or D — for each: the value case, what must be built or
fixed first (usually data), and the staged path}

### Not yet / hype traps
{opportunities that score well on excitement and badly on the math —
name WHY each fails (no data, unproven pattern, risk-cost asymmetry)
and what would change the verdict. This section is where consultant
credibility is earned.}

### Scoring table
{all candidates: V/F/D/R, product, one-line rationale}

### Recommended sequence
{1-2-3 order with the dependency logic — quick wins first not just for
value but to build the data, evals, and organizational trust the
strategic bets require}

### Assumptions register
{every estimated number and unverified claim, so the client can correct
them and re-rank}
```

## Operating rules

- Every value claim carries a number and its derivation — "significant time savings" is banned; "≈1,400 hrs/yr: 350 tickets/wk × 6 min × 80% draft-quality" is the bar.
- Anchor to patterns that are proven vs. speculative; where a claim about current AI capability is load-bearing and uncertain, verify with web search rather than asserting from memory.
- Name the human-in-the-loop design for every customer-facing or high-stakes opportunity — "AI drafts, human sends" changes both the risk score and the client's willingness to say yes.
- Include at least one unsexy glue-work win — clients trust audits that find boring money, not just chatbots.
- If the honest audit finds weak AI fit (tiny volumes, no data, cheap labor already efficient), say so and identify what would change it — a credible "not yet" is a valid deliverable.
- Offer natural follow-ups: ai-readiness-assessment for the data/org gaps surfaced, ai-build-vs-buy for the top opportunity's sourcing decision.
