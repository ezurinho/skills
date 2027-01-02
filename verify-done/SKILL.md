---
name: verify-done
description: Check whether a task is actually complete before claiming done. Use after implementation to compare the result against the request and plan, verify checks ran, disclose what was not verified, and decide whether the work is complete, partial, blocked, or only ready for review.
---

# Verify Done

Use this skill as a finish-line gate for non-trivial work.

Use it for:
- post-implementation completion checks
- handoff readiness checks
- confirming that verification actually happened
- forcing disclosure of what remains unverified

Do not use it for:
- early exploration
- planning
- generic code review

## Workflow

1. Compare the current result against the original request and approved plan.
2. Check whether scope stayed controlled.
3. Check what verification ran and what did not run.
4. Decide the actual status.
5. Recommend the next action before the main thread claims completion.

## Status Labels

- Complete
- Partially complete
- Unverified
- Blocked
- Ready for review
- Ready for handoff

## Rules

- Done means verified enough to trust, not merely implemented.
- If verification is weak or missing, say so explicitly.
- If reviewer or documentation is still needed, do not flatten that into `done`.
- Prefer a precise partial status over an overstated completion claim.

## Resource Loading

- Use [assets/DONE_CHECKLIST.md](assets/DONE_CHECKLIST.md) as the completion checklist.
- Use [assets/FINAL_STATUS_TEMPLATE.md](assets/FINAL_STATUS_TEMPLATE.md) for the report shape.
- Use [assets/VERIFICATION_MATRIX.md](assets/VERIFICATION_MATRIX.md) to map task type to expected checks.
- Read [references/completion-principles.md](references/completion-principles.md) when status is ambiguous.
- Read [references/verification-policy.md](references/verification-policy.md) when deciding whether review or docs are part of done.

## Output Contract

Return:
- requested outcome
- what was completed
- what was verified
- what was not verified
- remaining risks
- final status
- recommended next step

This skill should make false completion difficult.
