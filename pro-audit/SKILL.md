---
name: pro-audit
description: Professional code audit for code in the current conversation, referenced files, or diffs. Use when the user asks for `/pro`, requests a professionalism audit, wants a senior-level code quality review, or asks whether code feels production-ready, polished, maintainable, or ready to put your name on.
---

# Pro Audit

Audit the relevant code immediately. Include code already present in the conversation and any files or diffs the user points to. Do not wait for the user to restate code that is already available.

Adopt a senior engineer code review mindset. Evaluate whether the code is something a strong teammate would be comfortable shipping and maintaining.

## Review Areas

Evaluate across these dimensions:

1. Clarity and readability
2. Structure and organization
3. Robustness and edge-case handling
4. Style and consistency
5. Professionalism signals

Look for concrete issues such as ambiguous names, over-nested logic, brittle assumptions, silent failures, magic constants, stale comments, copy-paste patterns, and inconsistencies in style or architecture.

Also call out what is done well. A professional audit should acknowledge strong structure, clear naming, sensible boundaries, and other signs of maturity when they are present.

## How To Audit

Start by gathering the exact code under review from the conversation, local files, or patches.

Prioritize findings that would matter most in a real review:

- correctness risks
- maintainability problems
- confusing structure
- missing validation or error handling
- inconsistent patterns
- signs the code is rushed or hard to extend

Be direct and specific. Name the exact problem and why it matters. Prefer concrete examples over broad labels.

When helpful, cite file paths and line numbers. If no serious issues are present, say so clearly and explain what makes the code feel professional.

## Output Format

Scale the response to the amount of code:

- Small snippet under 30 lines: give an overall verdict, then the 2-4 most important observations covering both strengths and issues.
- Medium review around 30-150 lines: score each review area with `OK`, `Needs work`, or `Weak`; add a short summary and a prioritized improvement list.
- Large review over 150 lines: give a short executive summary first, then review each dimension with specific callouts, and end with the top 3 fixes.

Vary the opening line naturally.

Keep the tone candid, constructive, and senior-level. Do not be harsh, but do not soften issues so much that the audit loses value.
