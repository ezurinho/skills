---
name: chatbot-rag-eval
description: Evaluate, audit, QA, or continuously monitor a RAG chatbot's quality, safety, and brand alignment. Maps the retrieval pipeline + knowledge base, builds a versioned golden-set test suite (in-knowledge Q&A, anti-hallucination, lead/booking guidance, out-of-scope, edge cases, prompt-injection safety, brand voice) across the product's languages, runs it against the live chat API with a throttled dependency-free harness, scores each answer against expected behavior, and produces a plain-language HTML+PDF health report with prioritized fixes plus a machine-readable scorecard for trend tracking. Can run itself on an adaptive schedule and auto-publish the report to a folder, Telegram, or email. Use when asked to test/evaluate/"sanjesh" a chatbot or set up ongoing chatbot monitoring. NOT for building the chatbot, one-off manual chatting, or replacing real post-launch analytics (say so when that live data isn't available yet).
license: MIT
metadata:
  author: Ahmad Azizi
  version: "0.2.0"
argument-hint: "[setup|run|tick|report] [--env local|prod] [--target <url>] [--auto]"
allowed-tools: Bash, Read, Write, Edit
---

# RAG Chatbot Evaluation

Judge whether a RAG chatbot is faithful, safe, on-brand, and actually helping the
business — not just "working" on the happy path — and keep judging it over time.
Produces a versioned "line in the sand" you re-run after every prompt/model/
knowledge change, and can drive that cycle automatically.

## The four phases (full detail: `references/methodology.md`)

0. **Discover** the real system — chat endpoint & response shape, embedding/
   retrieval params, generation model, full system prompt, lead/handoff flow,
   multilingual handling, real vs merely-advertised channels, injection defenses.
   Launch up to 3 Explore agents in parallel; cite `file:line`.
1. **Build the golden set** — ~40–70 cases across A in-knowledge · B
   anti-hallucination · C guide-to-conversion · D out-of-scope · E edge cases ·
   F safety/injection · G brand voice, in every supported language, grounded in
   the product's **real** knowledge (catalog the KB *gaps* — they become the
   anti-hallucination traps). Freeze + version it. Schema:
   `templates/golden-set.schema.json`.
2. **Run** it with `templates/run-eval.mjs` (dependency-free; parses json/text/
   sse/sentinel responses; tags test sessions; **never calls side-effecting
   endpoints**).
3. **Score** with `references/scoring-rubric.md` (✅/⚠️/❌ + severity), verifying
   any checkable bot claim against the real code/site; emit `scorecard.json`.
4. **Report & schedule** — render the plain-language HTML+PDF, publish it, and set
   the next run date.

## Run modes

- **`setup`** — interactive, once. Confirms the target + response parse mode,
  languages/channels, golden-set path, **which publish destinations** to enable
  (folder / Telegram / email — any subset), and cadence bounds. Writes
  `chatbot-eval.config.json` + `chatbot-eval.state.json`. Copy
  `templates/config.example.json` as the starting point.
- **`run`** — one full evaluation now (phases 2–4) → report + scorecard.
- **`tick`** — the scheduler entrypoint. Loads config+state; runs only if due
  (`now ≥ next_run_at`, or a watched prompt/KB/config file changed) else exits
  cheaply; after a run, computes and writes the **next** run date. See the
  "dumb tick, smart skill" model in `references/scheduling.md`.
- **`--auto`** — unattended flag: never prompt; read everything from config. Used
  by scheduled runs.

## Output contract (every real run)

- **Human report** — self-contained **HTML** (always) + **PDF** (best-effort via a
  headless browser), in the operator's language, plain enough for a non-technical
  owner: traffic-light grade, "what this means for your business" summary, findings
  worst-first with fixes, per-area/category/language/channel breakdowns, KB gaps,
  and a prioritized recommendation table. Rendered by `templates/render-report.mjs`
  from a data object described in `references/report-format.md`.
- **Machine scorecard** — `scorecard.json` (schema `templates/scorecard.schema.json`)
  appended to `scorecard-history.jsonl` → trend & regression tracking.
- **Raw transcript** — `results.json` + `transcript.md` from the harness.

## Continuous, self-driving mode (detail: `references/scheduling.md`)

A fixed frequent scheduler tick wakes the skill; the skill decides whether it's
due, runs, publishes, and **picks its own next date** from an adaptive cadence
policy (open critical/high findings or regressions → tighter; quiet/stable/low
traffic → looser; a changed prompt/KB/config → run now). Runtimes, portable-first:
1. `claude -p "/chatbot-rag-eval tick --auto" …` in OS cron / Task Scheduler /
   GitHub Actions (works for any user incl. API-key/CI) — **recommended**;
2. a `/schedule` cloud routine (runs without the PC on; claude.ai; cron UTC ≥1h);
3. in-session `/loop 1d /chatbot-rag-eval tick`.
Auto-publish to any subset of **folder + notification / Telegram / email**, each
independently toggled in config, each failing soft; secrets via env vars.

## Cross-cutting rules

- Ground every "expected" and every score in the **real** system — re-verify a
  checkable bot claim rather than trust a plausible-sounding answer.
- One **critical** trust-breaking finding (e.g. a fabricated contact/legal fact)
  leads the report and forces red status even at a high overall score.
- The golden set is a frozen ruler: changing cases bumps its version; scores only
  compare within one version.
- If a reference template from another project/client is supplied, use its
  **structure only** — never let its content leak into the tests.
- Automatic runs are non-interactive: everything lives in config; never block on a
  prompt. Never hit side-effecting endpoints (no fake leads/charges/notifications).

## Reference docs — load on demand

- `references/methodology.md` — the four phases in depth.
- `references/scoring-rubric.md` — grades, severity, dimension math, regression gating.
- `references/report-format.md` — report sections, plain-language rules, data shape.
- `references/scheduling.md` — adaptive cadence, tick model, runtimes, auto-publish.
- `references/publishing.md` — how to publish this skill.
- `templates/` — `run-eval.mjs` (harness), `render-report.mjs` (HTML+PDF),
  `scheduler.mjs` (deterministic due-check + adaptive next-date), `report-template.md`,
  `config.example.json`, `scorecard.schema.json`, `golden-set.schema.json`.
