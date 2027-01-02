---
name: asc-thermo-nuclear-review
description: Perform a thorough security and correctness review of a checked-out branch. Use for Thermos-style audits that need bugs, breakages, security issues, feature leaks, and developer-experience regressions caught from the diff.
---

# Asc Thermo Nuclear Review

Use this for a hard-edged branch audit.
Focus on the changes, not the untouched code.

## Review Scope

Look for:

- bugs
- breaking changes
- security vulnerabilities
- feature leaks
- developer-experience regressions

## Review Method

### 1. Start from the diff

Read the changed files first.
Trace the behavior outward from those edits.

### 2. Check side effects

Ask what the change alters:

- inputs
- outputs
- contracts
- environment assumptions
- build or run behavior

### 3. Be specific

Only report issues you can support with evidence.
Name the file and explain the failure mode.

### 4. Respect intent

If the branch is intentionally removing or breaking something, do not report that as a defect unless the scope or impact looks larger than intended.

### 5. Prioritize the real risks

Lead with:

- correctness failures
- security issues
- broken developer workflows
- feature leakage

## Output Shape

Return:

- the issue
- why it matters
- the evidence
- the expected impact

Keep it rigorous.
Keep it focused on the diff.
