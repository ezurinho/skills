---
name: data-analysis-review
description: Independent verification of data analysis results to catch hallucinations and errors. Audits numbers, aggregations, report fidelity, and downstream LLM prompts. Use when reviewing analysis, verifying a report, double-checking data, or auditing results. Best run in a new conversation or as a subagent for unbiased review.
---

# Data Analysis Review

An independent verification skill that catches hallucinations by re-examining data artifacts without relying on conversation context. Audits numbers, aggregations, report fidelity, and downstream LLM prompt compliance.

## Clean Context Requirement

To avoid confirmation bias, this review should run with minimal context from the original analysis:

- **Best**: Invoke this skill in a **new conversation/session** — fully independent, no shared context
- **Good**: Spawn a **subagent via the Task tool** — fresh context, no conversation memory. Example:

```
Task tool (fresh subagent):
  prompt: "Review the data analysis artifacts. Read the raw data files,
  the analysis scripts, and the final report. Verify numbers, aggregations,
  and LLM prompt compliance. Return a structured confidence assessment.
  Follow the data-analysis-review skill."
```

- **Acceptable**: Same session, but strictly use only file artifacts — ignore prior conversation and re-derive everything from saved files

## Review Process

### Step 1: Identify Artifacts

Locate all files produced by the analysis:
- Raw data files (JSON, CSV)
- Analysis scripts (Python, TypeScript)
- Intermediate computation files
- Final report (HTML, markdown, or other format)

List each artifact with its path and file size. Confirm they all belong to a **single run** — the raw data, intermediate files, and final report should share one `YYYY-MM-DD-HHMMSS` run stamp (folder and filenames). Flag any mix of stamps, which risks reviewing results from different runs.

### Step 2: Re-Read Raw Data

Load the saved JSON/CSV files directly. Independently report:
- Row count
- Column names and types
- Null counts per column
- Date range covered
- 3 sample rows
- If the analysis is scoped to a deployment/tenant/segment: verify the claimed scope matches the filter params documented for the run and the values actually present in the raw data

Compare these against what the report claims about the dataset. Flag any discrepancies.

### Step 3: Spot-Check Numbers

Pick 3-5 key numbers from the final report (KPIs, totals, percentages, highlighted metrics). For each:
1. Find the number in the report
2. Trace it back to the raw data file
3. Verify the calculation manually
4. Record: MATCH or DISCREPANCY with details

### Step 4: Verify Aggregations

Recalculate at least 2 aggregations (sums, averages, percentages, group-by counts) from the raw data:
1. Identify the aggregation in the report
2. Write and run the calculation independently against the raw data file
3. Compare results
4. Record: MATCH or DISCREPANCY with details

### Step 5: Check Report Fidelity

If an HTML report exists:
- Read the HTML source
- Find the chart data arrays (Chart.js datasets, inline JSON, etc.)
- Compare against the source JSON/CSV file
- Verify axis labels, legend text, and data point counts match the data

### Step 6: Audit LLM Prompts

If the analysis scripts make downstream LLM calls (e.g., sentiment analysis, categorization, summarization), read each script and verify that every LLM prompt:

- [ ] Contains explicit anti-hallucination instructions:
  - "Only use data provided" or equivalent
  - "Say UNCERTAIN rather than guess" or equivalent
  - "Do not invent numbers" or equivalent
- [ ] Passes actual data inline or by file reference
- [ ] Does NOT rely on the LLM's internal knowledge or ask it to "recall" information
- [ ] Does NOT use open-ended phrasing that invites fabrication (e.g., "what else can you tell me about..." without constraining to the provided data)

Flag any prompt that lacks these guardrails.

### Step 7: Check Parameterization

Read the analysis scripts and verify that filters and constants are **not hardcoded** in the script body:

- [ ] IDs, thresholds, date ranges/timeframes, environment/endpoint, segment/tenant/surface, exclusion lists, and sampling limits are read from CLI args / function params — not baked into query strings or logic
- [ ] The exact run parameters are documented (in the ACQUISITION LOG and/or `README.md`) so the run is reproducible from the documented values alone
- [ ] The documented params match the filters actually applied in the scripts and the scope of the raw data

Flag any hardcoded filter/constant or any run whose parameters are undocumented.

### Step 8: Flag Unsupported Claims

Read the final report narrative (summaries, conclusions, recommendations). For each claim:
- Can it be traced to specific data in the raw files?
- Is it a direct observation (DATA) or an interpretation (INTERPRETATION)?
- Are there causal claims without supporting evidence?
- Are there generalizations beyond what the data covers?

### Step 9: Produce Verdict

Output a structured confidence assessment:

```
REVIEW VERDICT
==============

Numbers Verified: X/Y checked, Z discrepancies found
  - [list each checked number and result]

Aggregations Verified: X/Y recalculated, Z discrepancies found
  - [list each aggregation and result]

Report Fidelity: PASS / FAIL
  - [details if applicable]

LLM Prompts Audited: X/Y compliant, Z missing guardrails
  - [list each prompt and compliance status]

Parameterization: PASS / FAIL
  - [any hardcoded filters/constants found; whether run params are documented]

Unsupported Claims:
  - [list any claims not backed by data]

Data Quality Issues:
  - [list any concerns about the source data]

Overall Confidence: HIGH / MEDIUM / LOW
Reasoning: [why this confidence level]
```

### Confidence Level Guide

- **HIGH**: All spot-checked numbers match, aggregations verified, no unsupported claims, LLM prompts compliant
- **MEDIUM**: Minor discrepancies found (rounding differences, cosmetic issues), or 1-2 claims could use stronger data backing
- **LOW**: Numerical discrepancies found, unsupported claims present, LLM prompts missing guardrails, hardcoded filters/constants or undocumented run params, or data quality concerns that could materially affect conclusions
