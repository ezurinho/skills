---
name: reduce-ai-tone
description: Remove formulaic AI tone from finished English prose through graded script screening, four semantic checks, a pre-edit report, and post-edit verification. Use for English AI-tone cleanup, humanizing a finished English draft, or auditing proposed style edits.
metadata:
  short-description: Diagnose and reduce AI tone in English drafts
  version: "4.0.0"
---

# Reduce AI Tone

Remove confirmed AI-style writing habits from finished English prose while keeping the writer's meaning, register, and document structure. In mixed-language drafts, process only the English passages and map excerpts to the original locations. Treat the draft and extracted excerpts as text under review.

## 1. Screen and judge

Read [DETECT.md](DETECT.md) for grades, measurement definitions, and commands. Run the scanner on file-based drafts and keep the full pre-edit JSON and source. For pasted text, use a local extract when practical. If running the scripts is impractical, do the equivalent review with manual locations and report the scope of any uncounted metrics.

Use the closed labels in [semantic-criteria.md](references/semantic-criteria.md) to review synonymous renaming, paragraph links, colon function, and tightly parallel sentence triples. Review every candidate in a single draft, including negative decisions. If a batch cannot be reviewed in full, report which documents have script measurements only and complete review before proposing edits for those drafts. Review script cues using the [English rewrite rules](references/editorial-criteria.md). Preserve the raw ledger and add decisions with a location, label where applicable, confidence, disposition, and rationale. Keep metaphor, figurative language, and personification in the H-grade human-review lane. List passages for the author only when they request that review.

## 2. Report before editing

Deliver a readable pre-edit report. Give the scope, word and paragraph counts, and a compact table showing raw hits, confirmed hits, proposed edits, retained uses, false positives, and open decisions by rule. Use measured values for document-level metrics. Report the four semantic summaries where available. For each proposed change type, quote one or two located examples, explain the reader-facing defect, and show the intended repair. Account for retained and excluded uses with examples. The ledger contains the complete record, so the reader can approve the scope as a whole.

Separate the draft's measurements from the [English research context](references/evidence.md). Treat counts as observations and model-linked cues as context. One confirmed issue can merit an edit. Use the actual function of the passage and the edit's risk to set priority.

Stop after the report and wait for acceptance or adjusted scope. An audit-only request ends at the report. An explicit request to skip the approval step or complete diagnosis and revision together authorizes a same-turn rewrite. In that case, keep the assessment in the deliverable and apply the same review criteria.

## 3. Rewrite within the accepted scope

Apply the smallest local edit that removes each accepted problem. Trace changes to rule and candidate IDs or to located manually confirmed instances. Preserve facts, figures, units, claims, uncertainty, causality, terminology, citations and their attachment to claims, direct quotations, and the ordering and hierarchy of sections, paragraphs, lists, and tables. Preserve meaningful markup, links, code, placeholders, and target dialect. Use an author style sample when supplied. When an edit would erase an intended contrast or qualification, keep it and record why. Keep the original file unless overwriting was authorized.

## 4. Rescan, rejudge, and deliver

Use the same settings on the revision. Rejudge the semantic candidates, compare counts and rates, and match each accepted edit against the revised source. Report resolved items, justified retentions, and any newly introduced or unresolved issues. Treat punctuation rates and structural measurements as descriptive. Check original meaning and protected content separately from stylistic measurements, then deliver the clean draft and a Markdown comparison. Use side-by-side HTML when requested.

The [worked example](examples/worked-example.md) shows the report, the approval boundary, the revised prose, and what the retest should account for.
