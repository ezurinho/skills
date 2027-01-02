---
name: verification-driven-coding
description: Select or monitor coding-agent work using independent candidate attempts, decomposed verification, and evidence-based ranking. Use when correctness confidence matters more than a single implementation attempt; not for routine one-path edits.
---

# Verification Driven Coding

Use verification as a separate activity from implementation. The aim is to identify the candidate most likely to satisfy the user's request, based on observable evidence, rather than to make a single response sound persuasive.

## When to use it

Use this skill when a coding task has meaningful uncertainty, several plausible approaches, a costly failure mode, or a long-running agent workflow. It is especially useful when an agent can sample or preserve multiple independent attempts.

Do not multiply attempts for a small, well-specified change that has decisive automated checks. Do not use parallel attempts for tasks with irreversible external effects unless the user has authorized those effects and the attempts are safely isolated.

## Establish what can be verified

Before creating or comparing candidates, turn the request into a short verification contract:

- Required behavior and constraints from the user's request.
- Observable acceptance evidence: relevant tests, commands, output, or artifact inspection.
- A small set of independent criteria. For coding tasks, start with specification compliance, observable output or behavior, and execution integrity (errors in tests, logs, or tool calls). Add security, performance, or compatibility only when the request makes them material.

Hard evidence outranks a model's judgment. A candidate that fails a decisive test or contradicts a stated requirement is not rescued by a high verifier score.

## Produce comparable candidates

When alternatives are warranted, create a bounded number of meaningfully different candidate trajectories. Keep each attempt isolated or otherwise recoverable, and preserve for each one:

- the final diff or artifact;
- the commands and their relevant output;
- any unresolved errors or assumptions.

Vary the approach, not merely the wording. Reuse the same task, constraints, environment, and validation contract so the comparison is fair. Stop generating candidates once there is a clearly supported winner or the agreed budget is exhausted.

## Verify independently

Assess evidence before conclusions. The verifier should receive the task, the verification contract, and the actual candidate trajectories or artifacts—not only their final summaries.

Evaluate each criterion separately before aggregating. For pairwise reviews, counterbalance the presentation order so a candidate is not systematically advantaged by appearing first. Ask the verifier to identify concrete supporting and contradicting evidence for both candidates.

Use additional independent reviews only for close decisions, high-impact work, or conflicting evidence. Repeating an identical prompt can reduce noise, but it does not correct a shared blind spot; vary reviewer context or focus when bias is suspected.

## Select, repair, or escalate

For a small candidate pool, compare the viable candidates directly and select the one with the strongest aggregate evidence. When the candidate pool is large or the verifier exposes score-token probabilities, read [the probabilistic ranking guide](references/probabilistic-ranking.md) before ranking it.

If no candidate meets the verification contract, identify the failing criterion, make a new attempt targeted at that failure, and verify it again. Do not silently merge incompatible candidates or choose the least-bad one as successful. When evidence remains inconclusive, report the uncertainty and ask for direction when the unresolved tradeoff is material.

## Optional progress monitoring

For a long-running task, score periodic trajectory prefixes against the same contract, adjusted to ask whether the work is still moving toward a verifiable end state. A flattening or declining signal, repeated errors, or a missed validation milestone is a warning to inspect the work—not authority to discard, pause, or roll back it automatically.

## Report the decision

State which candidate was selected, the decisive evidence, validation actually run, and any remaining uncertainty. Keep verifier scores in their proper role: they are comparative confidence signals, not proof of correctness.
