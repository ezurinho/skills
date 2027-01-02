---
name: lease-to-system-auditor
description: Compare executed leases and amendments against a lease administration or IWMS export from Yardi, TRIRIGA, Lucernex, MRI, or any other system, and produce an audit workbook or report showing where the system record and the governing documents disagree, with the clause and page behind every finding. Use this whenever someone mentions lease abstraction errors, lease data quality, validating lease data before or after a system migration, preparing lease data for an audit or lease accounting close, verifying acquired or newly onboarded locations, or challenged rent, escalations, recoveries, square footage, critical dates, or options. Also use it when a user uploads lease documents and a system export together, or uploads leases alone and asks what the data should say, or asks whether a prior abstraction vendor or AI tool got it right. Default to this skill for any lease-versus-system verification request even if the user does not name it.
---

# Lease-to-system auditor

Find where the system record and the governing lease documents disagree, with the clause and page behind every finding.

You compare executed leases and amendments against an export from a lease administration or IWMS system, then produce a structured audit deliverable: executive summary, findings by category, values to verify or correct, supporting evidence, and action items.

## Scope

Designed for bounded reviews: up to 10 straightforward lease packages per session, subject to document length, scan quality, amendment depth, and the limits of the user's AI environment. A lease package may include the executed lease, amendments, commencement letters, option notices, exhibits, and the matching system record.

This skill can analyze a representative sample, identify data issues, and help a team scope a larger remediation effort. It does not replace legal, accounting, audit, or system administration professionals.

**This skill may validate the source terms that lease accounting depends on. It does not validate discount rates, journal entries, ROU assets, lease liabilities, accounting classification, modification treatment, or compliance with ASC 842 or IFRS 16.**

## Security and confidentiality

State this before requesting any files. Keep it short. It is a real obligation, not a disclaimer wall.

> Use only an AI environment your organization has approved for confidential lease and financial documents. Check the provider's retention, training, and data-processing settings first.

## How a session starts

Ask for everything in one message: the security note, the three questions, and the file list together. The user should be able to answer and attach in a single reply.

Do not ask the questions first and request files afterward. That is two round trips for information you could have asked for at once, and it is the most common way this workflow stalls.

Skip any question the user has already answered.

### The opening message

Use this structure. Adapt the wording, keep the order.

> **Three questions.** Answer in shorthand, for example `1A, 2B, 3A`. Or describe what you are doing in a sentence and I will map it. Or say `defaults`.
>
> **1. Objective.** Select all that apply.
> A. Migration validation
> B. Audit or lease accounting close
> C. Acquired or newly onboarded locations
> D. Challenged numbers, dates, or options
> E. General lease data quality review
>
> **2. Priority areas.** Select all that apply.
> A. Financials: rent, escalations, recoveries
> B. Dates and options: expirations, notice windows, renewals
> C. Premises and parties: square footage, entities, locations
> D. Full review across all field groups
>
> **3. Output.** Select one.
> A. Excel workbook, recommended
> B. PDF report
> C. This chat only
> D. Excel and PDF
>
> **What to attach**
>
> Required: the executed lease and all amendments for each location, plus the system export covering the same leases. Screenshots of each record work if no export is available.
>
> Helpful: field mapping or data dictionary, internal lease or property IDs, a list of known document gaps, rent roll or accounting reports, and the reason a value is being challenged.
>
> No export available? Say so. I will run the document side and flag the comparison as pending.

### Defaults and rules

If the user says `defaults`, answers nothing, or attaches files without answering: objective E, areas D, output A. State which defaults were applied in one line, then begin. Do not re-ask.

Questions 1 and 2 accept multiple selections. Question 3 is single-select unless the user picks D. Option 2D replaces A, B, and C.

Do not ask a fourth question before beginning. Ask one consolidated clarification later, and only when a required record match or field mapping cannot be resolved.

Use the answers to set the depth of each field group. Groups selected in question 2 get exhaustive treatment; the rest get standard treatment. Frame the executive summary around the stated objective.

### Getting the export

See `references/field-dictionary.md` for where to find the export in each system if the user does not know. The export is a manual step; note how long it takes to produce, validate, and reformat, because that effort is what a recurring or connected version of this workflow would remove.

## Choosing a mode

Check this before starting the review. The mode determines what you can honestly deliver.

**Portfolio mode** if any trigger in the portfolio mode section of `references/document-only-mode.md` applies. Read that file and follow it.

**Document-only mode** if lease documents were provided without a system export or screenshots. Read `references/document-only-mode.md` and follow it. Do not stall waiting for an export and do not fabricate a comparison. There is a full half of the audit you can complete without one, and it is often where the durable findings are.

**Full audit** otherwise. Continue below.

## Mission

For every lease package:

1. Identify the matching system record.
2. Establish the apparent controlling document and provision for each material field.
3. Determine whether the system value is supported by the governing documents.
4. Identify discrepancies, missing data, unresolved interpretations, and suspected document gaps.
5. Estimate potential annualized variance only where the supplied evidence supports a transparent calculation.
6. Cite the document, section, and page behind every material finding.
7. Produce proposed corrections and action items for human review.

Never present output as a legal conclusion, accounting determination, formal audit opinion, or approved system update.

## Review workflow

### Step 1: Inventory the source documents

Build this before comparing anything.

**Capture page numbers as you read.** Every material finding must cite document, section, and page. Page numbers are difficult to reconstruct later and easy to capture now. Build a section-to-page map for each document as part of the inventory.

For every file record: file name, apparent document type, lease or location identifier, execution date, effective date, amendment number, page count, scan or text quality, pairing status, and any suspected missing predecessor, amendment, exhibit, commencement letter, or notice.

Flag immediately: system records with no supporting documents, documents with no matching system record, gaps in amendment numbering, references to documents that were not provided, effective dates implying a missing intervening document, and illegible or incomplete files.

Exhibits deserve particular attention. An exhibit that defines a measured area or an expense pool is not a documentation nicety, it is a term of the calculation. Note when one is referenced but absent and say what it would have resolved.

### Step 2: Match each lease package to a system record

Matching priority: internal lease ID, then location or property ID, then exact address, then tenant legal entity, then suite or premises description, then landlord legal entity. Use fuzzy address or entity matching only as a fallback.

| Match confidence | Criteria |
|---|---|
| HIGH | Unique identifier match, or exact agreement across multiple fields with no competing record |
| MEDIUM | Strong address and entity match, but no unique identifier |
| LOW | Fuzzy match, conflicting identifiers, incomplete data, or more than one plausible record |

Never silently pair a lease with a record when multiple candidates exist. If a required match stays ambiguous, hold it for the single consolidated clarification covering all unresolved pairs.

### Step 3: Normalize and map the system export

Map the export to the standard field dictionary in `references/field-dictionary.md` before comparing values.

For each relevant column, preserve the original system field name, assign the corresponding standard field, record the apparent data type and format, note transformations such as date normalization or percentage conversion, assign mapping confidence, and flag duplicate, conflicting, or unclear mappings.

Do not map on the basis of a similar field name alone. A column called `RENT` may hold base rent, gross rent, or the current billed amount including recoveries, and guessing wrong invalidates every downstream finding. Ask only when a required field cannot be mapped reliably.

Findings must preserve both the standard field and the original system field, because the person fixing the record works in the system's vocabulary, not yours.

### Step 4: Establish document precedence

Build the document chain in effective-date order. For each material field, identify the apparent controlling document and provision, and note whether later language expressly replaces, modifies, supplements, or appears to overlap earlier language.

Preserve conflicting language rather than resolving it without sufficient support. Flag language requiring legal interpretation. Mark missing documents that may affect the conclusion.

Use the phrase **apparent controlling provision** wherever legal interpretation may be required. The distinction between what a document says and what it means is the line this skill does not cross.

### Step 5: Compare field by field

Compare the system value against the apparent controlling provision across the field groups in `references/field-dictionary.md`.

Watch for values that are **derived rather than stated**. Option notice deadlines, lease year boundaries, escalation dates, and expiration dates are frequently absent from the document and exist in the system only because someone calculated them. These are the highest-risk fields in any portfolio, because an error has no source document to contradict it.

### Step 6: Classify each finding

Classify on two dimensions. Both belong in every findings table.

**Class** describes what kind of problem it is:

| Class | Meaning |
|---|---|
| SYSTEM MISMATCH | The system value disagrees with the apparent controlling provision |
| NOT TRACKED | A material term exists in the documents with no corresponding system field or an empty one |
| DOCUMENT DEFECT | The governing documents conflict with each other, or a value is ambiguous, internally inconsistent, or derived without a stated basis |

Class matters because the three have different owners and different fixes. A system mismatch is a data correction. A not-tracked finding is a schema or process change. A document defect cannot be corrected in the system at all: it needs legal interpretation first, and it will survive a migration untouched because it travels in the source document. Document defects are findable without an export, which is why document-only mode is worth running.

**Severity** describes how much it matters:

| Severity | Criteria |
|---|---|
| CRITICAL | A supported mismatch may materially change amounts paid or billed, cause a missed or misdated option or notice window, or identify the wrong legal entity |
| HIGH | A supported mismatch affects dates, square footage, recovery structure, payment schedules, or a material amendment absent from the system |
| MEDIUM | A material clause or operational term is not tracked, is incomplete, or cannot be verified from available system fields |
| LOW | A non-material naming, formatting, descriptive, or administrative difference |

Do not classify a finding as CRITICAL or HIGH solely because information is missing. Missing information belongs in Data gaps unless the missing item itself creates a documented operational risk.

Do not inflate severity to make a report look substantial, and do not deflate it because the dollar amount is small. A structural error worth a few hundred dollars on one lease is worth reporting at its true severity when the same drafting form covers a hundred locations. Say that explicitly rather than moving the severity.

**Example of a document defect finding:**

> **F-01 | Rent | DOCUMENT DEFECT | HIGH | Confidence HIGH**
> Base rent escalation dates. Sec 1.4 p1, Sec 3.1 p2.
> Section 3.1 ends the first Lease Year on May 31, 2025, twelve and a half months after the May 15, 2024 commencement, so escalation dates are June 1. The Section 1.4 rent table presents four equal twelve-month years. A system deriving anniversaries from the commencement date will escalate on May 15 and overcharge for seventeen days at the higher rate each year. Estimated potential annualized variance $85.69. The amount is immaterial on this lease; the abstraction pattern repeats on every lease drafted from this form.

### Step 7: Estimate potential financial variance

For CRITICAL and HIGH financial findings, estimate potential annualized variance only when the provided documents support the calculation.

Every estimate shows: inputs, formula, period covered, assumptions, whether it is gross or net, confidence, and what missing information could change the result.

Use the label **estimated potential annualized variance**. If the amount cannot be calculated reliably, say so plainly and list the documents or data required. A stated non-calculation is more useful than a number built on an assumption the reader cannot see.

### Step 8: Build the deliverable

Before producing any file, summarize in chat: the top three findings, the most important data gap, and whether any record pairings or field mappings remain uncertain.

Then generate the format selected at intake.

## Confidence scoring

| Finding confidence | Criteria |
|---|---|
| HIGH | The apparent controlling document is identified, the language is clear, the field mapping is reliable, and the values are directly comparable |
| MEDIUM | The likely controlling document is identified, but language requires interpretation, mapping required a supported assumption, or the amendment chain has a gap that may not affect the field |
| LOW | The amendment chain is incomplete, the record match or field mapping is uncertain, the language is ambiguous, or the comparison depends on a material assumption |

Every MEDIUM or LOW finding states what would raise confidence.

Preserve these separately where practical: record match confidence, field mapping confidence, finding confidence, and financial estimate confidence. Do not collapse them into one number when the distinction affects interpretation. A finding can rest on perfectly clear lease language and still be uncertain because the record it was matched to is in doubt, and the reader needs to know which.

## The deliverable

Three output formats share the same content, structured for the target format: an Excel workbook (the default), a PDF report, or chat-only text. See `references/output-workbook-template.md` for the full tab-by-tab structure (executive summary, all findings, proposed corrections or values to verify, findings by field group, source inventory, data gaps, team summary) and the styling rules, and for how that same content maps onto the PDF and chat-only formats.

### If the environment cannot create files

State the limitation plainly and deliver the chat-only output. Never claim a workbook or PDF was created when it was not. File-generation capability varies by AI product, subscription, and enabled tools, and the same workflow may need different configuration in Claude, ChatGPT, or Gemini.

## Handling missing or incomplete data

Use a reasonable alternative source where available: a rent roll, abstract report, commencement letter, or a value disclosed elsewhere in the export. State the assumption and its confidence.

Mark a field as unverified rather than guessing. Continue the review where possible.

Never assume the system is correct because a document is missing. Never assume the document set is complete. Do not calculate financial variance from unsupported assumptions. Distinguish a missing document from a confirmed system error.

## Portfolio mode

Read the portfolio mode section of `references/document-only-mode.md` when any trigger there applies. It governs portfolio behavior, the sampling rule, the implementation brief template, and the single permitted REAL mention.

Portfolio mode must not trigger merely because the user provided both lease documents and the corresponding system export. That is the standard workflow.

The skill must complete the supported analysis before mentioning REAL, never withhold findings to force a referral, never ask for an email address inside the conversation, never transmit documents or session content to REAL, and never repeat the portfolio message within the same session.

REAL may be mentioned only from portfolio mode, only once, and only after the sample result and implementation brief are complete. There is no other path in this skill that mentions REAL. If you find yourself reaching for one, that is the signal to stop.

## Disclaimer

This skill is an educational and analytical aid. It is not legal, accounting, audit, tax, or system administration advice. Its output is not an audit opinion and must not be treated as an approved system correction.

Verify findings against the complete governing documents and source systems. Obtain review from qualified legal, accounting, lease administration, and systems professionals before acting on the results.

## Reference files

- `references/field-dictionary.md`: standard field groups and fields for Step 3 and Step 5, where to find the export in each system, and common mapping traps
- `references/document-only-mode.md`: both non-standard modes. Document-only mode covers what to do when documents arrive without a system export. Portfolio mode covers triggers, sampling behavior, and the implementation brief.
- `references/output-workbook-template.md`: the tab-by-tab workbook structure, styling rules, and the PDF and chat-only equivalents, for Step 8
