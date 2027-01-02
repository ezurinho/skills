---
name: retention-engineering
description: Improve retention with lifecycle messaging, habit formation, win-back campaigns, and product hooks tied to engaged use
---

# Retention Engineering

## When to Use
- New users activate but churn within days or weeks.
- Retention curves flatten too low to support healthy LTV/CAC.
- You have clear signals for "engaged use" but no systematic way to nudge users toward them.
- You need to recover lapsed users without heavy discounting.
- You are building a habit-forming product and need a designed engagement loop.

## When NOT to Use
- Activation is still broken; fix the first 10 minutes before investing in week 4.
- Product-market fit is absent; retention engineering cannot save a product nobody needs.
- Regulations restrict messaging cadence (healthcare, finance in some regions) and you lack consent infrastructure.
- You have no analytics — you cannot improve what you cannot measure.

## Core Principles
1. **Retention is a product metric, not a marketing metric:** Durable retention comes from the product delivering value repeatedly.
2. **Habit over hype:** A weekly value moment beats a flurry of first-week emails. Design for the nth use, not the first.
3. **Segment by behaviour, not demographics:** "Users who have not completed a task in 7 days" beats "users aged 25-34".
4. **Measure cohorts, not averages:** Average retention hides the bimodal reality of power users and churners.
5. **Earn permission to message:** Users will block you if you spam. Each message must clearly serve them.
6. **Win-back is a different game:** Lapsed users need a reason that addresses the original reason they lapsed.
7. **Respect silence:** Not every signal is a cry for help. Quiet users may be fine; intrusive nudges punish them.

## Step-by-Step Execution
1. Define the "aha moment" and the "habit moment" with concrete behavioural criteria.
2. Build cohort retention curves by signup week and by segment.
3. Identify leading indicators of churn and engagement (events in the first week that predict week-4 retention).
4. Design a lifecycle journey: onboarding, activation, habit formation, deepening, win-back, reactivation.
5. Pick channels by moment: in-app for immediate, email for medium-term, push for timely, SMS sparingly.
6. Build message templates with a single CTA each; prefer behaviourally triggered over scheduled.
7. Add frequency caps and channel preferences honouring user choice.
8. Set up holdout groups for every campaign so you can measure causal lift.
9. Build win-back campaigns triggered on lapse thresholds with a distinct tone and value offer.
10. Review cohort retention and campaign lift monthly; prune anything that fails to beat holdout.

## Key Patterns / Examples

```text
Lifecycle stages and messages:
  Day 0   New user     Welcome + first value path
  Day 1-3 Onboarded?   Nudge to complete activation if not done
  Day 7   Engaged?     Highlight second feature tied to habit
  Day 14  Retained?    Social proof, tips, community
  Day 30  Stuck?       Offer help, show progress
  Day 60  Lapsing      Win-back with relevant use case
  Day 90  Lapsed       One compelling reason to return
```

```text
Habit loop design (Hooked model):
  Trigger   -> Action  -> Variable reward       -> Investment
  Notification -> Open app -> See new content     -> Save / react / share
Designing the investment step is often the highest-leverage change.
```

```sql
-- Behavioural cohort: retention by activation tier
WITH cohorts AS (
  SELECT user_id,
         date_trunc('week', signup_at) AS cohort_week,
         MIN(event_at) FILTER (WHERE event = 'activation') AS activated_at
  FROM events
  GROUP BY 1, 2
)
SELECT cohort_week,
       COUNT(*)                                        AS users,
       AVG( (activated_at IS NOT NULL)::int )          AS activation_rate,
       AVG( (last_seen > NOW() - INTERVAL '28 days')::int ) AS wk4_retention
FROM cohorts c
JOIN users u USING (user_id)
GROUP BY 1
ORDER BY 1 DESC;
```

```text
Holdout lift measurement:
  Every behavioural campaign: 90% treatment, 10% holdout.
  Compare target-event rate across groups over the next N days.
  If treatment does not beat holdout by a meaningful margin, retire the campaign.
```

## Anti-Patterns
**Bad:**
```
"Send everyone a discount email every Tuesday." No segmentation, no trigger, no measurement.
```
**Good:**
```
Trigger: user active in week 1 but inactive 3 days. Message: specific tip tied to their use case.
```

**Bad:**
```
Track only average retention; celebrate when it drifts up due to seasonal mix.
```
**Good:**
```
Cohort curves by signup week; compare like to like.
```

**Bad:**
```
Win-back campaign offers the same onboarding email a user already ignored.
```
**Good:**
```
Win-back addresses the likely reason for lapse and offers a fresh hook.
```

## Checklist
- [ ] Aha and habit moments defined behaviourally.
- [ ] Cohort retention curves tracked.
- [ ] Leading indicators identified and monitored.
- [ ] Lifecycle journey mapped with channel per stage.
- [ ] Frequency caps and preferences honoured.
- [ ] Holdouts in place on every campaign.
- [ ] Win-back logic separate from onboarding logic.
- [ ] Unsubscribe and data deletion straightforward.
- [ ] Message templates reviewed for tone and compliance.
- [ ] Engagement dashboards shared with product and marketing.
- [ ] Deliverability monitored (bounce rate, spam complaints).
- [ ] Regulatory consent model in place (GDPR, CAN-SPAM, local rules). Technical guidance only; seek qualified legal advice for compliance.

## Common Pitfalls
- **Confusing engagement with retention:** Users can be noisy and still churn. Mitigation: track retention tied to outcome, not clicks.
- **Message fatigue:** Over-messaging tanks deliverability and brand. Mitigation: frequency caps and holdouts.
- **Single channel dependency:** Email-only programs die when deliverability drops. Mitigation: diversify channels.
- **No holdouts:** Lift claims are unprovable. Mitigation: always hold out a slice.
- **Treating the product as fixed:** Retention fixes that should be product changes are pushed into lifecycle marketing. Mitigation: escalate systemic issues to product.
- **Ignoring declining cohorts:** New cohorts quietly worse than old ones. Mitigation: cohort review monthly.

## Further Reading
- "Hooked" by Nir Eyal — framework for habit-forming products.
- Amplitude's "Mastering Retention" playbook — cohort analysis templates.
- Andrew Chen on the "leaky bucket" — why retention dominates growth maths.
- Reforge and Lenny Rachitsky essays on lifecycle marketing and compounding growth.
- "The Power of Habit" by Charles Duhigg — behavioural science foundations.
