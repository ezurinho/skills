---
name: threat-modeling-stride
description: Build data flow diagrams and apply STRIDE to identify, prioritise, and mitigate threats early in design
---

# Threat Modeling with STRIDE

## When to Use
- Starting a new service, feature, or major refactor that touches trust boundaries
- Before onboarding a new third-party integration or SaaS dependency
- After a security incident, to harden related surfaces systematically
- During architecture review for systems handling regulated data (PII, PHI, PCI)
- When writing an SoC 2 / ISO 27001 risk assessment and need a repeatable method
- Evaluating a significant change to authentication, authorization, or data storage

## When NOT to Use
- Trivial internal tools with no sensitive data and no external exposure
- As a substitute for code review, pen testing, or runtime defence
- When time pressure forces checkbox-only output — partial STRIDE is worse than none
- For purely operational concerns (capacity, cost) — use a different framework

## Core Principles
1. **Diagram first, threats second:** you cannot reason about threats you cannot see. Every STRIDE session starts with a Data Flow Diagram (DFD) showing processes, data stores, external entities, and trust boundaries.
2. **One letter at a time:** walk each element through S-T-R-I-D-E explicitly. Skipping letters hides threats; batching them blurs reasoning.
3. **Threats target elements:** external entities face S+R, processes face all six, data flows face T+I+D, data stores face T+R+I+D. Use this matrix to avoid dead ends.
4. **Mitigate at trust boundaries:** cheapest place to stop a threat is where trust changes. Controls deep in the call stack are harder to audit.
5. **Rank by DREAD or risk matrix:** not every threat deserves a fix. Score Damage, Reproducibility, Exploitability, Affected users, Discoverability — or plot Likelihood x Impact.
6. **Assumptions are threats-in-waiting:** record every assumption ("we trust the VPC") as a testable claim with an owner.
7. **Living document:** threat models rot. Re-run when the DFD changes — new dependency, new data type, new auth flow.

## Step-by-Step Execution
1. **Scope the system.** Name the feature, list in-scope components, call out explicit exclusions. Identify data classifications touched (public, internal, confidential, regulated).
2. **Draw the DFD.** Use the four shapes: external entity (rectangle), process (circle), data store (open-ended rectangle), data flow (arrow). Draw trust boundaries as dashed lines wherever authority changes.
3. **Enumerate assets and actors.** What is worth stealing, corrupting, or denying? Who are the plausible attackers (script kiddie, insider, nation-state, compromised dep)?
4. **Apply STRIDE per element.** For each shape, ask: Spoofing? Tampering? Repudiation? Information disclosure? Denial of service? Elevation of privilege? Record each candidate threat with element + letter.
5. **Score and prioritise.** DREAD 1-10 per dimension or L x I on a 5x5 grid. Anything above the agreed threshold becomes a tracked item.
6. **Design mitigations.** Prefer eliminate > mitigate > transfer > accept. Map each mitigation to an existing control family (e.g., NIST 800-53 AC, SC, IA).
7. **Assign owners and dates.** A threat with no owner is decoration. Track in the same issue system as engineering work.
8. **Review with a second pair of eyes.** Bias is strongest on your own design. Invite someone outside the feature team.
9. **Publish and link from the ADR.** Store the DFD and STRIDE table next to the architecture decision record.
10. **Re-evaluate on change.** Add a CI hook or PR template prompt: "Does this change the DFD? If yes, update the threat model."

## Key Patterns / Examples

### DFD element-to-STRIDE mapping
| Element | S | T | R | I | D | E |
|---|---|---|---|---|---|---|
| External entity | X |  | X |  |  |  |
| Process | X | X | X | X | X | X |
| Data flow |  | X |  | X | X |  |
| Data store |  | X | X | X | X |  |

### Sample threat entry
```
ID: TM-023
Element: POST /api/v1/tokens (process, crosses internet -> app trust boundary)
Category: S (Spoofing)
Threat: Attacker replays a leaked refresh token to mint new access tokens.
Likelihood: 3/5  Impact: 4/5  Score: 12 (High)
Existing controls: TLS 1.3, short access-token TTL (15 min).
Proposed mitigation: rotate refresh token on every use, bind to device fingerprint,
  revoke family on reuse detection (RFC 6819 section 5.2.2.3).
Owner: @backend-lead  Due: Sprint 42  Status: Planned
```

### Trust boundary examples
- Browser <-> CDN (public internet)
- CDN <-> origin (often TLS-only, same-VPC illusion)
- App <-> database (network + credentials)
- App <-> third-party API (new attack surface every integration)
- User session <-> admin session (privilege boundary)

## Anti-Patterns

**Bad:** jumping to mitigations before drawing the DFD.
```
"We should add rate limiting" — on what? at which boundary? protecting which asset?
```
**Good:** one threat per row, traceable to an element.
```
TM-007 / Data flow "mobile -> /login" / D / unbounded login attempts / add per-IP+per-user rate limit at edge
```

**Bad:** treating STRIDE as an audit checklist the team fills in alone the night before release.

**Good:** a 90-minute whiteboard session with eng, security, and product, captured as a living doc.

**Bad:** scoring everything 9/10 because "security is important".

**Good:** honest DREAD with calibration — if everything is critical, nothing is.

## Checklist
- [ ] DFD shows all processes, data stores, external entities, and trust boundaries
- [ ] Data classifications labelled on each data store and flow
- [ ] Every element walked through all applicable STRIDE letters
- [ ] Each threat has an ID, description, likelihood, impact, and owner
- [ ] Mitigations mapped to a recognised control family
- [ ] Assumptions recorded as testable claims
- [ ] High/critical threats tracked in the engineering backlog
- [ ] Threat model linked from the architecture decision record
- [ ] Review attended by at least one non-author
- [ ] Re-review trigger defined (DFD change, new data type, new dep)
- [ ] Residual risks accepted in writing by an accountable owner

## Common Pitfalls
- **Scope creep:** trying to model the whole platform at once. Mitigation: one feature or one trust boundary per session.
- **Phantom controls:** claiming "we have a WAF" without verifying rules cover the threat. Mitigation: cite the rule ID or config line.
- **Stale diagrams:** DFD drawn once, never updated. Mitigation: PR template question + owner rotation.
- **Mitigation theatre:** adding logging as a "mitigation" for tampering without integrity checks. Mitigation: map control to the actual threat category.
- **Ignoring repudiation:** teams skip R because it is unfamiliar. Mitigation: explicitly ask "could a user deny doing this, and could we prove otherwise?"
- **Solo threat modeling:** blind spots on your own design. Mitigation: mandatory external reviewer.

## Further Reading
- Microsoft Threat Modeling: Designing for Security (Shostack) — canonical STRIDE reference
- OWASP Threat Modeling Cheat Sheet — concise process and element matrix
- NIST SP 800-154 Guide to Data-Centric System Threat Modeling — complementary asset-first approach
- "Threats: What Every Engineer Should Learn From Star Wars" (Shostack) — readable primer on threat categories
- RFC 6819 OAuth 2.0 Threat Model and Security Considerations — worked example of STRIDE-style analysis
