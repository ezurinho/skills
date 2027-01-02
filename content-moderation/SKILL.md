---
name: content-moderation
description: Combine automated and human moderation, clear policies, appeals, and red-team feedback loops for user-generated content
---

# Content Moderation

## When to Use
- Your product accepts user-generated content (posts, messages, images, video, audio, profiles).
- You need to enforce acceptable use, protect minors, comply with platform regulations, and preserve trust.
- Scale exceeds what a small team can review by hand.
- Harmful content creates legal, reputational, or advertiser risk.
- You run a marketplace, community, or AI product whose outputs can embarrass you.

## When NOT to Use
- The content is entirely first-party and produced by trusted employees.
- The product is invite-only with a small, known user base and a behaviour code is enforceable socially.
- You are shipping a prototype with no real users (build the policy before you need it).
- The content is regulated under a different regime that already mandates specific controls (handle separately).

## Core Principles
1. **Policy before code:** You cannot moderate what you have not defined. Write the rules first, in plain language.
2. **Defence in depth:** Pre-publish filters, at-publish classifiers, post-publish review, user reports, and appeals all play a role.
3. **Humans judge edge cases, machines scale the middle:** Automation for volume, humans for nuance, both feeding each other.
4. **Transparency with users:** Tell users why something was removed and how to appeal. Opaque moderation erodes trust.
5. **Protect the moderators:** Exposure to harmful content is an occupational hazard. Rotation, counselling, and blurring are mandatory.
6. **Measure and iterate:** Track precision, recall, appeal overturn rate, and SLA. Publish internal dashboards.
7. **Adversaries adapt:** Red team your own system regularly. The moment you ship, workarounds begin.

## Step-by-Step Execution
1. Draft a policy covering prohibited, restricted, and allowed content with concrete examples in each category.
2. Map each policy category to enforcement signals (classifier, hash match, human review, user report).
3. Build a taxonomy and label guide; train internal reviewers on it with quizzes and calibration sets.
4. Deploy pre-publish filters for known-bad content (hash matching for CSAM, terrorism; list matching for banned terms).
5. Deploy at-publish classifiers for text, image, and audio. Set thresholds by policy category and risk.
6. Route uncertain cases to a human queue with context, prior actions, and translation if needed.
7. Offer user reporting with a structured taxonomy tied to the policy categories.
8. Implement appeals with a separate review pool to avoid rubber-stamping.
9. Red team: prompt and adversarial test the system weekly; log and track evasion patterns.
10. Publish aggregate transparency reports and feed overturned decisions back into training data.

## Key Patterns / Examples

```text
Enforcement pipeline:
  submit -> hash match -> classifier -> policy engine -> action
                                         |                |
                                         v                v
                                      human queue      user notice
                                         |
                                         v
                                       appeal
```

```text
Policy taxonomy (sketch):
  Prohibited (auto-remove, no appeal):   CSAM, terrorism, doxxing, leaked credentials
  Restricted (age-gate / label):         nudity in art context, graphic violence, strong language
  Contextual (human review):             hate speech claims, harassment, medical misinformation
  Allowed:                               everything not listed, with clear examples
```

```python
# Action policy mapped to model confidence
def decide(signals: Signals) -> Action:
    if signals.csam_hash_match or signals.terror_hash_match:
        return Action.REMOVE_AND_REPORT
    if signals.nudity_conf > 0.95 and not signals.is_art_context:
        return Action.REMOVE
    if signals.hate_conf > 0.7:
        return Action.HUMAN_REVIEW
    if signals.hate_conf > 0.5:
        return Action.LIMIT_DISTRIBUTION
    return Action.ALLOW
```

```text
Moderator wellbeing:
  - Rotation off sensitive queues every 2-4 hours.
  - Blurring / desaturation / audio-off defaults.
  - Optional skip with no penalty.
  - Access to counselling and peer support.
  - Daily volume caps on the most harmful categories.
```

## Anti-Patterns
**Bad:**
```
"We use AI for moderation" — no policy, no thresholds, no appeals, no metrics.
```
**Good:**
```
Written policy + tiered enforcement + human review + appeals + transparency report.
```

**Bad:**
```
User sees "your content was removed" with no reason and no way to appeal.
```
**Good:**
```
"Removed for X policy. Here is the relevant section. Appeal here within 30 days."
```

**Bad:**
```
Classifier thresholds tuned once at launch and never revisited.
```
**Good:**
```
Weekly review of precision, recall, appeal overturns, and adversarial evasions; thresholds retuned.
```

## Checklist
- [ ] Public acceptable-use policy written in plain language.
- [ ] Internal label guide with examples and calibration quizzes.
- [ ] Pre-publish hash matching for known prohibited content.
- [ ] At-publish classifiers across modalities with per-category thresholds.
- [ ] Human review queue with context and translation.
- [ ] User reporting flow tied to policy taxonomy.
- [ ] Appeals with independent reviewers.
- [ ] Moderator wellbeing program in place.
- [ ] Red-teaming cadence set and logged.
- [ ] Precision/recall/overturn metrics tracked per category.
- [ ] Notifications to users explain action and next steps.
- [ ] Transparency report produced at regular intervals.

## Common Pitfalls
- **No policy document:** Moderators invent rules on the fly, appeals are impossible. Mitigation: write and version the policy.
- **Classifier as the sole decider:** False positives damage trust; false negatives cause harm. Mitigation: human-in-the-loop for uncertain cases.
- **No appeal path:** Users feel punished unfairly. Mitigation: structured appeals with SLA.
- **Ignoring adversaries:** Attackers rewrite banned words in minutes. Mitigation: red team and continuous evasion tracking.
- **Moderator burnout:** Attrition rises and quality falls. Mitigation: rotation, support, and volume caps.
- **Privacy leaks in review:** Reviewers see personal data beyond what is needed. Mitigation: redact identifiers where possible.

## Further Reading
- Santa Clara Principles on Transparency and Accountability in Content Moderation — civil society benchmark.
- "Custodians of the Internet" by Tarleton Gillespie — history and sociology of platform moderation.
- Meta/Google/Microsoft transparency reports — real-world enforcement volumes and categories.
- NCMEC and hash-matching documentation — canonical reference for CSAM detection hashing.
- Relevant platform regulations in your jurisdiction (e.g., UK Online Safety Act, EU DSA) — legal obligations and risk assessment guidance. Technical guidance only; seek qualified legal advice for compliance.
