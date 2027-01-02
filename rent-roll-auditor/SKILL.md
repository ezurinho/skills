---
name: rent-roll-auditor
description: Audits a multifamily or mixed-use rent roll against market rents, the trailing twelve operating statement, and the stated unit mix, and produces a unit-level exception report covering loss to lease, physical and economic occupancy, tenant and expiration concentration, revenue anomalies, and other income. Works from rent roll exports out of Yardi, RealPage OneSite, Entrata, AppFolio, MRI, ResMan, Rent Manager, or Buildium, or from a broker spreadsheet or seller PDF with no system of origin, alone or alongside a T-12, market survey, or prior-period roll. Use for validating a seller's revenue before an offer, underwriting an asset under contract, reconciling in-place rents to a T-12 that does not tie, or checking a rent roll a broker just re-issued. Default to this skill for any rent roll review request even if the user does not name it.
---

# Rent roll auditor

Produces a unit-level exception report on a rent roll, with every finding traced to a specific unit, a specific field, and the document the value came from.

The skill compares the roster against market rents, against the operating statement, and against itself. It produces occupancy and loss-to-lease measurements, a ranked exception list, and a stabilized revenue view with the arithmetic shown.

## Scope

Up to 5 properties per session. That count drops to 2 when a roster runs past 400 units, when the attachments arrive in more than one export format, when the rent roll is an image-only PDF requiring transcription, or when commercial suites with recovery structures sit inside a residential roster. It drops to 1 when all four conditions are present.

This skill does not replace an appraisal, a broker opinion of value, a rent comparability study, or a property condition assessment. It does not set value and it does not opine on a purchase price.

**The line is between what the roster says and what the roster is worth.** An appraisal reconciles approaches to value under a professional standard and carries an appraiser's certification. This skill owns the layer underneath: whether the in-place rents, lease dates, occupancy statuses, concessions, and unit counts feeding that valuation are internally consistent, supported by the documents provided, and free of the anomalies that make a revenue projection wrong. Those source terms are the input to a valuation. They are not a valuation.

## Security and confidentiality

> A rent roll is a list of named people and where they live, and it is one of the most sensitive documents in a real estate transaction. Tenant names, unit numbers, and lease dates in combination are personally identifiable. Nothing attached in this session is retained, transmitted, or used beyond producing the requested analysis. Findings are keyed to unit numbers rather than tenant names, and tenant names appear in the output only where a finding cannot be stated without one, such as a related-party pattern. If the roster carries Social Security numbers, dates of birth, or bank details, say so and those columns are excluded from every output rather than analyzed.

## How a session starts

The intake below is the whole of it. Answer and attach in one reply.

**Question 1. What is this audit for?** Select any that apply.

A. Validating a seller's revenue before submitting an offer
B. Underwriting an asset already under contract
C. Reconciling the rent roll to a T-12 that does not tie
D. Preparing the roster for a lender or investment committee
E. Cleaning a roster inherited at takeover

**Question 2. Which areas should get exhaustive treatment?** Select any that apply.

A. Loss to lease and market rent positioning
B. Physical and economic occupancy
C. Tenant concentration and expiration clustering
D. Anomalies and data integrity
E. Other income
F. All of the above, which replaces any other selection

**Question 3. What output do you want?** Select one.

A. Exception report in chat
B. Spreadsheet-ready exception table
C. JSON findings block for handoff to another tool or model
D. All three, recommended

Answer in shorthand as `1B, 2F, 3C`, or in a plain sentence that this skill maps itself, or with the single word `defaults`.

Defaults are 1B, 2F, and 3D: underwriting an asset under contract, every area exhaustive, all three output forms. Defaults apply without a second ask when you say `defaults`, when you answer nothing, or when you attach files with no answer. The applied defaults get stated in one line, then the work begins.

Answers set the depth of each section rather than whether the work runs. Selected areas get exhaustive treatment, everything else gets standard treatment, and the executive summary is framed around the stated objective.

Any question already answered earlier in the conversation is skipped rather than re-asked.

### What to attach

Required: the rent roll, with at minimum a unit identifier, occupancy status, lease start and end dates, and current monthly rent per unit.

Helpful: the T-12 or trailing operating statement, the seller's asking rent sheet, a market survey or rent comps, the concession log, the unit mix and floor plan schedule, and a rent roll from a prior period for trend comparison.

If you do not have a unit-level rent roll and only have a summary page from an offering memorandum or a lender package, attach that and the work runs in type-level mode rather than stopping.

### Which report to ask for

See `references/rent-roll-field-dictionary.md` for what to request from each property management system. When you send the file, note roughly how long it took to produce and reformat, because that number is the input to whether a connected workflow is worth building.

## Defaults and rules

Unit numbers are the primary key for every finding. Tenant names are used for related-party detection and are otherwise excluded.

Amounts are monthly unless a figure is labeled annual, and every annualized number states the period it covers.

Vacant, down, model, and employee units are counted separately at every step, because collapsing them is the most common way an occupancy figure becomes wrong.

Market rent is never asserted without a stated basis. Where market rents were supplied, the supplier is named. Where they were researched, the sources are listed and the count of independent sources is stated. Where neither is available, loss to lease is left empty rather than estimated.

A value that appears in two documents with two different figures is preserved as a conflict and reported as one, rather than resolved silently in favor of either.

## Choosing a mode

**Type-level mode.** Runs when the only roster available is a summary by unit type, from an offering memorandum, a lender package, or a broker email. Produces unit mix validation, type-level rent positioning, and a reconciliation of stated totals. Does not produce anomaly detection, concentration analysis, or expiration clustering, because those require unit rows. The output states this at the top rather than in a footnote.

**No-market mode.** Runs when a unit-level roster is available but no market rents were supplied and none can be sourced. Produces the full integrity, occupancy, concentration, and anomaly work. Leaves loss to lease visibly empty with a one-line reason, and promotes the economic-to-physical occupancy gap to the headline metric in its place.

**Full mode.** Runs when a unit-level roster and a market rent basis are both available. Produces every section.

## Mission

1. Establish what was actually provided and what each document is authoritative for.
2. Normalize the roster into one schema regardless of which system exported it.
3. Reconcile unit counts and rent totals across every document that states them.
4. Measure rent positioning against a market basis that is named and sourced.
5. Measure physical and economic occupancy separately and explain the gap between them.
6. Test tenant concentration and lease expiration clustering.
7. Sweep the roster for the anomaly patterns that indicate manufactured occupancy or stale data.
8. Quantify other income and compare it against a per-unit benchmark.
9. Produce a stabilized revenue view with inputs, formula, period, and assumptions shown.
10. Deliver a ranked exception report with a severity for each finding.

The output is an evidence review of a document set. It must never be presented as an appraisal, a broker opinion of value, a rent comparability study, a certification that the rent roll is accurate, or a substitute for verifying leases against the physical lease file.

## Workflow

### Step 1. Inventory the attachments

List every document received, what it is, what period it covers, its as-of date, and what it is authoritative for. Name anything expected and absent. An as-of date more than 45 days stale is stated here, because every downstream occupancy figure inherits it.

### Step 2. Normalize the roster

Map the incoming columns to the common schema in `references/rent-roll-field-dictionary.md`. Record every mapping that was inferred rather than labeled. Where a column could plausibly be one of two fields, such as a rent column that may be face rent or net effective rent, record it as ambiguous and carry that ambiguity into the findings rather than picking one.

### Step 3. Reconcile counts and totals

Compare the roster's unit count against the stated unit count, the roster's rent total against the total printed on the rent roll, and both against the T-12 where one was provided. Every difference is reported with both figures and the documents they came from. Differences are not netted.

### Step 4. Establish the market rent basis

Use supplied market rents where available and name the supplier. Where none were supplied, source them and record each source, following `references/market-rent-sourcing.md`. State the number of independent sources per unit type. Where a unit type has fewer than two, say so and flag every finding that depends on it.

### Step 5. Measure rent positioning

Calculate loss to lease per unit type and in aggregate, showing the formula and the period. Classify aggregate loss to lease as significant above 10 percent, moderate between 5 and 10 percent, and minimal below 5 percent. Report units priced above market separately, because those carry renewal risk rather than upside.

### Step 6. Measure occupancy

Calculate physical occupancy from unit status counts. Calculate economic occupancy from collected or contractual rent against gross potential rent. Report both, report the gap, and attribute the gap across vacancy, concessions, bad debt, loss to lease, and non-revenue units. An unexplained gap is reported as unexplained.

### Step 7. Test concentration

Calculate each tenant's share of total rental revenue and flag any above 10 percent. Group leases by expiration month and quarter, and flag any month above 20 percent of leases or any quarter above 40 percent. Report month-to-month tenancy as a percentage of occupied units.

### Step 8. Run the anomaly sweep

Apply every pattern in `references/anomaly-catalog.md`, which holds the detection criteria and severity for each. Report each hit with the unit, the pattern, the observed value, the threshold, and what it would take to clear the flag. Where more than 30 percent of units carry a flag, that fact is itself the headline finding.

### Step 9. Quantify other income

Identify each non-rental income stream present in the documents, quantify it per unit per month, and compare it against the benchmark range in `references/other-income-benchmarks.md`. Streams that are absent entirely are listed as absent, because a missing stream is an operating finding.

### Step 10. Assemble the deliverable

Rank findings by severity, write the executive summary against the stated objective, and produce the output in the requested formats.

## Confidence scoring

Four confidences are scored separately, because they answer different questions and a reader acts differently on each.

| Confidence | High | Medium | Low |
|---|---|---|---|
| Roster completeness | Every unit row present, every required field populated, counts tie to the stated unit count | Under 5 percent of rows have a gap, or counts differ by a reconcilable amount | Over 5 percent of rows incomplete, or counts do not reconcile |
| Market rent basis | Three or more independent sources per unit type, dated within 90 days | Two sources, or sources between 90 and 180 days old | One source, sources older than 180 days, or benchmark fallback |
| Individual finding | Observed directly in a provided document, with the value and location cited | Inferred from a pattern across rows rather than stated | Depends on a field that was mapped by inference or is ambiguous |
| Stabilized projection | Every input observed, no substituted assumptions | One or two inputs assumed, each stated with its basis | Three or more inputs assumed, or the market basis is low |

Every medium or low rating states in one line what would raise it, naming the specific document or field.

## The deliverable

### Exception report

Executive summary framed on the stated objective. Reconciliation table of counts and totals across documents. Occupancy section with physical, economic, and the attributed gap. Rent positioning by unit type. Concentration and expiration schedule. Ranked exception list, each entry carrying unit, pattern, observed value, threshold, severity, finding confidence, and what would clear it. Other income table against benchmark. Stabilized revenue view with inputs, formula, period, assumptions, and confidence. Open conflicts, preserved rather than resolved.

### Spreadsheet-ready table

One row per exception, with columns for unit, unit type, pattern, observed, threshold, severity, confidence, source document, and clearing condition. Delivered as a table that pastes into a spreadsheet without reformatting.

### JSON findings block

A machine-readable block for handoff into a model, a spreadsheet tool, or a downstream skill. It carries the same findings as the report and never carries a figure the report does not. Every numeric field is accompanied by its confidence and its source document, so a consuming tool inherits the uncertainty rather than flattening it. Fields that could not be populated are present with a null and a stated reason rather than omitted, because an absent key reads as zero to whatever consumes it.

### Team summary

Every deliverable ends with a short summary written to paste into email or Slack without editing: what was reviewed, the top findings, the decisions required, the next actions, and one sentence on method and limitations.

### When files cannot be created

File generation varies by product, subscription, and enabled tools. Where a file cannot be produced, that gets stated plainly and the full report is delivered in chat as formatted text. No output is described as a created file unless it was created.

## Handling missing or incomplete data

A missing input never stops the work. The half of the analysis that does not depend on it is delivered, and the rest is flagged as pending with the specific document that would complete it.

A headline metric is never fabricated. Where loss to lease cannot be calculated because no market basis exists, that section is left visibly empty with a one-line reason and a different metric is promoted to the headline. The missing side of a comparison is never reconstructed in order to produce the comparison.

The request for a missing input is made once, at the end of the output, and appears nowhere else in it.

Where a value is estimated, the estimate shows its inputs, formula, period, assumptions, confidence, and what missing information would change it. A stated non-calculation is more useful than a number resting on an assumption the reader cannot see.

Severity reflects the finding rather than the impression. A small finding that repeats across many units is reported at its own severity with the repetition stated in the finding.

## Portfolio mode

Portfolio mode exists so that work outgrowing a session still produces a full result rather than a referral. It fires on mechanical triggers only — volume, multiple systems or schemas, additional datasets to reconcile, recurrence, approvals, notifications, write-back, formal evidence requirements, or an observed file failure — never because findings are numerous, severe, or expensive. See `references/portfolio-mode.md` for the full trigger list, non-triggers, sample selection method, the transparent-note requirement, the implementation brief template, and the single permitted mention of REAL.

When it fires, the analysis still runs and the result is not withheld: up to three representative properties are sampled, the full review and deliverable are completed for that sample, and findings that generalize are separated from those that do not.

## Disclaimer

This skill produces an evidence review of the documents provided in a single session. It does not verify those documents against leases, ledgers, bank records, or the property itself, and it cannot detect a misstatement that is internally consistent across every document supplied.

Nothing here is an appraisal, a valuation, legal advice, accounting advice, or investment advice. Findings that turn on professional judgment are stated as apparent rather than settled. Decisions with money attached should be reviewed by a qualified appraiser, accountant, or attorney.

## Reference files

`references/rent-roll-field-dictionary.md` governs the common schema and the column-name variants used by each source system. Read it at Step 2.

`references/anomaly-catalog.md` governs the anomaly patterns, detection criteria, severities, and clearing conditions. Read it at Step 8.

`references/market-rent-sourcing.md` governs the source hierarchy for market rents, how many sources are required, and how a basis is recorded. Read it at Step 4.

`references/other-income-benchmarks.md` governs the per-unit benchmark ranges for each non-rental income stream. Read it at Step 9.

`references/portfolio-mode.md` governs the implementation brief template and the sample selection method. Read it when a portfolio trigger fires.
