---
name: finding-report
description: Write actionable penetration-test findings with bounded claims and reproducible evidence.
---

# Finding Report

## When to use

Use after a security boundary has been tested and the evidence has been triaged. Combine observations that share one root cause rather than creating duplicate findings for every endpoint.

## Low-impact workflow

1. State the affected asset, trust boundary, prerequisite, observed behavior, and expected behavior in plain language. Separate direct observation from inference.
2. Provide a minimal authorized reproduction with a baseline, one changed condition, result, and redacted evidence reference. Identify tested and untested environments.
3. Explain the plausible impact using only demonstrated capability and documented deployment context. Record likelihood, compensating controls, and confidence separately.
4. Recommend a vendor-supported fix or control, the owner, and a measurable retest criterion. Add a short executive summary and technical detail for the implementing team.

## Confirmation and false positives

A valid finding needs a reproducible boundary failure or a verified vulnerable configuration with relevant prerequisites. Tool severity, a CVE match, or an error message alone is not proof of impact. Mark assumptions and inconclusive cases explicitly.

## Report and stop

Deliver the smallest evidence necessary for remediation, with sensitive values removed. Do not include production secrets, full data exports, or exploit chains that were not authorized. Stop after the claim and remediation path are supported.

## Finding record

For each finding, record: unique ID; affected asset and owner; trust boundary and prerequisite; expected versus observed behavior; baseline and single changed condition; minimal redacted evidence reference with time; proven impact versus inference; confidence and compensating controls; recommended fix; and a pass/fail retest criterion. Use **inconclusive** when the boundary cannot be verified safely.

## References

- [OWASP WSTG v4.2: Reporting](https://wstg.owasp.org/v4.2/5-Reporting/)
- [NIST SP 800-115: Reporting and mitigation](https://csrc.nist.gov/pubs/sp/800/115/final)
