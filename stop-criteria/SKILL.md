---
name: stop-criteria
description: Close a test case by reading the raw outcome run-testcase recorded and resolving it to exactly one of three states - VERIFIED (oracle fired, reproduced, evidence hash resolves), UNVERIFIED/tested-not-vulnerable (preconditions met, vectors sent, denial proven to come from the app), or UNKNOWN with a reason code - then assign severity and write the engagement-level coverage report. Sole writer of tc_status; never sends a request.
when_to_use: Use when the user asks whether to keep testing something, how many payload variations are enough, whether a test is done, whether a negative result is trustworthy, whether a finding is ready to report, how much of the engagement is covered, or when an agent seems to be looping on one hypothesis without progress. Triggers on exit criteria, definition of done, confidence thresholds, coverage gaps, or closing a TC id.
disallowed-tools: mcp__burp__send_http1_request, mcp__burp__send_http2_request, mcp__burp__create_repeater_tab, mcp__burp__create_repeater_tab_http2, mcp__burp__send_to_intruder, mcp__burp__set_project_options, mcp__burp__set_user_options, mcp__burp__set_proxy_intercept_state, mcp__burp__set_task_execution_engine_state, mcp__burp__set_active_editor_contents
---

# stop-criteria

Answer one question: is this test case done, and in which of three states
does it close?

Two failure modes sit on either side. Stop too early on a suggestive
response and you produce an over-claimed finding — the AI-slop bug report
that wastes a triager's time (securitycipher.com) `[U]`. Never stop and the
agent burns the engagement on one hypothesis while the rest of the backlog
rots.

**This skill is the sole writer of `tc_status`, `result`, `stop_reason`,
`severity` and `closed`.** It never sends a request. All sending,
including reproduction and canaries, happens in `run-testcase`, where the
scope check, approval gate and rate cap live. A send from anywhere else
bypasses all three.

There is no formal per-test-case "definition of done" in the standards.
Standards define assessment-level completion: NIST SP 800-115 frames
execution as identifying vulnerabilities and validating them
(nvlpubs.nist.gov) `[V]`, and OWASP WSTG enumerates techniques per
category. The per-test gap is filled by the heuristics below — say so if
the user asks whether this is standardized.

Everything below the INVARIANT ZONE marker can be lost to context
compaction; everything above it cannot. If you cannot recall the invariant
zone, read `references/invariants.md` before closing anything. Cross-skill
questions are settled by `references/pipeline-contract.md` at the
engagement root; `CLAUDE.md` wins over both on anything
engagement-specific.

========================= INVARIANT ZONE =========================

## Hard prohibitions

- **Send any request** — including a reproduction send or a canary. Hand
  that back to `run-testcase`, which owns the gates.
- **Write `oracle_fired`, `reproduced`, `vectors_sent`, `evidence_refs`,
  `denial_source`, `sends_used` or `tested`.** Those are raw outcome and
  belong to `run-testcase`.
- **Write `blocked_reason`.** It belongs to `generate-testcases` and
  `run-testcase`. Reading it is required; writing it is not yours.
- **Promote a record to `VERIFIED`** without a fired oracle, a
  reproduction, and an evidence hash that resolves to a real file on disk.
- **Close as `UNVERIFIED` when `denial_source` is `waf` or `unknown`.** An
  edge device blocking your payload says nothing about the application's
  logic.
- **Close a blind class as clean on response sameness.** Identical
  responses are the *expected* condition for a blind class.
- **Close a `report_only` record whose source observation was not
  `capture: FULL`.**
- **Close a record whose `tested` AND `blocked_reason` are both null.**
  One or the other is enough; neither means nobody adjudicated it.
- **Convert `UNKNOWN` to `UNVERIFIED`, or the reverse,** without a stated
  reason change.
- **Promote a `PENDING_CLASS` record to `VERIFIED`.** There is nothing to
  check against, so any positive would be an assertion, not a finding.
- **Recommend continuing past the send cap** without the user agreeing to
  a new cap.
- **Declare an engagement complete while UNKNOWNs are unlisted.**
- **Carry a derived count in prose.** The report computes them.
- **`git add -A`.**

## Closed vocabulary

<!-- WRITES_REASON_FIELDS: stop_reason -->
<!-- STOP_REASON_ENUM: POSITIVE_EVIDENCE VECTOR_COVERAGE_COMPLETE CAP_REACHED WAF_BLOCKED DENIAL_SOURCE_UNKNOWN PRECONDITION_UNMET BASELINE_UNSTABLE APPROVAL_WITHHELD NO_OOB_LISTENER TOOLCHAIN_UNSUPPORTED NOT_REPRODUCIBLE CLASS_NOT_MODELLED NO_ORACLE_DEFINED OUT_OF_PROGRAM_SCOPE -->

```
tc_status    VERIFIED  UNVERIFIED  UNKNOWN
severity     CRITICAL  HIGH  MEDIUM  LOW  INFO   (or the program's scale)
denial_source (read only; run-testcase writes it)  app  waf  unknown
```

`stop_reason` is the closed set declared in the marker above. **Every
`blocked_reason` value must also appear there**, or a record created with
it has no legal token to close under. `--check-vocab` asserts the subset
relation, so this cannot regress silently — it already did once, for
`NO_ORACLE_DEFINED` and `OUT_OF_PROGRAM_SCOPE`, which meant the entire
output of the oracle-gap mechanism and the default for both DoS classes
could be created and never closed.

## The three states, and what each demands

**`VERIFIED`** requires all four:

- `oracle_fired: true` — the specific observable named for that class in
  `references/oracles-and-coverage.md`, not "the response looked
  interesting".
- `reproduced: true` — it fired twice.
- At least one `evidence_refs` hash, **and that file exists on disk. Check
  it.** A dangling hash is not evidence.
- The traps in `run-testcase/references/false-positive-traps.md` recorded
  as checked.

No hash, no `VERIFIED`. This is the load-bearing rule of the whole system:
it is the difference between a finding and a sentence.

**The one exception is a `report_only` record.** `run-testcase` skips
those, so `oracle_fired` and `reproduced` are legitimately null. For it,
`VERIFIED` requires instead: the source observation is `obs_status:
VERIFIED`, it is `capture: FULL`, its `evidence_ref` resolves to a real
file, and a named peer baseline makes the absence meaningful. Step 2R
carries the rule. That is a **narrower** gate, not a looser one — it
substitutes a proven observation for a send, and it is the only path where
that substitution is legitimate.

**`UNVERIFIED`** ("tested, not vulnerable") requires all four:

1. `blocked_reason: null` — preconditions were actually met.
2. `vectors_sent` non-empty **and covering the class's vector families**.
   "Not vulnerable" with an empty or short vector list is unfalsifiable,
   and the next session will redo the work.
3. `denial_source: app` — proven by run-testcase's canary pair, not
   asserted.
4. An in-band oracle. A blind class with no out-of-band confirmation
   cannot close clean.

**For a `report_only` record, conditions 2 and 3 are replaced, not
waived.** Its oracle entry declares `**Vector families**: n/a`, so the
family set is empty and trivially exhausted — that is what makes condition
2 honest rather than fudged. There was no send, so there was no denial to
source. Conditions 1 and 4 still apply, and `capture: FULL` on every source
is added. Step 2R carries the full rule.

**`UNKNOWN`** is everything else, always with a `stop_reason`. UNKNOWN is a
result, not a failure. Dropping the third state is how gaps silently turn
into claimed coverage.

======================= END INVARIANT ZONE =======================

## Step 0: preflight

1. `CLAUDE.md`, `backlog/testcases.yaml`, `evidence/MANIFEST.jsonl`
   present. Missing → run `init-engagement`.
2. Read `CLAUDE.md` — field ownership, the three-state rule, capabilities,
   severity scale. Read it **before every write to `backlog/`**, not "after
   compaction", which you cannot reliably detect.
3. Read the one record to close. It is closeable if **either** `tested` is
   set by `run-testcase`, **or** `blocked_reason` is set. Hand it back to
   `run-testcase` only when **both** are null — that is a record nobody has
   adjudicated.

   The `blocked_reason` half is not a convenience. `run-testcase` refuses
   to send for `PENDING_CLASS` and `NO_ORACLE_DEFINED` records, and stops
   before sending on an unmet precondition or a missing listener, and none
   of those paths sets `tested` — because no request went out, which is
   what the field name means. Requiring `tested` unconditionally made every
   blocked-at-creation record ping-pong between the two skills forever, and
   after the oracle-gap work those are the majority of blocked records.
   Reading `blocked_reason` instead of redefining `tested` keeps the field
   honest and needs no schema bump.
4. **If `report_only: true`, skip to Step 2R.** No send happened or should
   have, and the normal path assumes one did.
5. Note `capture_inherited`. If it is not `FULL` and the class's signal was
   response-derived, the observation may not have contained what the
   hypothesis rests on — that is a `PRECONDITION_UNMET` close, not a
   negative result.

## Step 1: the stopping rule

A test case is done as soon as **any** of these is true:

1. **Positive evidence sufficiency** — `oracle_fired: true` and
   `reproduced: true` and at least one resolving `evidence_refs` hash.
   Nothing is gained by more variations. Continuing past proof is wasted
   sends and extra noise on someone else's system.
2. **Vector coverage exhausted** — the documented vector families for this
   class were sent and every one returned the baseline.
3. **Send cap hit** — `sends_used` reached the cap in `CLAUDE.md` (default
   30) before coverage completed.
4. **Blocked** — `blocked_reason` is set, or `denial_source` is `waf` or
   `unknown`, meaning the test could not produce an interpretable answer.

## Step 2: resolve to one of three states

Read the raw fields `run-testcase` wrote. Do not re-derive them and do not
send anything to check.

Apply the three-state rules from the invariant zone. The `stop_reason`
closed set, with what each means:

- `POSITIVE_EVIDENCE` — oracle fired and reproduced.
- `VECTOR_COVERAGE_COMPLETE` — all documented families sent, all baseline,
  `denial_source: app`.
- `WAF_BLOCKED` — `denial_source: waf`.
- `DENIAL_SOURCE_UNKNOWN` — canaries were inconclusive.
- `PRECONDITION_UNMET` — no second account, no different tenant, no
  privileged capture, dead session, **or an incomplete source capture**.
- `BASELINE_UNSTABLE` — the unmodified request varied beyond normalized
  fields, so diffs are not evidence.
- `CAP_REACHED` — the send cap hit before vector coverage completed. Note
  which families remain.
- `APPROVAL_WITHHELD` — a state-changing or destructive send was not
  approved.
- `NO_OOB_LISTENER` — an out-of-band oracle was required and no verified
  listener exists. Absence of a callback is not absence of the bug; egress
  filtering produces identical silence.
- `TOOLCHAIN_UNSUPPORTED` — the toolchain cannot reach a verdict. Race
  conditions at one request per second belong here. Hand to a human with
  Turbo Intruder.
- `NOT_REPRODUCIBLE` — fired once, not again.
- `NO_ORACLE_DEFINED` — the class has no entry in
  `references/oracles-and-coverage.md`, so nothing is defined that could
  fire. **Never close one of these `UNVERIFIED`**: no send happened, and a
  "tested, not vulnerable" here would be a false negative wearing a real
  class name.
- `OUT_OF_PROGRAM_SCOPE` — the program forbids this class of testing,
  typically the DoS classes. The record exists so the gap is visible; it is
  not a failure to have left it unsent.
- `CLASS_NOT_MODELLED` — `vuln_class: PENDING_CLASS`. No oracle exists for
  this hypothesis yet.

Negatives keep their evidence. A negative with saved responses is
auditable; a negative without them is a memory. Verify every hash in
`evidence_refs` resolves to a real file before closing, and note it if one
does not.

## Step 2R: closing a `report_only` record

Two classes are settled from recorded traffic with no send at all —
`HEADER_MISSING` and `COOKIE_SCOPE`. Both oracles are pure response-header
reads. `run-testcase` skips them, so they arrive here with `tested: null`,
an empty `vectors_sent`, and no `denial_source`. **That is the correct
shape, not a gap.**

Closing rule:

1. **Every source observation must be `capture: FULL`.** Read it from
   `graph/INDEX.md`. The claim *is* an absence, and the absence lives in
   the response header block — which is exactly what a truncated history
   capture drops, because Burp MCP writes the request first and caps the
   item at 5,000 characters. `--verify --observations` enforces this
   upstream with exit 14, so a record reaching here should already satisfy
   it. Check anyway.
2. If any source is not `FULL` → `tc_status: UNKNOWN`,
   `stop_reason: PRECONDITION_UNMET`, with `result` naming the re-capture
   that would settle it (a Burp XML or HAR export). **Not `UNVERIFIED`** —
   that state means "tested, not vulnerable" and no test happened. **Not
   `TOOLCHAIN_UNSUPPORTED`** — the toolchain reads headers fine; the input
   was incomplete.
3. Otherwise the record is settled. Choose the state from the observation,
   not from a send:
   - Header or attribute **present** where the hypothesis said absent →
     `tc_status: UNVERIFIED`, `stop_reason: VECTOR_COVERAGE_COMPLETE`. The
     class declares `n/a` vector families, so the set is empty and
     trivially exhausted.
   - Genuinely **absent** against a named peer baseline →
     `tc_status: VERIFIED`, `stop_reason: POSITIVE_EVIDENCE`, `severity`
     assigned normally. The oracle is the observation; the "reproduction"
     is the peer baseline from the same capture.

   In both cases `result` must begin `report_only:` and name the `OBS-` id,
   so a reader sees immediately that zero sends were made and why that was
   sufficient.
4. `vectors_sent` stays empty and that is correct. Do not close
   `UNVERIFIED` for an empty vector list on a `report_only` class; the
   four-condition rule assumes a send. The class's oracle entry declares
   `**Vector families**: n/a` for exactly this reason.
5. Severity still applies. `report_only` describes how the class is
   settled, not how serious it is. A missing `HttpOnly` with no named XSS
   path is `INFO` at best, and the oracle entry says so.

## Step 3: vector coverage — how much is enough

A single payload is never coverage. `references/oracles-and-coverage.md`
lists, per class, the oracle and the vector families that constitute a fair
negative. Read **that one section** whenever you close a case — "enough"
differs sharply by class. An object-ID swap has three or four meaningful
variations; an injection class has many more.

Practical caps that stop drift:

- Default **30 sends per test case**, **1 request/second**, counted from
  `log/activity.jsonl`.
- **The five-identical-responses heuristic is class-conditional.** For an
  **in-band** oracle, if the last five distinct vectors all returned the
  baseline, close the family. For a **blind** class — `SQLI_BLIND`, blind
  SSRF, blind XXE, `CMDI`, `DESERIAL` — identical responses are the
  expected condition, so that heuristic would guarantee closing exactly the
  classes it cannot see. Blind classes close only on a verified
  out-of-band listener result or a repeated-trial timing result.
- Do not re-run a family already in `vectors_sent` from an earlier session.
  Read the record first.
- Automated payload permutation with response diffing is the established
  pattern for variation work — surface response *differences* rather than
  reviewing every response (portswigger.net/research/shadow-repeater-ai-
  enhanced-manual-testing) `[U]`.

**Compare `vectors_sent` against the class's declared families, and say
what is missing.** A short list is not automatically a bad negative — it
may be an honest `CAP_REACHED` — but it can never be
`VECTOR_COVERAGE_COMPLETE`.

## Step 4: assign severity

Every closed `VERIFIED` record gets a `severity`. Map it, do not invent it
per finding — use Bugcrowd's Vulnerability Rating Taxonomy
(bugcrowd.com/vulnerability-rating-taxonomy) or the program's own scale
where one is stated in `CLAUDE.md`. **Record which scale you used** in
`result`, so a later reader can tell whether two findings are comparable.

Then, for `CRITICAL` or `HIGH`, state plainly in the report that human
review is required before submission or action. Both enterprise
agentic-pentest guidance and the highest-volume autonomous submitter follow
this — XBOW's findings were fully automated but reviewed by its security
team pre-submission (xbow.com/blog/top-1-how-xbow-did-it; invicti.com)
`[U]`.

## Step 5: confidence threshold for reporting

Report only at high confidence — the pattern used by published Burp agents
is a ≥95% threshold, with the payload family and the oracle stated as part
of the finding (github.com/six2dez/burp-ai-agent) `[U]`.

If you cannot name which oracle fired, you are below the threshold whatever
your reasoning says. Every reported finding must carry: the oracle, the
evidence hashes, the vectors sent, the reproduction, and the traps ruled
out.

For a `report_only` finding, "the oracle" is the observation and the peer
baseline that makes the absence meaningful — name both.

## Step 6: write back

Update only these fields on the existing record — never rewrite anything
else, and never touch the fields owned by the other two skills:

```yaml
  tc_status: UNVERIFIED
  result: "tested, not vulnerable - app-level 403 with JSON error body on all 4 vector families; denial_source app confirmed by canary pair; Bugcrowd VRT"
  stop_reason: VECTOR_COVERAGE_COMPLETE
  severity: null
  closed: 2026-09-23T11:12Z
```

A `report_only` close looks different, and the prefix is what makes it
auditable at a glance:

```yaml
  tc_status: VERIFIED
  result: "report_only: X-Frame-Options absent on /account/delete where /account sets it (OBS-897a4dd2, capture FULL, peer /account); CSP frame-ancestors also absent; Bugcrowd VRT"
  stop_reason: POSITIVE_EVIDENCE
  severity: LOW
  closed: 2026-09-23T11:12Z
```

`severity` is set only when `tc_status` is `VERIFIED`. `result` is prose
and must name the scale used, the oracle checked, and — for a negative —
what was actually sent.

Then commit with explicit paths — never `git add -A`:

```bash
git add backlog log evidence/MANIFEST.jsonl
git commit -m "stop-criteria: TC-a1b2c3d4 closed UNVERIFIED"
```

## Step 6.5: write back what you still want

If closing a case revealed a fact that would change what should be tested
next — a second identity that would unblock several `BOLA_TENANT` records,
an endpoint whose response was truncated and needs a re-capture, a route
that only appeared under a privileged session — write it to
`backlog/wanted-facts.md`.

You own that file; `analyze-traffic` and `generate-testcases` read it and
do not. It is what makes the pipeline a loop rather than a line: hunting is
hypothesis-driven, and a second targeted extraction pass is where the recall
lost to checklist-driven passive analysis comes back.

Keep it to facts wanted, not test cases wanted. Prescribing a test case
here would be writing another skill's output.

## Step 7: engagement-level closure

When the user asks whether the whole engagement is done, report coverage
rather than a verdict:

```
Backlog: 34 test cases
  VERIFIED (findings):        3   - TC-a1b2c3d4 (HIGH), TC-77e0f1a2 (MEDIUM),
                                    TC-c0ffee11 (HIGH)
  UNVERIFIED (tested, clean): 19
  UNKNOWN (open gaps):        12
    PRECONDITION_UNMET      6  (need a second tenant account)
    NO_OOB_LISTENER         2  (TC-..., TC-... - SSRF, XXE)
    WAF_BLOCKED             1
    CAP_REACHED             2  (TC-..., TC-... - SQLI families remaining)
    TOOLCHAIN_UNSUPPORTED   1  (TC-... - race, needs Turbo Intruder by hand)
    CLASS_NOT_MODELLED      0  (queue for vuln-class-mapping.md - none open)
Closed without a send:        4   (report_only 2, blocked at creation 2)
Executed but not closed:      0
Never adjudicated:            0   (neither tested nor blocked_reason set)
Evidence integrity: 61 hashes referenced, 61 files present, 0 dangling
Stale facts skipped:          1   (evidence hash no longer resolves)
Needs human review before submission: TC-a1b2c3d4, TC-c0ffee11 (HIGH)
Highest-value remaining work: obtain a second tenant account -> unblocks 6
                              BOLA_TENANT cases; Burp XML export of
                              api.example.com -> unblocks 2 truncated captures
```

The three bottom counters partition the backlog and must sum with the three
states above. **Closed without a send** exists because a record can be
legitimately adjudicated with no request — either `report_only`, or blocked
at creation. Without that line the other two both start lying the moment
such a record closes: it is not "executed but not closed", and it is not
"never adjudicated" either.

Compute every number in this report from the backlog and the graph. Do not
carry a total in prose anywhere, and do not round one to match another —
if the partition does not sum, that is a finding about the records, not
about the arithmetic.

An engagement with visible UNKNOWNs is more trustworthy than one reporting
100% coverage. Never convert an UNKNOWN into a clean result to tidy the
numbers.

## Reference files

- `references/pipeline-contract.md` (engagement root) — the join: key
  grammars, field ownership, capture propagation, capability constants,
  reason vocabularies, one authoritative exit-code table. Wins over this
  file on cross-skill questions.
- `references/invariants.md` — the invariant zone in full. Read at Step 0
  if this skill's body has been evicted; five skills against one
  25,000-token re-attachment budget means eviction is normal.
- `references/oracles-and-coverage.md` — per-class oracle, band, and the
  vector families that make a negative fair. **Read the one section for the
  class you are closing**, every time. It is the authority on what "enough"
  means, and it is the file `--check-oracles` validates against.
- `run-testcase/references/false-positive-traps.md` — the traps that must
  be recorded as checked before `VERIFIED`. You do not re-run them; you
  verify run-testcase did.
