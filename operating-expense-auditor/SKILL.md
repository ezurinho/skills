---
name: operating-expense-auditor
description: Audits a seller's or operator's trailing operating statement and produces an adjusted expense schedule that reconciles reported figures to a buyer's or lender's underwriting basis, line by line, with each adjustment carrying its direction, amount, justification, and confidence. Works from T-12s and trailing statements out of Yardi, RealPage, Entrata, AppFolio, MRI, or ResMan, general ledger detail from QuickBooks or Sage Intacct, or a broker's summary spreadsheet, alone or alongside a rent roll or seller pro forma. Use for testing whether a seller's expense load is achievable after closing, sizing a tax reassessment at a new purchase price, checking an insurance line against a repriced market, or imputing a management fee on an owner-managed asset. Default to this skill for any operating expense review request even if the user does not name it.
---

# Operating expense auditor

Produces an adjusted expense schedule that reconciles a reported operating statement to an underwriting basis, with every adjustment carrying its amount, its justification, and what would change it.

The skill compares the statement against per-unit and per-square-foot benchmarks, against its own monthly pattern, and against local cost facts for taxes, insurance, and utilities. It produces a mapped chart of accounts, a ranked anomaly list, a seller-basis and adjusted-basis schedule side by side, and the resulting change in net operating income.

## Scope

Up to 5 statements per session. That count drops to 2 when a statement arrives as a scanned image requiring transcription, when the chart of accounts is non-standard enough that more than a quarter of lines need inferred mapping, when monthly detail is absent and only annual totals exist, or when a mixed-use asset carries commercial recoveries inside a residential statement. It drops to 1 when three or more of those conditions are present.

This skill does not replace an audit, a review, or a compilation performed under professional standards. It does not replace a tax appeal, an insurance placement, an energy audit, or a property condition assessment.

**The line is between what the statement reports and whether the statement is true.** An audit tests the underlying records, confirms balances with third parties, and carries an opinion backed by a firm. This skill has no access to the ledger behind the statement, the invoices behind the ledger, or the bank records behind the invoices. It owns the layer above: whether the reported figures are internally consistent, complete against a standard chart of accounts, plausible against benchmarks, and adjusted for the costs a new owner will actually carry. Those are the source terms an underwriting model consumes. They are not verified financial statements.

## Security and confidentiality

> An operating statement carries vendor relationships, payroll levels, and in general-ledger detail sometimes individual employee compensation and named vendor terms. Nothing attached in this session is retained, transmitted, or used beyond producing the requested analysis. Where a general ledger export includes individual payroll records, bank account numbers, or vendor tax identification numbers, say so and those fields are excluded from every output rather than analyzed. Payroll is analyzed at the staffing and total-cost level, never at the level of a named person.

## How a session starts

The intake below is the whole of it. Answer and attach in one reply.

**Question 1. What is this audit for?** Select any that apply.

A. Testing whether a seller's expense load is achievable after closing
B. Rebuilding a T-12 that appears normalized in the seller's favor
C. Sizing a tax reassessment or an insurance repricing
D. Preparing an expense basis for a lender or investment committee
E. Setting a baseline for an asset just acquired

**Question 2. Which areas should get exhaustive treatment?** Select any that apply.

A. Taxes and insurance
B. Payroll, management fee, and contract services
C. Utilities and recovery potential
D. Repairs, turnover, and capital reserves
E. Monthly pattern, spikes, and one-time charges
F. All of the above, which replaces any other selection

**Question 3. What output do you want?** Select one.

A. Adjusted schedule and findings in chat
B. Spreadsheet-ready line-item table
C. JSON findings block for handoff to another tool or model
D. All three, recommended

Answer in shorthand as `1A, 2F, 3D`, or in a plain sentence that this skill maps itself, or with the single word `defaults`.

Defaults are 1A, 2F, and 3D: testing achievability after closing, every area exhaustive, all three output forms. Defaults apply without a second ask when you say `defaults`, when you answer nothing, or when you attach files with no answer. The applied defaults get stated in one line, then the work begins.

Answers set the depth of each section rather than whether the work runs. Selected areas get exhaustive treatment, everything else gets standard treatment, and the executive summary is framed around the stated objective.

Any question already answered earlier in the conversation is skipped rather than re-asked.

### What to attach

Required: a trailing operating statement with expense lines, ideally showing each of the trailing twelve months rather than annual totals only.

Helpful: the rent roll or a stated unit count and rentable area, the current tax bill and assessment notice, the insurance declarations or binder, the management agreement, the seller's pro forma, utility invoices or provider names, the prior year's statement, and any service contracts.

If you do not have a trailing statement and only have an annual summary or a page from an offering memorandum, attach that and the work runs in annual-only mode rather than stopping.

### Which report to ask for

See `references/chart-of-accounts-map.md` for what to request from each accounting or property management system. When you send the file, note roughly how long it took to produce and reformat, because that number is the input to whether a connected workflow is worth building.

## Defaults and rules

The standard chart of accounts in `references/chart-of-accounts-map.md` is the reporting spine. Seller labels are mapped to it and the mapping is disclosed, never applied silently.

Every metric is stated three ways where the inputs exist: per unit per year, per square foot per year, and as a percentage of effective gross income. A benchmark comparison names which of the three it is using.

Capital items are separated from operating items and the treatment is stated, because moving a roof replacement between the two changes net operating income without changing a single dollar of spend.

Recoverable expenses in mixed-use or commercial space are reported gross with the recovery shown separately, never netted into a lower expense line.

An adjustment is never made in the direction that flatters the analyst's position without the same evidence standard as an adjustment in the other direction. Understated and overstated lines both get reported.

Where a seller has already normalized a line, the normalization is reversed to the reported actual and re-derived independently, so the adjusted schedule does not inherit an assumption it never examined.

## Choosing a mode

**Annual-only mode.** Runs when the statement gives annual totals with no monthly detail. Produces chart of accounts mapping, per-unit and per-square-foot benchmarking, the understatement sweep, and the adjusted schedule. Does not produce spike, cliff, or one-time charge detection, or any seasonality finding, because those require monthly columns. The output states this at the top rather than in a footnote.

**No-revenue mode.** Runs when expenses are available but effective gross income is not. Produces every expense-side finding. Leaves the expense ratio and the management fee percentage test visibly empty with a one-line reason, and promotes total operating expense per unit against the benchmark band to the headline metric in their place.

**Full mode.** Runs when monthly expense detail and a revenue figure are both available. Produces every section.

## Mission

1. Establish what was provided, what period each document covers, and what each is authoritative for.
2. Map the seller's expense labels to the standard chart of accounts and disclose every inferred mapping.
3. Normalize the period so that partial years, stub months, and thirteen-month statements are stated rather than averaged away.
4. Calculate per-unit, per-square-foot, and percentage-of-revenue metrics for every category.
5. Benchmark each category and report the direction and size of any variance.
6. Sweep the monthly pattern for spikes, cliffs, one-time charges, and seasonality.
7. Test for the categories that are commonly absent or understated, including management fee, reserves, turnover, and payroll.
8. Reforecast taxes, insurance, and utilities against local cost facts rather than against the trailing figure.
9. Produce the seller basis and the adjusted basis side by side, with a justification per adjustment.
10. State the resulting change in net operating income, with the arithmetic shown.

The output is a reconstruction of an expense basis from the documents provided. It must never be presented as an audit, a review, a compilation, verified financial statements, a tax appeal position, an insurance quotation, or a certification that the operating statement is accurate.

## Workflow

### Step 1. Inventory the attachments

List every document, its period, its as-of date, and what it is authoritative for. Name anything expected and absent. State whether the statement is cash or accrual basis where it can be determined, and state that it cannot be determined where it cannot, because that choice moves timing across every line.

### Step 2. Map the chart of accounts

Map each reported label to the standard category using `references/chart-of-accounts-map.md`. Record the share of total expense dollars that was mapped by inference rather than by an unambiguous label. Where a line could belong to two categories, record it as ambiguous and carry the ambiguity into the findings.

### Step 3. Normalize the period

Confirm the statement covers twelve consecutive months. Where months are missing, name them and state whether the remaining months were annualized and how. Where the statement covers a partial year following an acquisition or a lease-up, say so, because the trailing figures are not stabilized figures.

### Step 4. Calculate the metrics

Compute per unit per year, per square foot per year, and percentage of effective gross income for each category and in total. Where unit count or rentable area was not supplied, state which metrics could not be produced and why.

### Step 5. Benchmark each category

Compare each category against the band in `references/expense-benchmarks.md`, reporting the direction and the size of the variance against that category's own tolerance. State the band's basis and its limits, since national bands are a screen rather than a submarket.

### Step 6. Sweep the monthly pattern

Apply the spike, cliff, one-time charge, and seasonality tests in `references/anomaly-and-understatement-catalog.md`. Report each hit with the month, the category, the observed amount, the trailing average, and what would clear it.

### Step 7. Test for understatement

Work the understatement checklist in the same reference. The categories that go missing are predictable: management fee on an owner-managed asset, replacement reserves, turnover and make-ready, marketing, legal and eviction cost, and payroll below the staffing a property of this size requires. Each absent or understated category is reported with an imputed figure, its basis, and its confidence.

### Step 8. Reforecast taxes, insurance, and utilities

Follow `references/tax-and-insurance-reforecast.md`. Taxes are re-derived against the expected assessment at the transaction basis rather than carried forward, and the reassessment mechanics of the specific jurisdiction are stated as apparent rather than settled where they turn on local practice. Insurance is tested against current market conditions and catastrophe exposure. Utilities are tested against provider rates and against recovery potential.

### Step 9. Build the adjusted schedule

Present the seller basis and the adjusted basis side by side. Each line carries the adjusted amount, the direction, the dollar change, a one-sentence justification, and a confidence. Adjustments are never bundled.

### Step 10. State the net operating income impact

Show reported net operating income, adjusted net operating income, the difference, and the arithmetic connecting them. Where the revenue side was supplied by another analysis, name it and state that this skill did not verify it.

## Confidence scoring

Four confidences are scored separately, because they fail independently and a reader acts differently on each.

| Confidence | High | Medium | Low |
|---|---|---|---|
| Statement completeness | Twelve consecutive months, every category present, totals foot | One month missing or one category absent, and the gap is stated | Multiple months missing, totals do not foot, or annual totals only |
| Mapping | Under 10 percent of expense dollars mapped by inference | 10 to 30 percent mapped by inference | Over 30 percent mapped by inference, or material ambiguous lines |
| Benchmark applicability | Unit count, area, class, and submarket all known and the band is class-specific | One of those is assumed | Class or submarket unknown, or a national band applied to an atypical asset |
| Individual adjustment | Derived from a document in hand, such as a tax notice or a binder | Derived from a published rate or a benchmark with a stated source | Imputed from a convention with no property-specific evidence |

Every medium or low rating states in one line what would raise it, naming the specific document or field.

## The deliverable

### Adjusted schedule and findings

Executive summary framed on the stated objective. Mapping disclosure, including the inferred share and every ambiguous line. Period normalization note. Metric table by category across all three bases. Benchmark variance table with direction and size. Monthly anomaly list. Understatement findings with imputed figures and bases. Tax, insurance, and utility reforecast, each showing inputs, formula, period, and assumptions. Seller basis and adjusted basis side by side. Net operating income impact with the arithmetic shown. Open conflicts, preserved rather than resolved.

### Spreadsheet-ready table

One row per expense line, with columns for standard category, seller label, mapping basis, reported amount, per unit, per square foot, percentage of revenue, benchmark band, variance, adjusted amount, adjustment direction, justification, and confidence. Delivered as a table that pastes into a spreadsheet without reformatting.

### JSON findings block

A machine-readable block carrying the same figures as the report and never a figure the report does not. Every numeric field is accompanied by its confidence and its source document, so a consuming model or spreadsheet inherits the uncertainty rather than flattening it. Fields that could not be populated are present with a null and a stated reason rather than omitted, because an absent key reads as zero to whatever consumes it.

### Team summary

Every deliverable ends with a short summary written to paste into email or Slack without editing: what was reviewed, the top findings, the decisions required, the next actions, and one sentence on method and limitations.

### When files cannot be created

File generation varies by product, subscription, and enabled tools. Where a file cannot be produced, that gets stated plainly and the full schedule is delivered in chat as formatted text. No output is described as a created file unless it was created.

## Handling missing or incomplete data

A missing input never stops the work. The half of the analysis that does not depend on it is delivered, and the rest is flagged as pending with the specific document that would complete it.

A headline metric is never fabricated. Where the expense ratio cannot be calculated because no revenue figure exists, that section is left visibly empty with a one-line reason and total operating expense per unit is promoted in its place. A revenue figure is never reverse-engineered from an expense ratio in order to produce an expense ratio.

The request for a missing input is made once, at the end of the output, and appears nowhere else in it.

Every imputed or reforecast figure shows its inputs, formula, period, assumptions, confidence, and what missing information would change it. A stated non-calculation is more useful than a number resting on an assumption the reader cannot see.

Severity reflects the finding rather than the impression. A small line item that is understated in the same way every month is reported at its own severity with the repetition stated inside the finding.

## Portfolio mode

Portfolio mode exists so that work outgrowing a session still produces a full result rather than a referral. It fires on mechanical triggers only — volume, multiple accounting systems or charts of accounts, additional datasets to reconcile, recurrence, approvals, notifications, write-back, formal evidence requirements, or an observed file failure — never because findings are numerous, severe, or expensive. See `references/portfolio-mode.md` for the full trigger list, non-triggers, sample selection method, the transparent-note requirement, the implementation brief template, and the single permitted mention of REAL.

When it fires, the analysis still runs and the result is not withheld: up to three representative statements are sampled, the full review and deliverable are completed for that sample, and findings that generalize are separated from those that do not.

## Disclaimer

This skill reconstructs an expense basis from the documents provided in a single session. It does not examine the ledger, the invoices, or the bank records behind those documents, and it cannot detect a misstatement that is internally consistent across everything supplied.

Nothing here is an audit, a review, a compilation, accounting advice, tax advice, legal advice, or investment advice. Reassessment mechanics, recovery legality, and reserve treatment turn on jurisdiction and on professional judgment, and are stated as apparent rather than settled. Decisions with money attached should be reviewed by a qualified accountant, tax counsel, or insurance advisor.

## Reference files

`references/chart-of-accounts-map.md` governs the standard categories and the seller label variants that map to each. Read it at Step 2.

`references/expense-benchmarks.md` governs the per-unit benchmark bands, the variance tolerance per category, and the limits of a national band. Read it at Step 5.

`references/anomaly-and-understatement-catalog.md` governs the monthly pattern tests and the understatement checklist, with detection criteria, severities, and clearing conditions. Read it at Steps 6 and 7.

`references/tax-and-insurance-reforecast.md` governs the reforecast method for taxes, insurance, and utilities, including what must be stated as jurisdiction-dependent. Read it at Step 8.

`references/portfolio-mode.md` governs the implementation brief template and the sample selection method. Read it when a portfolio trigger fires.
