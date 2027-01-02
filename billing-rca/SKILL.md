---
name: billing-rca
description: Root-cause a billing/subscription discrepancy for a Leadsales workspace by re-deriving state from Stripe (the source of truth) and comparing it against the local billing-service DB mirror. Use when a customer's plan/tier/credits/status looks wrong, a Slack billing report arrives, or a PAST_DUE / seat-removal / plan-desync issue needs diagnosis.
---

# Billing Root-Cause Analysis

A runbook for diagnosing billing/subscription discrepancies for a single Leadsales workspace. The core principle: **the local `billing-service` DB is a webhook-fed mirror of Stripe and can drift — Stripe is the source of truth.** Re-derive disputed state from Stripe, never conclude from the mirror alone.

Inputs you need: the affected `workspace_uuid` (and any Slack report context). Everything below is read-only.

## Step 1 — Resolve workspace → Stripe IDs (local mirror)

Use the `psql` skill against the `billing-service` database. The `subscriptions` table uses provider-agnostic columns (no `stripe_*`):

```bash
bash /Users/rguzg/.claude/skills/psql/scripts/query.sh -d "billing-service" -x \
  "SELECT id, provider_customer_id, provider_subscription_id, status, created_at \
   FROM subscriptions \
   WHERE workspace_uuid = '<WORKSPACE_UUID>' ORDER BY created_at DESC LIMIT 5"
```

- `provider_customer_id` = Stripe `cus_...`, `provider_subscription_id` = Stripe `sub_...`.
- The row carries `status` only; plan/tier composition is NOT here — it lives in Stripe (or local `purchased_plans` / `plans` / `prices_plan`).
- For credits/usage issues also check `purchased_products`, `one_time_credit_reconciliation`, `feature_usages`, `invoices`. Absence in these tables ≠ "nothing happened in Stripe" — confirm in Step 2.
- Do NOT rely on logs: `billing-service` ships nothing to Loki, so `logcli`/`kubectl logs` is a dead end for this service.

## Step 2 — Re-derive from Stripe (source of truth)

The `stripe` MCP is connected to the live leadsales.io account (`acct_1Jr2hIAAWWBftOih`, `livemode:true`). Its tools are deferred — load the read tools first:

```
ToolSearch  select:mcp__stripe__stripe_api_read,mcp__stripe__stripe_api_search
```

Read-only — use `stripe_api_read` / `stripe_api_search` only. NEVER call `stripe_api_write` during diagnosis; it mutates production billing.

Call-signature gotchas (the loaded schemas are wrong):
- `stripe_api_search` requires `intent` + `resource` + `query`, e.g. `{query:"subscription", intent:"read", resource:"subscriptions"}`. Use it to find the operation id.
- Retrieve a subscription = operation `GetSubscriptionsSubscriptionExposedId`, param `{subscription_exposed_id: "sub_..."}`.

Pull the subscription, its `items[].price` (plan composition), `status`, `latest_invoice`, and `metadata.workspaceId` (Stripe-side confirmation of the workspace link). Retrieve the customer / invoices if the issue is about charges or credits.

## Step 3 — Diagnose the drift

Compare Stripe vs the mirror field by field (status, customer, plan/price, quantity, current period). Ground every claim with the exact query, row, or Stripe field that supports it — follow the cite-or-flag contract in CLAUDE.md (`[verified]` + evidence, `[hypothesis]`, `[unconfirmed]`). If a conclusion is challenged, re-examine the source, don't restate.

When proposing a fix: drift is corrected in the **webhook strategies** that sync Stripe → DB (e.g. `SubscriptionUpdatedStrategy`, `RenewPlanUseCase`), not in downstream use cases. A DB backfill has zero billing impact — Stripe bills from its own price IDs — so a backfill is a data-correction, not a billing fix.

## Step 4 — Linear ticket (if a fix is warranted)

Open a ticket scoped to the **actual root cause you found** (do not assume a specific migration). Assign to Raúl by default. Put traceability in the ticket/PR/solution-doc — never add ticket or PR IDs to code comments.

## Step 5 — Draft the CS/OPS communication

Draft a Slack/OPS message summarizing the finding and customer impact in plain, business-friendly language (the audience is cross-functional — CS, Sales, leadership). **Do not post until the user approves the full text** — the Slack draft tool has no edit/delete, so approve the wording in chat first, then create the draft.
