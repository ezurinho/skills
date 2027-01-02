---
name: robottino-wholesale
description: Automate a Robottino wholesaler's business with a wholesale API key - create and manage customers, top up or adjust their credit, assign price lists and flat plans, export usage per customer for invoicing, and act inside any customer with X-Customer-Id. Use for reseller/wholesale billing, provisioning and back-office integrations.
---

# Robottino for wholesalers

A **wholesale** API key (created by the wholesaler in its portal, **Chiavi API**) works on the wholesaler's own direct
customers.

## Customers

- `GET /v1/customers` (search by name, `active`), `GET /v1/customers/{id}` (profile, limits, balance, price list, plan).
- `POST /v1/customers` – create a customer as the portal does: company details, owner email, price list
  (`priceListId`, must be the wholesaler's own), language and time zone (default: the wholesaler's). With
  `sendPasswordEmail` the owner gets the email to choose a password. An email already used answers `inUse`.
- `PATCH /v1/customers/{id}` – profile fields (mandatory company data must stay filled; a changed VAT number is checked
  with VIES), `active` (disable/enable, as the portal's Disattiva/Riattiva), `priceListId` / `flatPlanId`.
- Customers cannot be deleted through the API.

## Credit

- `GET /v1/customers/{id}/credit` – balance and movements (`from`, `to`, `kind`, pages).
- `POST /v1/customers/{id}/credit` – `{ "kind": "topup", "amount": "50.00", "note": "…" }` (top-up, positive) or
  `{ "kind": "adjustment", "amount": "-10.00" }` (either sign); `notify` emails the customer about a top-up.

## Price lists and usage

- `GET /v1/price-lists` – price lists (prices per item, customers using them) and flat plans (fee, included quantities).
- `GET /v1/usage?from=YYYY-MM-DD&to=YYYY-MM-DD[&customerId=…]` – per customer, what was charged item by item (charges
  minus refunds), quantities and total, in the wholesaler's time zone (max 366 days): the base for invoicing.

## Acting inside a customer

Every customer endpoint works with a wholesale key plus the header `X-Customer-Id: <customer id>` (only direct
customers of the wholesaler; anything else answers `notFound`). Example: change a customer's queue,
`PATCH /v1/queues/12` with `X-Customer-Id: 100345`.

## Tips

- Money amounts are decimal strings; currency is the customer's (from its price list).
- Monthly invoicing job: `GET /v1/usage` for the previous month, then create invoices in the accounting system.
- Changes made with the key have no person attached: they do not appear in the portal's operations log.
