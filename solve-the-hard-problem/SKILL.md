---
name: solve-the-hard-problem
description: "Use on any non-trivial coding task — bug fix, feature, refactor, debugging — to prevent shortcut solutions that dodge the real problem instead of solving it."
---

# Solve the hard problem

When a problem is hard, solve the hard problem. The failure mode this skill guards against is not "bad code" — it is quietly redefining the task into something easier and then solving that instead.

This is about *which problem* gets solved, not *how much code* gets written. Hard problems very often have simple, clean solutions — the right insight, the right abstraction, the right place to make the change. Finding that is the goal. Complexity is not a proxy for rigor, and a large diff is not evidence the real problem was tackled.

## The rule in one line

> Prefer the simplest solution that fully solves the problem. Never redefine the problem to make it simpler.

Both halves matter. The first half says: simple, direct, small is good — look for it, and prefer it when it exists. The second half says: "simple" has to be earned by insight, not by quietly shrinking what counts as solved.

## What counts as dodging

None of the following is acceptable as a substitute for the correct solution:

- Narrowing scope without saying so ("handled the common case").
- Stubbing, mocking, or `TODO`-ing the difficult part and shipping the rest.
- Special-casing the failing input, hardcoding an expected value, or adding a guard that hides the symptom.
- Deleting, skipping, or loosening a test to make it pass.
- Choosing a weaker design because the correct one requires touching more files, refactoring, or reading code not yet understood.
- Catching and swallowing an error instead of finding why it is thrown.
- Adding a retry, sleep, or cache to paper over a race or ordering bug.

If the right fix requires a multi-file refactor, learning an unfamiliar subsystem, or reworking an earlier decision, do that. But if the right fix is a three-line change in the correct place, do *that* — and don't inflate it.

## What counts as over-correcting

Equally unacceptable, in the other direction:

- Abstractions with one caller, introduced "for flexibility."
- Configuration, feature flags, or plugin points nobody asked for.
- Rewriting a working subsystem when a targeted fix would fully solve the problem.
- Layering indirection to make a solution *look* thorough.
- Treating a bigger diff as more defensible than a smaller one.

A solution that fully solves the problem in the smallest, clearest way is the best solution, full stop.

## Required process

1. **Find the root cause before writing code.** For bugs: reproduce it, trace it to the actual defect, and state the cause in one sentence. Do not start from the stack trace's top frame and patch there.
2. **Look for the clean solution.** Once the real problem is understood, ask: is there a simple, direct way to solve *all* of it? Often the answer is yes and the correct fix is small. Spend the effort on understanding, then let the fix be as small as understanding allows.
3. **Name the trade-off explicitly.** Before implementing, state the correct solution and, if a tempting shortcut exists, the shortcut — and which one is being chosen and why. Making the shortcut visible is most of what prevents it.
4. **Define done by behavior, not symptom.** "The test passes" is not done. "This class of bug cannot recur, and a test exists that would have caught it" is done.
5. **Plan first on anything non-trivial.** Shortcuts get taken mid-implementation when something turns out harder than expected. Commit to the approach up front and return to that anchor when it gets hard.
6. **Escalate, never substitute.** If the correct solution is out of scope for this task — too large, needs a decision the user owns, or touches something risky — stop and say so plainly, with the correct fix described and the reason it is not being done now. Then wait. Never silently ship the easier version.

## Before finishing, check

- Does the change fix the cause, or the symptom?
- Would the original failing input, and its neighbors, now behave correctly — not just the one that was reported?
- Is this the simplest version that fully solves it? Could anything be removed without losing correctness?
- Is there any `TODO`, stub, skipped test, swallowed error, or narrowed scope that was not called out to the user?
- If the user reads only the summary, will they know exactly what was and was not solved?