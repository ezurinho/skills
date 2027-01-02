---
name: eval-agents
description: Run structural-conformance evals against the harness's sdlc-* subagents using fixtures in evals/. Only invoke when the user explicitly runs /eval-agents, says "run the agent evals", "check agent output shape", or after editing a .claude/agents/*.md file (model, prompt, or tools change).
user-invocable: true
allowed-tools: Bash, Read, Glob, Write, Agent
---

# Eval Agents

Read-only-except-for-report inspection of the harness's `sdlc-*` agents: spawn each one with a fixed fixture, check the returned shape against its declared schema, write a scored report to `reports/eval-report.md`.

This is **structural conformance only** — no LLM judge, no quality scoring. It answers "did this agent's output stop matching its documented contract," not "is this output good." See `evals/README.md` for what it deliberately doesn't do.

## Principles in Play

**Agents declare victory too early.** A model or prompt edit to an agent file can silently break its output contract — nothing else in the harness would notice until a downstream skill's parse fails mid-task. This skill catches that before it ships.

**Observability inside the harness.** Produces external evidence (a real agent call, a real shape check) rather than a self-reported "should be fine" judgment — exactly the gap that motivated building this skill in the first place.

## Prerequisites

Reads: `evals/*.eval.yaml`, `evals/schemas/*.yaml`
Writes: `reports/eval-report.md` (creates `reports/` if absent)

**No ACTIVE_TASK.md phase gate.** Meta/diagnostic skill — runs independently of any active task, same exemption as `validate-harness`.

**Hard block:** If `evals/` does not exist or contains no `*.eval.yaml` files:
> "No eval fixtures found in evals/. Nothing to run — see evals/README.md to add one."

## Pattern

```
// 1. Glob evals/*.eval.yaml
// 2. For each eval file:
//    a. Read the fixture's `agent` and `fixture_prompt`
//    b. Read its `schema` file (evals/schemas/<agent>.schema.yaml)
//    c. Spawn the named agent for real:
//         Agent({ subagent_type: fixture.agent, prompt: fixture.fixture_prompt, description: "eval:" + fixture.agent })
//    d. Check the returned text against the schema:
//       - format: json    -> parse JSON, check required_fields present + typed + enums valid + caps respected
//       - format: markdown-table -> parse table, check required_columns present, row count <= caps.rows, enum columns valid
//       - format: text-sections / markdown-file -> check each required section header is present, caps respected
//    e. Record PASS if all checks hold, FAIL with the specific violated rule otherwise
// 3. Compute summary: N/total PASS
// 4. Write reports/eval-report.md
// 5. Print one summary line; do not print full agent outputs to the terminal
```

## Report Format

Write to `reports/eval-report.md` using this template:

```markdown
# Agent Eval Report

**Repository:** {{REPO_ROOT}}
**Evaluated on:** {{ISO_DATE}}
**Fixtures run:** {{TOTAL}}

| Agent | Result | Notes |
|-------|--------|-------|
| sdlc-adr-evidence-scanner | {{PASS\|FAIL}} | {{one-line reason if FAIL}} |
| sdlc-context-builder | {{PASS\|FAIL}} | |
| sdlc-coverage-analyzer | {{PASS\|FAIL}} | |
| sdlc-deferred-collector | {{PASS\|FAIL}} | |
| sdlc-intent-classifier | {{PASS\|FAIL}} | |
| sdlc-investigator | {{PASS\|FAIL}} | |
| sdlc-risk-scorer | {{PASS\|FAIL}} | |
| sdlc-secops | {{PASS\|FAIL}} | |
| sdlc-smoke-runner | {{PASS\|FAIL}} | |
| sdlc-tdd-writer | {{PASS\|FAIL}} | |

**Score:** {{PASS_COUNT}}/{{TOTAL}}

### Observation
- phase: utility/eval-agents
- done-signal: schema-conformance-checked
- done-criteria: every evals/*.eval.yaml fixture run against its live agent, shape checked against its schema
- pass-count: {{PASS_COUNT}}
- fail-count: {{FAIL_COUNT}}
- report-path: reports/eval-report.md
- verdict-source: external-evidence
```

After writing, print:
```
Agent evals complete. {{PASS_COUNT}}/{{TOTAL}} passed. Report at reports/eval-report.md.
```

## Observation Block

Written inside `reports/eval-report.md` (not `ACTIVE_TASK.md`) — same pattern as `validate-harness`. No `ACTIVE_TASK.md` writes.

## Trigger Points

- User runs `/eval-agents` explicitly
- User says "run the agent evals", "check agent output shape", "did that model change break anything"
- Recommended after any edit to `.claude/agents/*.md` (`harness-change-detect.sh` suggests this automatically)

## Checklist

- [ ] Hard-block if `evals/` is missing or empty
- [ ] Glob all `evals/*.eval.yaml`
- [ ] For each: spawn the real agent with the fixture prompt
- [ ] Check the returned output against its `evals/schemas/*.yaml` shape — record PASS/FAIL + reason
- [ ] Compute PASS_COUNT / total
- [ ] Create `reports/` if needed; write `reports/eval-report.md` (exact template)
- [ ] Print single summary line
- [ ] Do NOT modify any agent, skill, or schema file — read-only except the report

*Next: if any FAIL, fix the named agent's prompt/model and re-run `/eval-agents`. If all PASS, proceed with whatever agent-file change prompted the run.*
