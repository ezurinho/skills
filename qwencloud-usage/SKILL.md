---
name: qwencloud-usage
description: "Manage account auth, query usage, billing, and subscriptions. Use for: login, logout, check usage, view billing summary/breakdown, spending limit, account benefits, free tier quota, free-quota-only settings, account coupons, Token Plan status, coding plan status, pay-as-you-go costs, call logs (which requests failed, 4xx/5xx errors, request latency, recent models called, request-id lookup), subscription orders, team seats. Skip for: model browsing, payment methods (use qwencloud-payment)."
---

# QwenCloud Usage

Use this skill for account authentication, usage, billing, call logs, current benefits (model quotas, quota claims/rechecks, free-quota-only settings, and account coupons), subscriptions, orders, seats, and the PAYG spending limit. Never fabricate or mock account data.

## Workflow

1. Before running anything, read [references/cli.md](references/cli.md). It is the only source for installation, authentication flow, commands, arguments, pagination, output modes, and exit handling.
2. Read only the result-semantics reference relevant to the request:
   - Current benefits: [references/usage.md](references/usage.md#account-benefits)
   - Workspace PAYG consumption, personal Token Plan history, model breakdown, or request logs: [references/usage.md](references/usage.md#consumption-results)
   - Billing cycles, cost breakdown, or spending limit: [references/billing.md](references/billing.md)
   - Subscription status, orders, or seats: [references/subscriptions.md](references/subscriptions.md)
   - Login, logout, expired credentials, or authentication events: [references/authentication.md](references/authentication.md)
3. Interpret and display the result according to the Output Contract below and the selected reference.

## Output Contract

### Format and Presentation

Follow the output-mode rules in the CLI reference. Present only the human-readable information relevant to the user's question, and place optional analysis after the result.

Do not display Coding Plan in user-facing output. Omit `coding_plan`, `codingPlanStatus`, and their child fields, including "not subscribed" placeholders, even when returned by the CLI.

### Result Rules

- Classify the result as `success`, `partial`, `empty`, `confirmation_required`, or `error`.
- If a top-N limit omits rows, requested detail pagination is unfinished, or the CLI reference's integrity checks fail, use `partial`; never imply the data is complete. Benefit count/summary questions can use complete full-scope statistics without reading every detail page.
- For requests to list all model quota details, show every grant in `items` and `unresolvedItems`. If showing only a subset, report grants shown out of `pagination.total` for the same filtered scope, mark the answer `partial`, and include a complete command to retrieve all grants or continue the same filtered query. Use `--all` only if compatible with the original filters; otherwise keep `--model` or `--models` and advance `--page` as described in [references/cli.md](references/cli.md#account-benefits). Treat that total as provisional if collection is incomplete. Unresolved rows count as grants, not as models. Report a distinct model total only when the scope is complete and all grants can be attributed and deduplicated by model code.
- When two supported commands return conflicting values for what appears to be the same record, show the source and scope of each value and mark the result `partial`. Never silently choose one, merge them, or invent a reconciliation. For usage, compare only the same metric and unit over the same scope, period and filters. Requests, metered calls and successful requests can differ without a conflict.

### Billing and Subscription Data

- Use the currency returned by the operation and never convert it. For the billing-cycle summary only, display its `pretaxAmount`, `tax`, and `aftertaxAmount` values.
- For a cost breakdown, display only the returned `rows[].amount`, the applicable flat-response or slice-level `totalAmount`, and `currency`. For subscription status or orders, display only the amount and currency fields actually present. Never synthesize missing pretax, tax, after-tax, or currency fields.
- In cost breakdowns, omit `groupKey=__tax__` from model rankings and display that row's returned amount separately as tax.
- Calculate available Team seats only from `seatSummary.groups[]`: use `max(seats - assigned, 0)` for each group, then sum them. Do not derive current capacity from the historical seat-instance list.
- Do not recompute returned dates or monetary amounts. Validate the response and apply the presentation rules above.
- When presenting billing or subscription data, always append: “Final amounts are subject to the console billing statement.”

### Product Semantics

- Token Plan quota and balances use decimal Credits. Preserve the full precision returned by JSON for remaining and total Credits, whether encoded as numbers or numeric strings; never round, truncate, or abbreviate them. For example, display `63028.84805624` as `63028.84805624`, not `63,029`. This applies to subscription quota, tiers, seats, and credit packs; there is no per-model Credit breakdown.
- Use exact values from the same quota scope for consumption comparisons. A rounded usage percentage of zero does not prove that no Credits were consumed; do not infer unused status or refund eligibility from rounded displays.
- Coding Plan uses aggregate request counts in `per_5h`, `weekly`, and `monthly` windows; it has no per-model breakdown. If not subscribed, its branch is `{ "subscribed": false }`.
- Usage consumption does not include billed amounts or current quota balances; use the separate billing or benefit queries for those questions. Follow [Consumption Results](references/usage.md#consumption-results) for the Usage schema.
