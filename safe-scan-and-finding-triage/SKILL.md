---
name: safe-scan-and-finding-triage
description: Plan bounded security scanning and turn scanner observations into verified findings.
---

# Safe Scanning and Finding Triage

## When to use

Use when a scanner or automated check is permitted by the rules of engagement. A scanner result is a lead for investigation, not a confirmed vulnerability.

## Low-impact workflow

1. Match each target and check family to the approved scope. Disable intrusive, destructive, credential-guessing, denial-of-service, and state-changing checks unless separately authorized.
2. Set request rate, concurrency, time window, timeout, and test credentials to the agreed limits. Test the configuration on one approved asset and watch service health.
3. Record scanner version, check or template ID, target, timestamp, request count, and raw observation. Deduplicate repeated observations by asset and root cause.
4. Reconcile each candidate with the running build, relevant feature state, vendor advisory, and a non-invasive control observation. Mark it confirmed, not applicable, or inconclusive.

## Confirmation and false positives

A banner, HTTP status, response string, or version match alone may be stale or masked by a proxy, backport, cache, or managed service. Confirm the affected component and prerequisite from owner-provided evidence or an approved harmless check. Do not infer exploitability from a severity label.

## Report and stop

Report scan settings, affected assets, evidence, confidence, and unresolved assumptions. Stop or reduce traffic when latency, errors, or alerts exceed the agreed threshold. Never rerun a harmful check merely to obtain a stronger screenshot.

## References

- [NIST SP 800-115: Vulnerability scanning and assessment](https://csrc.nist.gov/pubs/sp/800/115/final)
