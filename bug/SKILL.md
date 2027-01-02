---
name: bug
description: Diagnose and fix bugs in the current repository using an evidence-driven workflow. Select Quick, Standard, or Full based on diagnostic uncertainty and risk; verify the correction and review for regressions. Use only when the user explicitly asks for the bug workflow (for example `/bug <symptom>`), not for every error message or failing test.
license: MIT
---

# Bug Diagnosis and Fix

This skill defines the workflow, not the project's rules. Follow applicable agent instruction files (`AGENTS.md`, `CLAUDE.md`, or equivalent), project documentation, and specialized skills. Project-specific rules take precedence over this generic workflow unless they conflict with higher-priority instructions.

A bug report describes a symptom, not necessarily its cause. Do not mistake a plausible explanation for a confirmed root cause or a disappearing symptom for a verified fix.

## 1. Select a workflow

Classify the bug by diagnostic uncertainty and potential impact, not by the number of lines or files involved.

- **Quick:** The defect and its cause are directly evident, the correction is localized, and the risk is low.
- **Standard:** The cause requires investigation, multiple explanations are plausible, or the correction affects related components without substantial systemic risk.
- **Full:** The bug involves significant data corruption or loss, tenant isolation, authentication or authorization, critical business flows, financial cost, intermittent or timing-dependent behavior, multiple processes, production-only failures, or other substantial security, reliability, or operational risks.

A small code change can still require Full. When uncertain, choose Standard. Escalate whenever new evidence reveals greater uncertainty or impact.

## 2. Load only the selected workflow

- **Quick:** Read [references/quick.md](references/quick.md).
- **Standard:** Read [references/standard.md](references/standard.md).
- **Full:** Read [references/full.md](references/full.md).

Do not load all three references by default. If escalation becomes necessary, load the new workflow and carry forward the investigation findings rather than restarting.

## 3. Universal requirements

- Investigate before editing. Follow evidence rather than guessing from the file tree or error location.
- Keep observations, hypotheses, and confirmed root causes distinct. The depth of the evidence ledger should match the selected workflow.
- Reproduce the issue when practical and safe. Failure to reproduce does not establish that it is fixed.
- Never claim verification unless the relevant checks actually ran.
- Preserve unrelated user changes. Inspect the working tree before editing.
- Add or update regression tests when appropriate. If relevant coverage is missing and cannot reasonably be added, explain the limitation and remaining risk.
- Follow repository conventions and use specialized skills when they materially help.
- Do not perform destructive operations, production data repairs, or scope-expanding changes without appropriate authorization.
- Do not commit, push, or open a PR unless explicitly requested.

## 4. Report the outcome

Keep the report proportional to the task. Cover the cause and evidence, the correction, verification performed, review findings, and remaining risks. If the root cause remains unconfirmed, state that clearly rather than presenting a hypothesis as fact.
