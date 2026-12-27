---
name: uk-ecommerce-compliance
description: Validates advertising claims against the ASA/CAP code and ensures UK digital consumer rights.
version: 1.0.0
author: Antigravity
metadata:
  tags: [compliance, uk, ecommerce, asa, advertising, digital-goods]
  required_tools: [search_web]
---

# UK E-Commerce Compliance Skill

## Trigger
- User is launching an online store, digital product, or productized service (like an LPO) in the UK.
- User asks to review landing page copy, health claims, or terms of service.

## Negative Constraints
- **NO Legal Advice**: Outputs are for audit preparation only.
- **NO Unsubstantiated Claims**: Flag any absolute marketing claims (e.g., "100% Guaranteed", "Clinically Proven") if the user has no proof.

## How to Use
1. **Scan Copy**: Review the user's provided marketing copy or checkout flow.
2. **ASA/CAP Code Check**: Verify that performance, efficacy, and testimonial claims comply with Advertising Standards Authority guidelines.
3. **Consumer Rights Check**: Ensure the 14-day cooling-off period (for digital services/goods) is clearly stated.
4. **Recommend Specialists**: Always include a disclaimer to seek specialized counsel for high-risk categories (health, financial, legal).

## Worked Example
**User Input**: "Review my landing page: 'Our legal templates are 100% GDPR compliant and guaranteed to prevent lawsuits.'"
**Agent Action**: Flags the claim as a violation of ASA rules regarding absolute guarantees without independent substantiation. Recommends rewording to "Designed by attorneys to align with current GDPR frameworks."