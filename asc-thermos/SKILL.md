---
name: asc-thermos
description: Launch a security and correctness review plus a code quality review in parallel, then synthesize the findings. Use for Thermos-style branch audits and deep review requests that need both risk and maintainability coverage.
---

# Asc Thermos

Use this when the user wants the branch reviewed from two angles at once.
One pass looks for correctness and security risks.
The other looks for maintainability and structural debt.

## Workflow

### 1. Define the scope

Figure out what changed.

- current branch
- PR or diff range
- changed files
- any linked context the reviewers need

### 2. Gather the review payload

Collect the diff and the smallest useful file excerpts.
Give both reviewers the same scoped context.
Do not pad it.

### 3. Run both reviews in parallel

Launch:

- `asc-thermo-nuclear-review`
- `asc-thermo-nuclear-code-quality-review`

Both should inspect the same change from different angles.
The point is overlap plus contrast.

### 4. Synthesize

Combine the results into one answer.

- put findings first
- deduplicate repeated issues
- weigh overlapping findings more heavily
- keep the summary short
- state any uncertainty plainly

### 5. Surface the verdict

Give the user:

- the highest-signal findings
- the overall risk level
- what still needs judgment if anything

## Design Rule

Do not collapse the two reviews into one vague pass.
The value is in running separate lenses and then reconciling them.
