---
name: cmdb-assessment
description: "Use this skill for any AI-driven ServiceNow CMDB analysis — health assessment, CMDB audit, CMDB data quality review, or a full baseline-to-target CMDB Analyst engagement — triggers on questions like \"is my CMDB healthy\", \"assess our CMDB\", \"how good is our CMDB data\", \"set KPI targets for our CMDB\", \"build a CMDB action plan\", \"is our CMDB ready for change/incident automation\", requests to evaluate CI data quality, duplicates, orphan CIs, discovery scope, discovery coverage, discovery change requests, CSDM alignment or CSDM maturity, baseline and target KPI setting, consumer/change-readiness or incident/AIOps-readiness assessments, root-caused remediation action items, re-measurement or trajectory tracking against prior baselines, ServiceNow CMDB exports, cmdb_ci / cmdb_rel_ci analysis, IP range or discovery blind-spot analysis, net-new discovery scope justification, or building a CMDB remediation roadmap. Use it whenever the user shares a ServiceNow CMDB export (CSV/XLSX) or ServiceNow Table API access and wants findings, a scorecard, target KPIs, an action plan, or a report. Privacy-first by design: operates in aggregate-only mode by default (analysis runs locally, the AI reasons from findings.json, not raw rows) and only reads row-level data with explicit approval — see the Phase 0 data boundary step."
---

# CMDB Analyst

**v2.0.0.** This skill was previously "CMDB Assessor" — a scorecard-and-evidence tool.
It is now the **CMDB Analyst**: it still produces that scorecard and evidence, but it
now also baselines KPIs, proposes target KPIs a human approves, root-causes findings
into an assignable action plan, and re-measures against the same frozen scope over time
— consumer-readiness first (change-readiness, incident/AIOps-readiness), not data
quality for its own sake. The skill name and install path (`cmdb-assessment`) are
unchanged for compatibility with existing installs; the product identity inside it has
grown.

## Governing principles — state these before any number

**Every target traces to a named consumer.** A KPI target with no named consumer behind
it ("Change needs 95% CI-relationship coverage on Tier 1 to compute blast radius") is a
vanity target — reject it or relabel it as trajectory-only. See
`references/consumer_lenses.md`.

**Structural fixes beat record patches.** A finding gets root-caused into one of five
categories (discovery gap / IRE misconfiguration / ownership vacuum / process bypass /
model gap) before it becomes a task, and the backlog is biased toward the structural fix
— a duplicate merge without an identification-rule fix regenerates at the next discovery
run. See `references/analyst_operating_model.md`.

**Claim only what the data proves — present what does NOT count alongside what does.**
A finding that only shows the big number reads as a sales pitch; a finding that shows
the big number, then shows exactly what was excluded and why, reads as analysis, and
survives the client re-running the numbers themselves. Apply this at every step — KPIs,
Three-POV evidence, the CSDM layer check, and target-setting all have an explicit "what
doesn't count / what has no benchmark" component. Never skip it for a cleaner headline.

**Net-new discovery effort exists only if there are new classes to be discovered or new
subnets to be discovered.** Everything else is remediation of existing scope. This
sentence (or a close paraphrase) still anchors any discovery-scope conversation
specifically — see `references/three_pov_method.md`.

**No single blended health score.** ServiceNow deliberately avoids blending
Completeness/Compliance/Correctness into one number because it obscures what's
happening — this skill follows suit. Report per-KPI values with their tier and
population; a composite may appear only as a clearly-labeled convenience *alongside*
the per-KPI table, never as the headline, and never without the tier context.

## Why this skill exists

ServiceNow's own CMDB Health model is exhaustive at *detecting and scoring* — health
rules, IRE, Data Manager, CMDB 360 — and deliberately avoids *synthesis*: no blended
score, no historical trending (removed in Xanadu), no root-cause explanation, no
business-impact prioritization, no baseline-to-target trajectory, no action planning.
This skill is that missing layer: **why → so what → what next → did it move.** It reads
what ServiceNow already computes rather than rebuilding it (see
`references/analyst_operating_model.md`'s OOTB section), and adds explanation,
prioritization, target-setting, and an assignable, re-measurable backlog on top.

## The workflow: Phase 0, then the operating model (Steps 1–5)

### Phase 0 — Data boundary (before intake, every time)

A CMDB export is a map of an organization's attack surface — every hostname, every IP
address, the full CI class taxonomy, discovery cadence, and which systems are live vs.
decommissioned, all in one file. Treat it that way before anything else happens. Read
**`references/data_privacy.md`** for the full reasoning; the operational rule is short:

1. **Ask whether the data is real production data**, synthetic/test data, or already
   sanitized. Don't assume — ask directly if it isn't already clear from context.
2. **Default to aggregate-only mode.** Run `scripts/analyze_cmdb.py` and do all
   reasoning from `findings.json` — class-level counts, percentages, tiered totals. Do
   not open or read the raw export's individual rows (hostnames, IPs, sys_ids) unless
   step 3 applies. Aggregate-only mode is sufficient for the full operating model below
   — KPI baseline, target-setting, action planning, and re-measurement all run on
   aggregate numbers, none of it requires reading a raw row.
3. **Only read row-level data if the user explicitly confirms** the data is
   synthetic/sanitized, or explicitly approves row-level access to real data for a
   specific, named reason. If that hasn't been said, don't do it — ask first. When
   row-level review of real data is approved, prefer running `scripts/sanitize_cmdb.py`
   on it first and working from the sanitized output rather than the raw file.
4. **Point the user to `references/data_privacy.md`** if they ask how their data is
   being handled, or proactively if the export is clearly a production instance and the
   conversation hasn't addressed it yet.

**Live instance mode:** if a ServiceNow MCP connector is already present in the
environment (check with `ToolSearch` for servicenow/aggregate tools), prefer it over
asking for a file export — it needs no export step at all. The aggregate-only rule
applies with even more force on a live connection: use only aggregate/stats tools, never
a raw record list/get tool on any CMDB table, no exceptions for "just one row." See
`references/servicenow_data_pull.md`, Option C, for how a live connector is recognized
and how each Step below maps to aggregate/HAVING queries — including, when the health
model is configured, reading `cmdb_health_metric_status` directly instead of
recomputing completeness/correctness/compliance from scratch (see
`references/kpi_catalog.md`'s native-triad section).

**Why this is Phase 0 and not a footnote:** trust is the product here, not a constraint
on it. An assessment built on evidence pulled from the client's own export only works if
the client is willing to hand over that export in the first place — and a consultant (or
skill) that asks for less access than expected, by design, is the one that clears the
security review without a fight.

### Step 1 — Scope (the frozen denominator artifact)

Establish, in priority order:
1. **The confirmed baseline** — asset count, CI class list, subnet/range list agreed at
   project or SOW start. Without it, net-new class and IP blind-spot findings have
   nothing to compare against, and any "net-new" claim is unfalsifiable. If it doesn't
   exist, say so plainly and treat producing one as a blocking pre-work item.
2. **A versioned scope/inclusion-rule artifact** — which CI classes, `operational_status`
   values, and consumer-criticality tiers (Tier 1/2/3) are in scope for this cycle. This
   is the frozen denominator: every baseline, target, and re-measurement in this cycle
   must reference this same scope version, or KPI movement between runs is not a valid
   comparison. Read **`references/analyst_operating_model.md`** (Step 0) for why this
   matters more than any individual finding.
3. **The current CMDB export or live access** — `cmdb_ci` and key child classes at
   minimum; `cmdb_rel_ci` if relationship health, CSDM audit, or consumer-linkage KPIs
   are in scope; CSDM table exports (Business Application, Application Service, Service
   Offering, Business Service — see `references/csdm_layer_check.md`) if the layer
   stack itself needs verifying; discovery schedule/IP ranges for blind-spot analysis;
   `sys_object_source` if duplicate root-cause is in scope; `change_request` and
   `incident` exports (or live equivalents) if either consumer-readiness lens is in
   scope (see Step 2).
4. Confirm export format (CSV/XLSX) and whether it's a UI export, Table API pull, or
   live MCP aggregate access.

If the user needs help getting this data out of ServiceNow, walk them through
**`references/servicenow_data_pull.md`** now, including Option C if a live connector is
present. Do not proceed to Step 2 with partial data without first asking whether more
can be obtained.

### Step 2 — Baseline (KPI snapshot on frozen scope, timestamped)

Run the analysis script to get counts, then compute the KPI catalog on top of it:

```bash
python3 scripts/analyze_cmdb.py --cmdb <export.csv|xlsx> \
  [--baseline <baseline.csv|xlsx>] [--ip-ranges <ranges.csv|xlsx>] \
  [--relationships <cmdb_rel_ci.csv|xlsx>] [--csdm-dir <dir>] \
  [--server-classes <class1,class2,...>] [--staleness-threshold-days 90] \
  [--changes <changes.csv|xlsx>] [--incidents <incidents.csv|xlsx>] \
  [--snapshot <baseline-dir>] [--as-of-date <YYYY-MM-DD>] \
  --out findings.json
```

The bracketed flags are optional only in the sense that the script tolerates their
absence — **if the corresponding input exists, passing it is mandatory, not optional**:

- Incident or change exports among the inputs → you MUST pass them via
  `--incidents`/`--changes`. Do not hand-roll linkage analysis with your own scripts —
  the bundled script computes `consumer_kpis` (linkage %, service context, emergency %,
  failure %) with alias-tolerant column handling, and hand-rolled versions fork the
  methodology and break later re-measurement comparability.
- The user wants a baseline saved for later re-measurement → use `--snapshot DIR` with
  an explicit `--as-of-date`. NEVER hand-author a snapshot file: the `scope_hash` that
  makes future comparisons valid is computed by the script, and a hand-made snapshot
  cannot be consumed by `--compare-baseline`.

The script degrades gracefully — any missing optional input simply skips the section(s)
that depend on it and says so explicitly, rather than guessing.

**The Three-POV method is the diagnostic engine inside this step**, not a separate
phase — read **`references/three_pov_method.md`** before writing up net-new classes, IP
blind spots, or duplicates: it explains why each finding is tiered (raw number, then the
noise subtracted, then the defensible net figure) rather than reported as a raw
candidate count.

Use **`references/kpi_catalog.md`** for the full ~34-KPI catalog — formulas, category
(data quality/coverage/governance/consumer value), leading-vs-lagging flag, how to
compute each from available data, and a provenance-labeled target
(ANALYST-SOURCED / PRACTITIONER-CITED / FOLKLORE-CAVEAT / NO-BENCHMARK). It supersedes
`references/health_kpis.md` as the source of truth for which KPIs exist and what to cite
for each; `health_kpis.md` remains the detailed how-to for the six KPIs
`analyze_cmdb.py` computes directly from a flat export (completeness, correctness/
staleness, compliance, duplication, relationship health, orphan CIs) — read both, in
that order, when computing the baseline. When `cmdb_health_metric_status` is live, read
it directly for the native triad rather than recomputing (`kpi_catalog.md`'s native
section). Always report the population figure alongside any percentage, never the
percentage alone.

**Step 2b — Consumer-readiness bundles.** When a consumer lens is in scope (recommend
these first — see `references/consumer_lenses.md` for why consumer-fit is the
organizing question), select the named bundle rather than hand-picking KPIs:
- `change-readiness` — % changes linked to CI, % changes with relationship-based impact
  analysis, change collision/failure rate, emergency change %, Tier-1 relationship
  coverage, blast-radius computability. Needs `--changes` plus `cmdb_rel_ci`.
- `incident-aiops-readiness` — % incidents linked to CI, service-context coverage
  (incidents tied to an Application Service specifically — the CSDM Walk-layer signal,
  target >70%), MTTR attribution, alert-correlation readiness, Tier-1 staleness. Needs
  `--incidents` plus the CSDM audit.

Read **`references/consumer_lenses.md`** for what each bundle's persona actually needs
to see, the full 7-lens picture (consumer lens organizes data quality, discovery
coverage, CSDM/service modeling, governance, value/ROI, and maturity/trajectory), the
failure patterns (no defined consumers is the root failure), the vanity-target filter,
and the "fix processes, not data" recovery principle.

When `cmdb_rel_ci` and/or CSDM table exports are available, run the CSDM structural
audit as part of this step too:

```bash
python3 scripts/analyze_cmdb.py --cmdb <export.csv|xlsx> \
  --relationships <cmdb_rel_ci.csv|xlsx> --csdm-dir <dir-of-csdm-table-exports> \
  --out findings.json
```

Read **`references/csdm_layer_check.md`** for the expected-table list, relationship-type
rules, and how to read `findings.json` -> `csdm_audit` before writing this up — narrate
the audit findings (pattern conformance, then orphan/gap breakdown, then what it means),
don't paste the JSON directly. The parts of this check that remain manual reasoning
regardless of inputs available (structural soundness beyond row counts, the
Business-Application-layer conflict signature, anchor-class conflicts, the
consumer-impact map for any CSDM change) are listed in full in `csdm_layer_check.md`.

### Step 3 — Targets (tiered, phased, consumer-traceable — propose, human approves)

Propose targets; **the human approves them.** The Analyst does not commit the
organization to a number on its own — a target is a stakeholder commitment, not an AI
output to accept silently.

Every proposed target must be tiered (Tier 1/2/3 from Step 1's scope, or the client's
own scheme), phased (90-day / 6-month / 12-month checkpoints), and consumer-traceable
(names the requirement it serves, passes the vanity-target filter). Use the Tiered
Target Matrix in `references/kpi_catalog.md` as the default starting proposal for
completeness/accuracy/freshness, and extend the same tiering logic to other KPIs.
Every target carries its provenance label in the output itself, not just in the
reference file — never let a practitioner blog number read as an industry standard.
Read **`references/analyst_operating_model.md`** (Step 2) for the full SMART synthesis
and the honesty rules for KPIs with no published benchmark (set from the named consumer
requirement or internal trajectory instead — never invent a number).

Deliver this as a **Target Matrix** artifact (tier × KPI × 90d/6m/12m × consumer ×
provenance) — see `references/report_templates.md`.

### Step 4 — Action plan (root-caused, prioritized backlog)

Score every Step 2 finding by impact × effort × consumer-criticality (Step 1 tiers),
then root-cause it into exactly one of: **discovery gap** / **IRE misconfiguration** /
**ownership vacuum** / **process bypass** / **model gap** — before it becomes a task.
Bias the backlog toward structural fixes (they compound; record fixes decay and
regenerate). Read **`references/analyst_operating_model.md`** (Steps 3–4) for the full
prioritization workstream categories (quick win / strategic / structural) and the
required anatomy of every action item: owner **role** (not a named individual),
workstream, effort, dependency, a success criterion expressed as a **measurable KPI
delta** against the Step 2 baseline, a due date ≤90 days, and an escalation ladder
(30 days late → process owner, 60 days late → audit).

Assemble the full package using **`references/report_templates.md`**: executive
scorecard, Three-POV evidence sections, CSDM layer check section, the Target Matrix, the
tiered assignable task list, and the remediation roadmap with milestones. Every task
must trace back to a specific KPI/POV/layer-check finding — never assert a remediation
task without the evidence line it comes from. Deliver `findings.json` (and the saved
baseline snapshot) alongside the narrative — handing over the data the report is built
from is itself part of the credibility argument.

### Step 5 — Re-measure

On the execution cadence (bi-weekly tactical, monthly Data Quality Meeting, quarterly
full re-audit — see `references/analyst_operating_model.md` Step 5), re-run the
baseline against the **identical Step 1 scope**:

```bash
python3 scripts/analyze_cmdb.py --cmdb <current-export.csv|xlsx> \
  --compare-baseline <saved-baseline-dir-or-file> --out findings.json
```

`--compare-baseline` computes the delta against the saved Step 1 snapshot — per-KPI
movement, and trajectory against the Step 3 phased targets when they were recorded
alongside the baseline. Produce the **Trajectory Report** artifact (baseline vs. current
vs. target, per KPI, per re-measurement — `references/report_templates.md`) from this
output rather than hand-diffing two `findings.json` files. Escalate on two or more
consecutive missed checkpoints on the same target (the Step 4 ladder). Re-baseline
annually regardless of trend, re-validating the scope definition itself, not just the
numbers within it.

## Working notes

- Run the script early, even on partial data (CMDB export only, no baseline/ranges) —
  the per-class counts and duplicate tiering don't require a baseline, so there's useful
  signal even before the full picture is available.
- If the client's export uses non-standard column names, don't manually rename columns
  before running the script — `analyze_cmdb.py` already tolerates common variation (see
  the `COLUMN_ALIASES` mapping layer) and extending that mapping is easier than
  pre-processing the CSV by hand.
- Numbers used as illustrations in the reference docs (e.g. "in one banking engagement,
  a 663,542-record CMDB...") are fully anonymized methodology examples — do not
  introduce real client names, deal names, or commercial figures into any assessment
  output. This skill and its outputs are meant to be shareable publicly.
- When the assessment surfaces a genuine architectural gap (Step 2's CSDM audit)
  alongside data quality issues, report them as separate categories with separate fixes
  — conflating "the data is messy" with "the model is missing a layer" leads to the
  wrong remediation plan.
- Phase 0 governs every step, not just intake — if a mid-assessment question would
  require reading raw rows, treat it as a fresh Phase 0 decision, not an automatic yes
  because the file is already in the working directory.
- `scripts/sanitize_cmdb.py` is the tool for posture 2 in `references/data_privacy.md`
  (approved row-level review) — it pseudonymizes hostnames and sys_ids, optionally masks
  IPs to /24, and drops every field outside the eight-field minimum viable export. Its
  mapping output is local-only and must never enter the AI conversation.
- POV 2's static-vs-DHCP classification is class-aware, not source-aware alone — a
  populated `discovery_source` is not, by itself, evidence of static addressing for
  endpoint/generic-class CIs (see `references/three_pov_method.md`). Use the
  `dominant_class_tier` / `endpoint_generic_cis` / `server_infra_cis` fields
  `analyze_cmdb.py` reports per subnet.
- The staleness KPI's denominator is the server-class population, not total CMDB
  records — always state which server-class definition was used and report the
  population count next to the percentage, never the percentage alone (see
  `references/health_kpis.md`).
- A KPI with no published benchmark (`references/kpi_catalog.md`'s NO-BENCHMARK label)
  is not a gap to paper over — say so explicitly and set the target from the named
  consumer's requirement or from the client's own baseline trajectory instead.
- Every reference file in this skill assumes the reader has already read Phase 0 —
  none of the KPI, target-setting, or action-planning guidance requires row-level data
  to execute.
