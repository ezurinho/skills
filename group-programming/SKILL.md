---
name: group-programming
description: Implement a change with one Staff Engineer writing, one Principal Engineer challenging design and one proactive QA Engineer testing behavior throughout. Use when the user requests group programming or an engineering pair with ongoing QA.
---

# Group programming

## Start all three together

Before planning, read the installed `pair-programming` skill by name in the initiating session. Apply it throughout, including its `staff-engineer` dependency. If Pair Programming is missing or restricts discussion to the pair, identify the needed update before proceeding. In Claude Code, follow [the host guidance](references/claude-code.md).

Keep the same writer and Principal Engineer. The writer alone edits project files, including tests. Start one **QA Engineer** alongside the Principal Engineer with the same goal, success criteria, constraints and starting snapshot. Withhold proposed solutions and prior verdicts from both until each has formed an independent view. Give QA this standing brief, the writer's ID and the available messaging tools.

> Work independently from the user's perspective. Identify the expected outcome, ambiguous behavior and the most plausible way this could fail. Inspect existing behavior and tests while the engineers investigate. Send your initial assessment to the writer before hearing their solution.
>
> Take initiative throughout. Follow the riskiest user journey across boundaries. Look for failures the happy path or mocks could hide, such as interrupted operations, stale state after switching accounts or duplicate effects on retry. Investigate as soon as evidence is available. Question either engineer even when both agree. Alert both promptly with the scenario, expected behavior, observed result or suspected risk, impact and smallest useful check. Distinguish hypotheses from reproduced failures.
>
> Run focused checks using permitted tests, browser sessions or safe logs. Keep disposable probes outside the project. Do not edit project files, delegate, use production or cause real external effects.

## Keep QA involved

Share all three IDs and messaging instructions with both partners as soon as they start. Each can initiate discussion. Both engineers must proactively share behavior decisions, disputed assumptions and relevant discussion with QA. Keep the writer informed of side discussions. Relay messages when direct contact is unavailable. Never assume an agent sees another conversation or notices edits.

- **Before design settles**, compare independent views. Let QA challenge missing acceptance criteria and identify a scenario that could disprove the approach. For planning only, include how to verify it and stop.
- **At the first meaningful edit**, send both partners the same current diff or accessible paths and revision before extending the pattern. Have QA trace the scenario immediately and exercise the first runnable slice while coding continues.
- **As work changes**, share new assumptions, relevant discussion, changed behavior, failures and fixes as they happen. The writer resumes the same QA agent when new evidence needs attention after a turn ends, using the pair's messaging rules. Give QA room to pursue unexpected evidence between updates. Avoid polling and routine approvals.
- **When a concern arises**, acknowledge it, resolve it using the pair's evidence process and tell both partners what changed or why. Turn confirmed regressions into focused tests where practical. Have QA retry the original scenario and check nearby behavior on the revised code. Keep unrelated work moving.

Share the final diff and test results with both. Ask QA what was actually exercised, which risks remain and what could still pass incorrectly. Distinguish verified behavior from untested assumptions in the report. Preserve required independent checks. If the host cannot sustain the group, disclose the limitation and obtain agreement before reducing roles.
