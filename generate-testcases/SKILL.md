---
name: generate-testcases
description: Turn traffic observations into an append-only, deduplicated, evidence-linked test-case backlog - each record carrying a hypothesis, its source observation, a version-pinned methodology reference, preconditions, a script-built dedup_key, a path-semantic safety class, a tier, and a two-state creation status. Writes plans only; never sends a request and never assigns VERIFIED.
when_to_use: Use when the user wants to build a test plan from recon, decide what to test next and in what order on an authorized target, convert observations into tracked test cases, populate or grow backlog/testcases.yaml, or resume a prior engagement without repeating work. Triggers on test-case backlog, dedup_key, hypothesis tracking, WSTG or OWASP API Top 10 test planning.
disallowed-tools: mcp__burp__send_http1_request, mcp__burp__send_http2_request, mcp__burp__create_repeater_tab, mcp__burp__create_repeater_tab_http2, mcp__burp__send_to_intruder, mcp__burp__set_project_options, mcp__burp__set_user_options, mcp__burp__set_proxy_intercept_state, mcp__burp__set_task_execution_engine_state, mcp__burp__set_active_editor_contents
---

# generate-testcases

Convert observations into testable hypotheses, then into backlog
records. The purpose is not to produce many test cases — it is to
produce test cases that are traceable, non-duplicated and prioritized,
so a session that ends mid-engagement can resume without redoing work.

The failure this skill exists to prevent: agents repeat reconnaissance
and regenerate the same work across sessions because they cannot tell
what has already been tried. Two sources describe it, both weak —
penligent.ai's "AI Pentesting Needs a Memory Model, Not a Bigger Prompt"
is a vendor blog, and dev.to's "Your AI Agent Forgets Its Rules Every 45
Minutes" is one team's account of their own six-agent system, so the
45-minute figure is theirs and not a general finding. The argument stands
on its own logic regardless: an append-only backlog with no key cannot
tell a new hypothesis from a repeated one. Deterministic dedup keys and
derived stable IDs are the fix.

Everything below the INVARIANT ZONE marker can be lost to context
compaction; everything above it cannot. If you cannot recall the
invariant zone, read `references/invariants.md` before writing anything.
Cross-skill questions — key grammars, field ownership, capture
propagation, capability constants — are settled by
`references/pipeline-contract.md` at the engagement root, which wins
over this file.

========================= INVARIANT ZONE =========================

## Hard prohibitions

- **Send any HTTP request, open a Repeater tab, or populate Intruder.**
  `disallowed-tools` blocks the known v1.3.0 send and config tools, but
  Bash can still reach the network — so read-only is enforced intent, not
  a guarantee. Staging a `RACE` parallel-send group belongs to
  `run-testcase`, not here; do not read the capability table as
  permission.
- **Write `tc_status: VERIFIED`**, or write into `result`,
  `stop_reason`, `severity`, `closed`, `oracle_fired`, `reproduced`,
  `vectors_sent`, `evidence_refs`, `denial_source`, `sends_used`,
  `tested`. Initialize those empty and leave them alone.
- **Edit any existing record.** Append only means append only. Extra
  observation links go to `backlog/links.jsonl`.
- **Build a `dedup_key` by judgment** instead of running
  `bin/normalize_path.py --key`. If it exits 20, write nothing.
- **Allocate or invent a `TC-` id.** It is derived from the key.
- **Invent a `vuln_class` token**, or map an observation to the
  nearest-fitting token when none fits. Use `PENDING_CLASS`.
- **Create a record without a `host`**, or for any host failing the scope
  rule — including any entry in `hosts` and any step's own `host`.
- **Write a wildcard `wstg_ref`** (`WSTG-ATHN-*`). Version-pinned ID or
  `null` with a note.
- **Mark an out-of-band, race, WebSocket-frame, smuggling or DOM class
  ready-to-run** when the toolchain cannot reach a verdict.
- **Create a runnable record for a class with no oracle entry.**
  `NO_ORACLE_DEFINED`, always.
- **Set `report_only: true`** unless every source observation is
  `capture: FULL`.
- **Bulk-generate to look productive.** Twenty duplicated or unfounded
  records are worse than five traceable ones, because every unfounded
  record costs a real send later.
- **`git add -A`**, or stage `graph/`.
- **Carry a derived count in prose.** Get it from the tool.

## Closed vocabularies

Never invent a variant. `--check-vocab` and `normalize_path.py --key`
reject them.

<!-- WRITES_REASON_FIELDS: blocked_reason -->
<!-- BLOCKED_REASON_ENUM: PRECONDITION_UNMET NO_OOB_LISTENER TOOLCHAIN_UNSUPPORTED OUT_OF_PROGRAM_SCOPE CLASS_NOT_MODELLED NO_ORACLE_DEFINED -->

```
tc_status (at creation)   UNVERIFIED  UNKNOWN      # never VERIFIED
safety_class              READ_ONLY  STATE_CHANGING  DESTRUCTIVE
tier                      1 2 3 4 5 6 7
priority (derived)        HIGH (1-2)  MEDIUM (3-5)  LOW (6-7)
capture (inherited)       FULL  REQ_TRUNCATED  RESP_MISSING  RESP_TRUNCATED

blocked_reason  (this skill writes it; required whenever
                 tc_status: UNKNOWN, null otherwise)
    PRECONDITION_UNMET      NO_OOB_LISTENER
    TOOLCHAIN_UNSUPPORTED   OUT_OF_PROGRAM_SCOPE
    CLASS_NOT_MODELLED      NO_ORACLE_DEFINED
```

`vuln_class` is the closed enum in `references/vuln-class-mapping.md` —
the fenced block under the line-start heading "The closed enum". That
block is machine-read; keep it parseable and keep its `ENUM_TOKEN_COUNT`
marker in step with it in the same commit.

Two tokens four characters apart, different fields, different meanings —
do not conflate them: `OUT_OF_PROGRAM_SCOPE` (a `blocked_reason`: program
rules forbid the test) versus `OUT_OF_SCOPE_ADJACENT` (an
observation-level `unknown_reason`: the surface sits on an out-of-scope
host). Writing the wrong one yields a valid token in a valid field, so
the vocabulary check passes and the meaning is wrong.

There is deliberately **no `EVIDENCE_INCOMPLETE` token**. A
capture-incomplete record uses `PRECONDITION_UNMET` — the missing
precondition *is* a complete capture, and the unblock action really is
"obtain it" — with `capture_inherited` carrying the detail. Adding a
seventh token would have required editing stop-criteria's closed
`stop_reason` set in the same commit, because every `blocked_reason` must
also be a legal `stop_reason` or the record cannot close.

## dedup_key grammar

```
dedup_key = <HOST>:<VULN_CLASS>:<METHOD>:<route_id>:<parameter>
tc_id     = TC-<sha256(dedup_key)[:8]>
route_id  = <normalized_path> [ "#" <operation> ]
```

```bash
bin/normalize_path.py --key api.example.com BOLA GET /api/order/1001 id
# -> api.example.com:BOLA:GET:/api/order/{id}:id
# -> TC-a1b2c3d4
```

Five colon-delimited fields, always. A port's colon becomes `_`
(`example.com:8443` → `example.com_8443`) so the field count never
varies. A colon in the parameter slot becomes a dot — sub-structure is
common and useful (`race.limit_overrun.coupon`,
`override.x_http_method_override.delete`, `graphql.User.email`) but a
sixth field would break splitting.

**The host is part of the key and this is load-bearing.** Without it,
`api.example.com` and `api-staging.example.com` — or two tenants on
separate hostnames — produce byte-identical keys for the same endpoint.
Dedup then prints `SKIPPED (dup)` and the second host is never tested.
That does not merely fail to dedup; it silently deletes coverage while
the report line reads as success.

An LLM cannot be a hash function. Asked whether `john.doe` is a slug or
whether `2024` is an ID, the model answers differently on different days;
keys diverge, dedup stops working, and the backlog fills with regenerated
work. The script decides by regex, identically every time, under the same
`normalize_version` that stamps `analyze-traffic`'s `obs_key`. If it
errors or is missing: **fail closed, write nothing.**

For single-endpoint RPC the `#operation` slot survives into `route_id` —
pass `--operation`. Without it every GraphQL mutation on `/graphql`
collapses into one test case per class.

Parameter slot conventions are per class in the mapping file. Most
classes take `observation.artifact_name` verbatim — it is a required
validated field, so the slot is **copied, not inferred**. Classes with
real sub-structure build the sub-slug from their own convention:
`race.*` `override.*` `session.*` `archive.*` `dom.*` `mfa.*` `saml.*`
`password.*` `ratelimit.*` `graphql.*`. If a class has no convention,
that is a bug in the mapping file: report it rather than inventing one.

## Scope

Apply the matching rule from `CLAUDE.md` literally, then
`scope_exclude.txt` — **exclusion wins over allow**. Bare host = that host
only. `*.` = subdomains, only where the program authorizes them. IP and
`host:port` entries match literally: an IP is not equivalent to a hostname
resolving to it, and port 443 does not cover 8443.

Check `host`, **every** entry in `hosts`, and **every** step's `host`. If
any fails, do not create the record. A flow touching an SSO domain and
then an API domain cannot be described by one scalar, and scope-checking
only the scalar lets a step send to a host nobody authorized. That is a
safety hole of the same shape as the redirect-chain gap, not a tidiness
issue.

## Safety classification

From path semantics, then consequence — **never** from HTTP method.
Method-based classification calls `GET /api/token/revoke` read-only and
`POST /api/search` state-changing; both are wrong.

Any path containing `delete`, `remove`, `revoke`, `logout`, `transfer`,
`refund`, `payout`, `invite`, `send`, `email`, `purge`, `reset`,
`disable`, `deactivate`, `publish`, `approve` is at least
`STATE_CHANGING` regardless of method. Irreversible, moves money, emails
or notifies a third party, deletes data, changes credentials, **affects
other users**, or degrades the service ⇒ `DESTRUCTIVE`. When unsure
classify up: the cost is one approval prompt, and the cost of
under-classifying is an irreversible action on someone else's production
system.

One exception needs help: `METHOD_OVERRIDE` mirrors the **tunnelled**
verb, not the outer one. A `POST` carrying `X-HTTP-Method-Override:
DELETE` is a delete; the path may be innocuous and the outer method plain.

Third-party-harm classes prove the **defect**, never the **impact at
scale**: `CACHE_POISON`, `SMUGGLING`, `XSS_STORED`,
`PROTOTYPE_POLLUTION`, `ARCHIVE_EXTRACT`, `MAIL_HEADER_INJECT`,
`CSV_INJECTION`, `RATE_LIMIT`, `REGEX_DOS`, `GRAPHQL_DOS`.

Classes most programs forbid outright (`REGEX_DOS`, `GRAPHQL_DOS`, often
`SMUGGLING`) default to `blocked_reason: OUT_OF_PROGRAM_SCOPE`.
`SECRET_LEAK` and `SUBDOMAIN_TAKEOVER`: finding it is legal, using it is
not — never authenticate with a discovered credential, never claim a
dangling namespace.

## Capability gating

Read `## Capabilities` from `CLAUDE.md`. It is written by
init-engagement's probe, which is authoritative — tool names and counts
differ sharply between the official extension and forks. The values below
are the expected defaults for official `mcp-server` v1.3.0; the probe
overrides them.

If a required capability is absent, **still generate the class** but
block it at creation with the matching `blocked_reason`, never as
ready-to-run. A test case the toolchain cannot execute closes as a false
negative later.

| Capability absent | `blocked_reason` | Classes |
|---|---|---|
| `oob_listener: unavailable` | `NO_OOB_LISTENER` | `CMDI` `XXE` `SSRF` `DESERIAL` `SQLI_BLIND` `MAIL_HEADER_INJECT` |
| `race_testing: human_only` | `TOOLCHAIN_UNSUPPORTED` | `RACE` |
| `byte_exact_send` not `yes` | `TOOLCHAIN_UNSUPPORTED` | `SMUGGLING` |
| `websocket_send: no` | `TOOLCHAIN_UNSUPPORTED` | `WS_AUTHZ` (not `WS_ORIGIN`) |
| `browser_driving: no` | `TOOLCHAIN_UNSUPPORTED` | `DOM_XSS` |
| program forbids DoS | `OUT_OF_PROGRAM_SCOPE` | `REGEX_DOS` `GRAPHQL_DOS` |
| no oracle entry for the class | `NO_ORACLE_DEFINED` | any class absent from `oracles-and-coverage.md` |
| source capture incomplete | `PRECONDITION_UNMET` | any class whose signal was response-derived |

A visible blocked record is a work queue. A missing record is invisible.

## Capture gate

`capture` is set by `analyze-traffic` and travels with every observation.
Read it from `graph/INDEX.md` before creating anything.

- Response-derived signal under `RESP_TRUNCATED` or `RESP_MISSING` ⇒
  `tc_status: UNKNOWN`, `blocked_reason: PRECONDITION_UNMET`, with
  `rationale` naming the re-capture action (a Burp XML/HAR export). The
  unblock is obtaining a complete capture, which is what
  `PRECONDITION_UNMET` means.
- `capture_inherited` = **the worst capture across all source
  observations**, ranked `RESP_MISSING` < `RESP_TRUNCATED` <
  `REQ_TRUNCATED` < `FULL`. Computed, not judged.
- Any `report_only: true` record ⇒ **every** source observation must be
  `capture: FULL`. Header absence is not proven by a response whose header
  block was truncated away, and a `report_only` record reaches
  `stop-criteria` with no send and no oracle to catch it.

`bin/normalize_path.py --verify backlog/testcases.yaml --observations
graph/sightings.jsonl` enforces both and exits **14** on a contradiction.

======================= END INVARIANT ZONE =======================

## Step 0: preflight — fail closed

All paths are relative to the engagement root, the directory containing
`CLAUDE.md`. Set `ENGAGEMENT_ROOT` and `cd` there first; the bundled
scripts read that variable.

Every path argument is resolved through a candidate list before failing —
literal path, then `ENGAGEMENT_ROOT`, then the script's own directory,
then the skills root — so these commands work from the engagement root
even though the reference files live in the skills tree. References are
never copied into the engagement folder: two divergent copies of the
closed enum means two key vocabularies, and dedup dies silently.

```bash
bash ../analyze-traffic/bin/preflight.sh   # or bin/preflight.sh
bin/normalize_path.py --self-test          # must print self-test: PASS
bin/normalize_path.py --verify backlog/testcases.yaml \
                        --observations graph/sightings.jsonl
bin/normalize_path.py --check-refs references/vuln-class-mapping.md
bin/normalize_path.py --check-oracles \
      references/vuln-class-mapping.md \
      ../stop-criteria/references/oracles-and-coverage.md
bin/normalize_path.py --check-vocab \
      references/vuln-class-mapping.md SKILL.md \
      ../stop-criteria/SKILL.md ../run-testcase/SKILL.md \
      ../analyze-traffic/SKILL.md \
      ../analyze-traffic/references/signal-classes.md \
      ../stop-criteria/references/oracles-and-coverage.md \
      ../init-engagement/assets/CLAUDE.md.template \
      --skills-root ..
```

Only exit 0 on `--verify` permits you to proceed. Codes: **1** self-test
failure · **3** marker missing, enum declared twice, or a file
unparseable · **4** token not in the enum · **5** stored keys drifted or
`normalize_version` mismatch · **6** the verifier could not verify
everything (unparsed records, zero checked when record keys are present,
legacy hostless keys, unresolvable observation refs) — **this is not
clean**; a guard that reports success having checked nothing is worse
than no guard · **7** Ref denied (master-only, above range, malformed,
wildcard, ambiguous) · **8** Ref well-formed but not one of the 97, or
unversioned · **9** enum and oracle file disagree · **10** reason token
out of enum, unowned field assignment, broken join, or bad Feeds token ·
**11** a bare `UNKNOWN / <token>` · **14** a record contradicts its
source observations · **20** path normalization failed.

Legacy flag forms (`--key`, `--verify`, `--check-refs`, `--selftest`, …)
are translated, so older command lines still work.

Then, in order:

1. **Engagement exists.** `CLAUDE.md`, `scope.txt`, `scope_exclude.txt`,
   `graph/INDEX.md`, `graph/sightings.jsonl`, `backlog/testcases.yaml`,
   `bin/normalize_path.py`, `references/vuln-class-mapping.md`,
   `references/pipeline-contract.md`. If any is missing, stop and say:
   run `init-engagement` first. Do not create them here. A missing
   backlog makes every dedup check pass trivially, which defeats the
   entire skill. There is no `.next_id` and no `next_id.sh` — ids are
   derived.
2. **Read `CLAUDE.md`** — scope and matching rule, capabilities, field
   ownership, safety policy. `CLAUDE.md` section 6 is the single source
   of truth for field ownership; the contract's table is a convenience
   copy and `CLAUDE.md` wins if they disagree. Read it **before every
   write to `backlog/`** — not "after compaction", which you cannot
   reliably detect.
3. **Read `graph/INDEX.md`** for the fact list, then read only the
   `graph/observations.md` records you need. Both are **generated
   views** produced by analyze-traffic's `render_index.py`; never
   hand-edit them. INDEX columns are
   `obs_id | schema | class | host | endpoint | status | capture | pii | stale | obs_key`
   — `capture` and `stale` are inputs to the capture gate, not
   decoration. **Skip any row with `stale:true`** and say why in the
   report: its evidence no longer resolves, so a test case built on it
   would assert proof that does not exist. Do not load the whole
   observations file.
4. **Read `backlog/wanted-facts.md`** if `stop-criteria` wrote one.
   Hunting is hypothesis-driven; a second targeted extraction pass is
   where recall lost to checklist-driven passive analysis comes back. You
   read it; you do not own it. If it names facts that do not exist yet,
   hand back to `analyze-traffic` rather than inventing an endpoint.
5. **Note the schema versions of what you read.** Test-case records may
   carry `schema_version` **3 or 4**; this skill writes 4. Observation
   records carry their own independent counter, which currently reads 3 —
   the two are unrelated and must never be compared. Support the current
   version and one back, no further: "apply each record's own version
   rules" means implementing N vocabularies at read time, and that tax is
   how a format ends up with no canonical form. Migrate older records in
   one logged pass, never record-by-record during a normal run. If
   `--verify` reports `[legacy hostless key]`, those are v1 records and
   they need that migration before dedup can be trusted.

### The oracle check is not optional

This is the one check whose non-zero exit does **not** halt the run:

- **Exit 0** — coverage complete; no class needs `NO_ORACLE_DEFINED`.
- **Exit 9** — the enum and the oracle file disagree, in either
  direction. Only the first of these is yours to act on:
  - **MISSING** — an enum class with no oracle entry. Proceed, creating
    each with `tc_status: UNKNOWN` and
    `blocked_reason: NO_ORACLE_DEFINED`.
  - **ORPHAN** — an oracle heading matching no enum token. **Create
    nothing.** Rename the heading to its enum token; it is a two-place
    edit (heading and quick-reference row).
  - **STUB** — a heading present with no usable `**Oracle**` or
    `**Vector families**` line. **Create nothing.** Write the entry.

  If MISSING is 0 and the exit is still 9, there is nothing to create. Do
  not invent a record to justify the exit code.
- **Exit 3** — the oracle file could not be parsed at all. Stop; that is
  a broken file, not an incomplete one.

Use the tool, not `grep "^### <CLASS>"` — combined headings like
`### BOLA / BOLA_TENANT` make the grep report 0 for `BOLA_TENANT` while
the entry exists. One rule, one implementation.

Drain the queue in **tier order**, not alphabetically — tiers 1 and 2 are
where sends go. Do not read a high tier as evidence a class is runnable:
the tier says what to test first, the oracle entry says whether it can be
settled at all. Get the queue size and member names from
`--check-oracles`; do not carry the number in prose.

This check exists because the gap it detects is worse than an unmodelled
class. A class with no oracle still gets a tier, still looks
ready-to-run, and `run-testcase` will happily send for it — but with
nothing defined that can fire, the outcome is `oracle_fired: false`,
which `stop-criteria` closes as `UNVERIFIED / tested, not vulnerable`
with a populated `vectors_sent` list behind it. That is exactly the
confident false negative `PENDING_CLASS` exists to prevent, except it
wears a real class name and carries full evidence, so nothing downstream
flags it. `PENDING_CLASS` at least announces itself.

## Engagement files

```
/engagement/
  CLAUDE.md                     # READ, before every write to backlog/
  scope.txt, scope_exclude.txt  # READ — exclusion wins
  references/pipeline-contract.md      # READ — the join; wins over this file
  references/vuln-class-mapping.md     # READ — Step 1, once per session
  graph/INDEX.md                # READ (generated) — facts incl. capture, stale
  graph/observations.md         # READ selectively (generated)
  graph/sightings.jsonl         # READ — sighting-level detail; input to --verify
  backlog/testcases.yaml        # APPEND ONLY — output, never edited in place
  backlog/links.jsonl           # APPEND — extra observation→test-case links
  backlog/wanted-facts.md       # READ — written by stop-criteria
  bin/normalize_path.py         # RUN — dedup_key, tc_id, enum, refs, oracles,
                                #       vocab, verify
  log/activity.jsonl            # APPEND — one line per action
```

`graph/repros/` is written by analyze-traffic and staged by its own
commit rule. This skill never writes or stages it — which is why repros
live under `graph/` rather than `backlog/`.

### log/activity.jsonl

Append one line per action. Fields: `ts`, `skill`, `action`, plus
whichever of `tc_refs`, `obs_refs`, `dedup_key`, `blocked_reason` apply.
Actions used here: `dedup_skip`, `testcase_append`, `link_append`,
`drift_detected`, `blocked_at_creation`, `stop_work`.

```json
{"ts":"2026-09-22T14:03Z","skill":"generate-testcases","action":"dedup_skip","dedup_key":"api.example.com:BOLA:GET:/api/order/{id}:id","tc_refs":["TC-a1b2c3d4"],"obs_refs":["OBS-12dcac64"]}
{"ts":"2026-09-22T14:03Z","skill":"generate-testcases","action":"testcase_append","tc_refs":["TC-9f0e7712"],"obs_refs":["OBS-8fe8c2e9"],"dedup_key":"api.example.com:BOPLA:PATCH:/api/user/me:role"}
{"ts":"2026-09-22T14:04Z","skill":"generate-testcases","action":"blocked_at_creation","tc_refs":["TC-4c1d0a88"],"blocked_reason":"PRECONDITION_UNMET","capture":"RESP_TRUNCATED"}
```

## Step 1: observation → hypothesis

A hypothesis is a falsifiable statement about the application, phrased so
that one test can settle it. Compare:

- Weak: "This endpoint might have IDOR."
- Strong: "`id` in `GET /api/order/{id}` is not authorization-checked
  against the session owner, so user A can read user B's order."

The strong version names the parameter, the mechanism and the impact,
which means the test procedure and the success oracle both fall out of it
automatically.

Rules:

- Every hypothesis cites exactly one primary `observation_ref`. If you
  cannot point at an observation, you are guessing — go back to
  `analyze-traffic`, or record it `UNKNOWN` with a note saying it is
  speculative.
- One hypothesis per test case. "Check authz and injection on this
  parameter" is two records.
- Do not invent endpoints or parameters that appear in no observation. If
  an endpoint came from a schema document and was never seen in traffic,
  say so in `rationale` and make confirming its existence a precondition.
- **Multi-step hypotheses are allowed and often necessary.** A BOPLA
  write-then-read, a coupon reuse, a password-reset abuse cannot be
  settled by one request. Use `steps:`. Forcing them into a single
  request is what makes flow bugs invisible.
- Check `capture` and `stale` on the source observation before building
  anything from it.

Read `references/vuln-class-mapping.md` **once per session**. It carries
the per-class table (signal, hypothesis template, version-pinned Ref,
band, dedup parameter convention, preconditions, default safety class),
the 17-rule disambiguation order, and the WSTG version-pin policy. It is
far too large to re-read per batch; read a single class section on demand
when a batch contains something you cannot classify.

### When no class fits: PENDING_CLASS, never the nearest fit

The enum is closed so dedup works, not because it is complete. If an
observation implies a testable hypothesis and no token fits, create the
record with `vuln_class: PENDING_CLASS`, `tc_status: UNKNOWN`,
`blocked_reason: CLASS_NOT_MODELLED`, the hypothesis written out in full
plain English, and a dedup parameter carrying a slug that names the
hypothesis (`source_url.grpc_framing`). The class field no longer
differentiates anything there, so the slug is what keeps two genuinely
different unmodelled hypotheses on one parameter from colliding — and the
second being deduped away, losing precisely the finding the escape hatch
exists to preserve.

**Never map an observation to the nearest-fitting token.** A NoSQL
injection labelled `SQLI` gets the SQL vector families sent, all return
baseline, and the case closes `UNVERIFIED / tested, not vulnerable` with
a clean vector list behind it — a confident false negative the next
session will trust. An OAuth `redirect_uri` bug labelled `OPEN_REDIRECT`
understates the impact by two severity levels. If the fit is arguable,
use `PENDING_CLASS`. A visible gap is cheap; a false negative is not.

Some classes are in the enum because the signal is worth recording, not
because the send loop can reach a verdict — `RACE`, `SMUGGLING`,
`DOM_XSS`, `WS_AUTHZ`. Spell those tokens exactly; they are the only
forms in the enum. Generate them blocked, per the capability table.

## Step 2: build the key with the script

```bash
bin/normalize_path.py --key api.example.com BOLA GET /api/order/1001 id
```

The script validates `VULN_CLASS` against the fenced enum block and exits
4 on an unknown token, suggesting near matches. A typo like `BOLA_TENENT`
would otherwise produce a well-formed key that can never dedup against
anything. On exit 4, either you mistyped or the class genuinely is not
modelled — in which case use `PENDING_CLASS`, never the nearest-looking
token. The mapping file stays the single source of truth; the script
reads it rather than carrying its own copy.

It prints the derived `TC-` id alongside the key, so the id cannot drift
from the key it came from.

## Step 3: dedup, then append

Batch-wide, in order:

1. Build the `dedup_key` for **every** candidate in the batch.
2. Compare all of them against the keys already in
   `backlog/testcases.yaml`, **and against each other** — two
   observations in one batch can produce the same key.
3. Append the survivors.

```bash
grep -o 'dedup_key: "[^"]*"' backlog/testcases.yaml \
  | cut -d'"' -f2 | sort -u > /tmp/keys.txt
```

Because ids are derived from the key, there is no allocation step and no
ordering constraint between dedup and id assignment. That is a change
from the counter-based design, which had to dedup first or burn ids on
records it would never write, leaving gaps that looked like deleted
evidence.

### When the key already exists

**Do not append, and do not edit the existing record.** Report it and log
a `dedup_skip`:

```
SKIPPED (dup): api.example.com:BOLA:GET:/api/order/{id}:id
               -> existing TC-a1b2c3d4
```

If the new observation is additional evidence for the same hypothesis,
record the link in the append-only relation file:

```bash
echo '{"ts":"2026-09-22T14:03Z","tc":"TC-a1b2c3d4","obs":"OBS-12dcac64","note":"same key from a second endpoint instance"}' >> backlog/links.jsonl
```

Why not just add to the record's `observation_refs`: editing a list
inside the record **is** a rewrite of that record. `links.jsonl` is
append-only and needs no lock. Read rule: a test case's full observation
set is its own `observation_refs` plus every `links.jsonl` line naming it.

## Step 4: append the record

```yaml
- id: TC-a1b2c3d4                 # derived: TC-<sha256(dedup_key)[:8]>
  schema_version: 4
  normalize_version: 3
  created: 2026-09-22T14:03Z
  observation_refs: [OBS-12dcac64]  # extra links go to backlog/links.jsonl
  hypothesis: "id in GET /api/order/{id} is not authz-checked against the session owner"
  vuln_class: BOLA                 # closed enum, validated by the script
  wstg_ref: WSTG-v42-ATHZ-04       # version-pinned, or null with a note
  api_ref: API1:2023               # or null
  host: api.example.com            # MANDATORY — scope check runs here
  hosts: [api.example.com]         # every host any step touches; ALL checked
  endpoint: GET /api/order/{id}
  steps: null                      # or an ordered list; see below
  rationale: "sequential numeric object ref returned to low-priv session A (OBS-12dcac64)"
  precondition: "identity A and identity B both have live sessions; an order ID owned by B"
  identities_required: [A, B]
  safety_class: READ_ONLY
  tier: 1
  priority: HIGH                   # derived from tier
  report_only: false               # true requires capture FULL on every source
  capture_inherited: FULL          # worst capture across all sources
  tc_status: UNVERIFIED            # UNVERIFIED | UNKNOWN. NEVER VERIFIED.
  blocked_reason: null
  dedup_key: "api.example.com:BOLA:GET:/api/order/{id}:id"

  # --- owned by run-testcase; initialized empty, never written here ---
  oracle_fired: null
  reproduced: null
  vectors_sent: []
  evidence_refs: []
  denial_source: null              # app | waf | unknown
  sends_used: 0
  tested: null

  # --- owned by stop-criteria; initialized empty, never written here ---
  result: null
  stop_reason: null
  severity: null
  closed: null
```

For a multi-step test case, `steps` is an ordered list and the
single-mutation rule applies **per step**, not per test case:

```yaml
  hosts: [auth.example.com, api.example.com]   # both scope-checked
  steps:
    - n: 1
      host: auth.example.com          # MANDATORY per step
      request: "POST /oauth/token  {code}"
      mutation: none
      expect: "200 with an access token"
    - n: 2
      host: api.example.com
      request: "PATCH /api/user/me  {displayName: 'x', role: 'admin'}"
      mutation: "inject unlisted property `role`"
      expect: "200 or 400; note which"
    - n: 3
      host: api.example.com
      request: "GET /api/user/me"
      mutation: none
      expect: "oracle: does role read back as admin?"
```

### Field discipline

- **`host` is mandatory.** `run-testcase` checks the literal host of the
  request against `scope.txt`. A record without one cannot be
  scope-checked and must not be created.
- **`hosts` is the union of step hosts** and every entry is
  scope-checked, plus every step's own `host`.
- **`tc_status` never starts at `VERIFIED`.** `UNVERIFIED` for anything
  with a real observation behind it; `UNKNOWN` plus a `blocked_reason`
  for anything speculative or blocked. `VERIFIED` is written only by
  `stop-criteria`, only after `run-testcase` records a fired oracle, a
  reproduction and an evidence hash. **This is the load-bearing
  anti-hallucination control in the whole system.**
- **Do not write the `run-testcase` or `stop-criteria` fields.** Two
  writers on one field produces records whose meaning depends on which
  skill touched them last, which corrupts the engagement-level coverage
  report.
- **`precondition` and `identities_required`** — what must be true before
  the test is meaningful. A missing precondition is the most common cause
  of a false negative: an "unexploitable" result that was really an
  expired session, a wrong content type, or a consumed single-use token.
- **`capture_inherited`** — worst capture across all source observations.
  Computed, and cross-checked by `--verify --observations`.
- **`wstg_ref`** — a version-pinned `WSTG-v42-<CATEGORY>-<NUMBER>` copied
  verbatim from the mapping file, or `null` with a note in `rationale`.
  Do not construct one. **Never a wildcard**: `WSTG-ATHN-*` cannot be
  looked up, cannot be reported, and implies a mapping that does not
  exist — worse than `null`. A substantial minority of classes correctly
  have `null` under the v4.2 pin because the matching test exists only on
  master; filling those in is a regression, not an improvement.
  `--check-refs` prints the current `null` list with names; do not carry
  that count in prose.
- **`report_only: true`** only for a class settled by an observation with
  no send, and only when every source observation is `capture: FULL`.
  `HEADER_MISSING` and `COOKIE_SCOPE` are the two cases; both are pure
  response-header reads. `run-testcase` skips these and `stop-criteria`
  closes them from the observation, so `vectors_sent` is legitimately
  empty and that is not a coverage gap. Generate them so they appear in
  coverage; spend no sends on them. `run-testcase` skips these and
  `stop-criteria` closes them from the observation. Generate them so they
  appear in coverage; spend no sends on them. Tier 6.
- **`schema_version` is 4** for records created by this version. v3 is
  read directly; anything older must be migrated in one logged pass
  before this skill runs against it. `normalize_version` is stamped from
  the script and matters more than `schema_version`: changing the
  normalizer silently changes every future key and breaks dedup against
  all prior records with no way to detect it.

Append only. Never rewrite or reorder existing records. Then commit with
explicit paths:

```bash
git add backlog log
git commit -m "generate-testcases: +9 (4 blocked at creation), 3 deduped"
```

`graph/` is deliberately absent — analyze-traffic owns it and this skill
only reads it. Stage only what you wrote. Never `git add -A`: it sweeps
in untracked raw traffic the moment a gitignore rule is imperfect.

## Step 5: assign a tier, then derive priority

Store `tier`, not just a label. Seven tiers cannot be expressed in three
priority values, and the report claims a total order that a three-value
field cannot produce.

**Tier 1 — Authorization.** `BOLA`, `BOLA_TENANT`, `BFLA`, `BOPLA`, `AUTHZ_VERTICAL`, `METHOD_OVERRIDE`, `GRAPHQL_FIELD_AUTHZ`, `API_VERSION_DRIFT`, `WS_AUTHZ`. `METHOD_OVERRIDE` sits here rather than in boundary/config because the payoff is reaching a forbidden function, same as `BFLA`. BOLA is API1 on the OWASP API Security Top 10 2023, and third-party analysis puts the reason plainly: scanners miss BOLA and IDOR because authorization is a fact about your data model rather than something visible in the HTTP exchange (stingrai.io; salt.security ranks it first and hardest to catch automatically). That gap is exactly where agent effort pays.

**Tier 2 — Authentication and session.** `JWT_ALG`, `JWT_CLAIM`, `SAML_SIG`, `OAUTH_REDIRECT`, `OAUTH_STATE`, `OAUTH_CODE_REUSE`, `MFA_BYPASS`, `RESET_FLOW`, `TOKEN_REUSE`, `SESSION_FIXATION`, `LOGOUT_INEFFECTIVE`, `CSRF`.

**Tier 3 — Business logic on money, quota, or entitlement.** `BUSL_PRICE`, `BUSL_FLOW`, `BUSL_QUANTITY`, `RACE`, `RATE_LIMIT` (API6:2023, API4:2023).

**Tier 4 — Boundary and config with a concrete exploitation path.** `CORS_MISCONFIG` (all three conditions present), `CACHE_POISON`, `CACHE_DECEPTION`, `HOST_HEADER`, `SMUGGLING`, `SECRET_LEAK`, `SUBDOMAIN_TAKEOVER`, `COOKIE_SCOPE` with a named sibling-subdomain path.

**Tier 5 — Injection where the parameter provably reflects or provably reaches an interpreter.** `SQLI`, `SQLI_BLIND`, `NOSQLI`, `LDAPI`, `XPATHI`, `SSTI`, `SSI`, `CMDI`, `XXE`, `SSRF`, `DESERIAL`, `PATH_TRAVERSAL`, `UPLOAD`, `ARCHIVE_EXTRACT`, `XSS`, `XSS_STORED`, `DOM_XSS`, `PROTOTYPE_POLLUTION`, `PARAM_POLLUTION`, `CRLF`, `CSV_INJECTION`, `MAIL_HEADER_INJECT`.

**Tier 6 — Everything else.** `OPEN_REDIRECT`, `INFO_LEAK`, `CLICKJACKING`, `WS_ORIGIN`, `GRAPHQL_INTROSPECT`, `GRAPHQL_BATCH`, `USER_ENUM`, `AUTHN_POLICY`, `HEADER_MISSING`.

**Tier 7 — Do not run without written permission.** `REGEX_DOS`, `GRAPHQL_DOS`. Denial-of-service tests. Default to `blocked_reason: OUT_OF_PROGRAM_SCOPE`.

Each tier list above is **one line on purpose**: `--check-oracles` parses
one line per tier to group MISSING classes, so a wrapped list silently
drops its overflow and those classes report as "untiered".

Derive the label from the tier, so it is not a second judgment:

```
tier 1-2 -> HIGH     tier 3-5 -> MEDIUM     tier 6-7 -> LOW
```

Within a tier, order by `report_only: false` before `true`, then
`READ_ONLY` before `STATE_CHANGING` before `DESTRUCTIVE`. Read-only tests
build a false-positive baseline safely before anything touches state.
Every `tc_status: UNKNOWN` record sorts below all runnable records
regardless of tier, with what would unblock each listed. The ordering
`run-testcase` consumes is therefore fully determined:
`(blocked?, tier, report_only, safety_class, created)`.

`created`, not the id — a derived id is a hash and carries no sequence.

## Step 6: report

```
Preflight:   self-test PASS · verify 12 records, 0 drifted,
             0 unparsed, capture consistent · check-refs exit 0
             check-oracles exit 0 · check-vocab exit 0
Read:        14 facts (via INDEX, 2 skipped stale), 12 existing records
             wanted-facts.md (stop-criteria): 3 requests, 1
             unsatisfiable -> handed back to analyze-traffic
Generated:   9 new test cases (5 runnable, 4 blocked at creation)
Skipped dup: 3
  api.example.com:BOLA:GET:/api/order/{id}:id -> TC-a1b2c3d4
    (link -> links.jsonl)
Hosts:       api.example.com 7, app.example.com 2,
             auth.example.com 1 (step host) — all in scope
             scope_exclude hits: 0
By class:    BOLA 4, BFLA 1, BOPLA 1, JWT_ALG 1, BUSL_FLOW 1,
             HEADER_MISSING 1
Tiers:       T1 6, T2 1, T3 1, T6 1 (HEADER_MISSING, report_only)
Safety:      6 READ_ONLY, 2 STATE_CHANGING, 1 DESTRUCTIVE
             (approval per send)
Capture:     8 FULL, 1 RESP_TRUNCATED -> TC-4c1d0a88 blocked
             PRECONDITION_UNMET (re-capture from Burp XML export)
Blocked:     TC-4c1d0a88 PRECONDITION_UNMET (incomplete capture)
             TC-77b1e002 TOOLCHAIN_UNSUPPORTED (race — run-testcase
                          stages a Repeater group; human triggers)
             TC-c0ffee11 CLASS_NOT_MODELLED (PENDING_CLASS —
                          gRPC-web framing)
             TC-5a5a5a5a NO_ORACLE_DEFINED (drain in tier order)
Run order:   TC-9f0e7712, TC-a1b2c3d4, TC-3d4e5f60
             (blocked?, tier, report_only, safety, created)
Unblock:     obtain a second tenant account -> unblocks 4 BOLA_TENANT
             Burp XML export of api.example.com -> unblocks 1
```

Then hand off: "Ready for `run-testcase`, starting with TC-9f0e7712."

## What this skill must not do

- Send any HTTP request, open a Repeater tab, or populate Intruder.
- Write `tc_status: VERIFIED`, or write into `result`, `stop_reason`,
  `severity`, `closed`, `oracle_fired`, `reproduced`, `vectors_sent`,
  `evidence_refs`, `denial_source`, `sends_used`, or `tested`.
- Normalize a path by judgment instead of running
  `bin/normalize_path.py`.
- Allocate, invent or reuse a `TC-` id. It is derived from `dedup_key`.
- Invent a `vuln_class` token not in
  `references/vuln-class-mapping.md`.
- Map an observation to the nearest-fitting token when no token actually
  fits. Use `PENDING_CLASS`.
- Create a record without a `host`, or for any host in `hosts` or any
  step's `host` that fails the scope rule.
- Set `report_only: true` unless every source observation is
  `capture: FULL`.
- Mark an out-of-band, race, WebSocket-frame, smuggling or DOM class as
  ready-to-run when `CLAUDE.md` capabilities say the toolchain cannot
  reach a verdict.
- Create a runnable record for a class with no oracle entry.
- Edit an existing record, including its `observation_refs` list.
- Bulk-generate to look productive.
- Carry a derived count in prose.
- `git add -A`, or stage `graph/`.

## Reference files

- `references/pipeline-contract.md` (engagement root) — the join: key
  grammars, field ownership, capture propagation, capability constants,
  reason vocabularies, provenance. Read at Step 0. Wins over this file.
- `references/invariants.md` — the invariant zone in full. Read at Step 0
  if this skill's body has been evicted; five skills against one
  25,000-token re-attachment budget means eviction is normal, not
  exceptional.
- `references/vuln-class-mapping.md` — per class: signal, hypothesis
  template, version-pinned methodology ref, band, dedup parameter
  convention, preconditions, default safety class; plus the 17-rule
  disambiguation order for overlapping classes and the WSTG version-pin
  policy. Read **once per session**, single class on demand. It is also
  the machine-readable enum source that `--key` validates against, so the
  fenced block under the line-start heading "The closed enum" must stay
  parseable.
- `bin/normalize_path.py` — builds both key grammars under one
  `NORMALIZE_VERSION`, enforces the enum, validates Refs, joins the
  oracle file, checks the reason vocabularies and Feeds lists, and
  verifies stored keys for drift and capture consistency. Bundled in
  `init-engagement/assets/` and copied to `/engagement/bin/`. If absent,
  stop: a hand-built key is a broken key.
