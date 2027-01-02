---
name: sast-dast-scanning
description: Choose and run SAST/DAST/IAST tools in CI, triage findings, and keep signal-to-noise high
---

# SAST / DAST / IAST Scanning

## When to Use
- Standing up a security pipeline for a new service or monorepo
- Adding automated security gates to an existing CI before an audit (SoC 2, ISO 27001)
- Investigating a recurring class of vulnerabilities (SQLi, SSRF, deserialization)
- Onboarding a new language or framework and needing matching scanners
- Reducing alert fatigue from an existing noisy scanner configuration
- Proving coverage of OWASP Top 10 and CWE Top 25 categories to auditors

## When NOT to Use
- As a substitute for threat modelling, secure design, or code review
- When the team has no capacity to triage findings — a scanner without an owner is shelfware
- For compliance theatre with no intent to fix anything above medium severity
- On generated code or vendor bundles where fixes cannot be applied upstream

## Core Principles
1. **Shift left, but not to the floor:** SAST belongs in PR checks, DAST belongs in staging post-deploy. Running DAST against a developer laptop wastes cycles and hides issues.
2. **Signal beats coverage:** a scanner that reports 50 true findings is more useful than one that reports 5,000 mixed findings. Tune rules, suppress known-false categories, and track precision.
3. **Triage is a first-class workflow:** every finding needs an owner, a severity, and a decision (fix, accept, transfer, false positive). Untriaged = silent tolerance.
4. **Break the build only on what you will actually block:** start with "warn" on new findings, promote to "fail" once the baseline is clean.
5. **Two tools beat one:** SAST sees source, DAST sees runtime, SCA sees dependencies. Each catches what the others miss.
6. **Reproducible scans:** pin scanner versions and rule packs. A rule update should be an intentional change, not a silent break.
7. **Close the loop:** findings must flow to the same issue tracker engineers use daily. Security-only dashboards get ignored.

## Step-by-Step Execution
1. **Inventory the stack.** Languages, frameworks, build system, deployable artefact types, runtime surface (HTTP, gRPC, queue). This drives tool choice.
2. **Pick one SAST tool per language family.** Examples: Semgrep or CodeQL for polyglot, Bandit for Python, Brakeman for Ruby, gosec for Go, ESLint-security for JS/TS. Prefer tools with good PR integration.
3. **Pick one DAST tool for runtime.** OWASP ZAP for HTTP, Burp Suite Enterprise for larger orgs, Nuclei for template-based checks. Run against staging with seeded test accounts.
4. **Add SCA/dep scanning.** Covered in a separate skill, but must be part of the same pipeline.
5. **Generate the baseline.** First scan establishes known findings. Treat these as technical debt with an explicit payoff plan; only fail builds on *new* findings above the bar.
6. **Wire into CI.** SAST runs on every PR, blocking on critical/high. DAST runs on nightly or post-deploy, alerting on new criticals. Cache rule downloads to keep runs fast.
7. **Configure rule packs.** Start with the OWASP Top 10 subset, add CWE Top 25, then language-specific packs. Disable rules with known high false-positive rates after review.
8. **Triage on a schedule.** A weekly triage meeting or async review. Every finding gets a label within SLA (e.g., 5 business days).
9. **Feed fixes into normal sprints.** No separate "security backlog" — it rots. Track as regular issues with a security label.
10. **Review the ruleset quarterly.** Remove permanent suppressions, re-enable rules after framework upgrades, measure precision and recall.

## Key Patterns / Examples

### Minimal GitHub Actions SAST gate (Semgrep)
```yaml
name: sast
on: [pull_request]
jobs:
  semgrep:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: returntocorp/semgrep-action@v1
        with:
          config: >-
            p/owasp-top-ten
            p/cwe-top-25
            p/r2c-security-audit
          publishDeployment: ${{ secrets.SEMGREP_DEPLOYMENT_ID }}
          # fail only on NEW high/critical compared to baseline on main
          generateSarif: true
```

### Triage decision table
| Verdict | Action | Tracked |
|---|---|---|
| True positive, critical/high | Fix in current sprint, add regression test | Yes |
| True positive, medium | Schedule within 30 days | Yes |
| True positive, low | Add to debt backlog | Yes |
| False positive, rule-level | Add inline `nosemgrep` with justification + ticket | Yes |
| False positive, pattern-level | Disable rule in config, document why | Yes |
| Accepted risk | Compensating control documented + owner signs | Yes |

### DAST staging run (ZAP baseline)
```bash
docker run --rm -v "$(pwd):/zap/wrk" owasp/zap2docker-stable \
  zap-baseline.py \
  -t https://staging.example.com \
  -r zap-report.html \
  -J zap-report.json \
  -c zap.conf \
  -I   # ignore warnings as failures; fail only on FAIL rules
```

### Suppressions with accountability
```python
# nosemgrep: python.lang.security.audit.dangerous-subprocess-use
# Justification: input is a fixed allow-list; see TICKET-4821
subprocess.run([allowed_commands[name], *args], check=True)
```

## Anti-Patterns

**Bad:** enabling every rule, getting 10,000 findings, and declaring scanner "too noisy" before tuning.
```yaml
config: "auto"  # runs everything, no tuning, drowns team
```
**Good:** curated rule packs with a written policy for adding/removing rules.

**Bad:** silencing failures by marking the job `continue-on-error: true` forever.

**Good:** baseline diff — fail only on new findings introduced by the PR.

**Bad:** running DAST against production without coordination, triggering real alerts and rate limits.

**Good:** DAST in a dedicated staging with seeded data, isolated from prod tooling and payment providers.

## Checklist
- [ ] SAST runs on every PR with results visible in the PR UI
- [ ] DAST runs on a schedule against staging, not prod
- [ ] SCA/dependency scanning integrated (see dependency-scanning skill)
- [ ] Baseline captured and documented for pre-existing findings
- [ ] Gate breaks only on new critical/high findings
- [ ] Scanner and rule pack versions pinned
- [ ] Findings flow into the main issue tracker with severity and SLA
- [ ] Suppressions require inline justification and a linked ticket
- [ ] Triage cadence agreed and calendared
- [ ] Metrics tracked: mean time to triage, time to fix, precision (TP rate)
- [ ] Quarterly rule review scheduled
- [ ] Coverage mapped to OWASP Top 10 and CWE Top 25

## Common Pitfalls
- **Rule creep:** accepting every new rule default leads to noise. Mitigation: explicit allow-list of rule packs, reviewed quarterly.
- **Scanner lock-in:** SARIF and SPDX are interchange formats; insist tools emit them. Mitigation: store raw SARIF as build artefact.
- **False sense of security:** passing SAST does not mean secure. Mitigation: combine with threat modelling, pen test, and bug bounty.
- **Dev frustration loops:** bogus findings kill trust. Mitigation: track precision; if it drops below 70%, pause the rule and investigate.
- **No runtime coverage:** SAST cannot see misconfig, auth bypass, IDOR in complex flows. Mitigation: mandatory DAST or manual pen test.
- **Silent rule updates:** auto-updated rule packs break builds overnight. Mitigation: pin versions, upgrade deliberately.

## Further Reading
- OWASP Source Code Analysis Tools and Web Application Vulnerability Scanners pages — neutral tool overview
- NIST SP 800-218 Secure Software Development Framework (SSDF) — ties scanning to a control framework
- Semgrep Rule Writing Guide — for authoring custom rules to catch project-specific anti-patterns
- OWASP ZAP Documentation — baseline and full scan modes, automation patterns
- "The Seven Pernicious Kingdoms" (Tsipenyuk, Chess, McGraw) — taxonomy underlying many SAST rulesets
