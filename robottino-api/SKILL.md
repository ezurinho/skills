---
name: robottino-api
description: Basics of the Robottino phone system REST API (/v1) - authentication with API keys, response and error format, pagination, rate limits, wholesale keys with X-Customer-Id, and where the reference lives. Use whenever writing code that calls the Robottino API or answering questions about how it works.
---

# Robottino API basics

Robottino is a cloud phone system (queues, IVR, operators, campaigns, AI answerers, WhatsApp/SMS). Its REST API lets a
customer's own systems read and drive it.

## Base URL and reference

- Base URL: `https://api.robottino.ai/v1` (wholesalers have their own branded host, e.g. `https://api.<their-domain>/v1`:
  the customer finds the exact one in the portal, **Chiavi API** page).
- Full reference (OpenAPI 3, always in sync with the server): `https://docs.robottino.ai`, raw spec at
  `https://docs.robottino.ai/openapi.json`. When unsure of a field, read the spec rather than guessing.

## Authentication

- Every request: `Authorization: Bearer <api key>`. Keys start with `rbt_` and are created in the portal
  (**Chiavi API**). Never put a key in client-side code or commit it: read it from an environment variable.
- Key kinds:
  - **customer** key: every customer endpoint, on its own account;
  - **agency / sub-agency** key: only its charges (`/v1/charges`);
  - **wholesale** key: the wholesale endpoints (`/v1/customers`, `/v1/price-lists`, `/v1/usage`…) and every customer
    endpoint **on one of its customers**, named with the header `X-Customer-Id: <customer id>`.

## Format

- JSON in and out. Success: `{ "data": ... }`; lists add `{ "pagination": { "page", "perPage", "total" } }`.
- Pagination query: `page` (from 1) and `perPage` (max 1000, default 100).
- Errors: HTTP status plus `{ "error": { "code", "message", "details"? } }`. Codes: `unauthorized` 401, `forbidden` 403,
  `notFound` 404, `validation` 400 (`details` lists the fields), `rateLimited` 429, `operatorUnavailable` 409,
  `inUse` 409 (still used by something: `details` says what), `noCredit` 402, `unavailable` 503, `internal` 500.
- Rate limit: 600 requests per minute per key; on 429 wait `Retry-After` seconds. Headers `X-RateLimit-Limit` and
  `X-RateLimit-Remaining` on every answer.
- Phone numbers: E.164 (`+393331234567`); national numbers are read in the account's country.
- Dates: ISO 8601 UTC in answers; report periods (`from`/`to`, `YYYY-MM-DD`) are in the account's time zone.

## Main areas

| Area | Endpoints |
|---|---|
| Live | `GET /live/calls`, `DELETE /live/calls/{id}`, `GET /live/queues`, `GET /live/operators` |
| Calls | `GET /calls`, `GET /calls/{id}`, `POST /calls` (click-to-call), audio WebSocket `/calls/{id}/audio` |
| Operators | `GET/POST /operators`, `GET/PATCH/DELETE /operators/{id}`, `PATCH /operators/{id}/status` |
| Queues | `GET/POST /queues`, `GET/PATCH/DELETE /queues/{id}`, `POST/DELETE /queues/{id}/operators` |
| Numbers & routing | `GET /numbers`, `PATCH /numbers/{id}`, `GET/PATCH /switches/{id}`, `GET/PATCH /time-conditions/{id}`, closures |
| Messages | `POST /sms`, `POST /whatsapp`, `GET /conversations`, `GET /conversations/{id}/messages` |
| Campaigns | `GET /campaigns`, `PATCH /campaigns/{id}`, lists and leads |
| Phonebook | `GET /phonebooks`, `GET/POST /contacts`, `GET/PATCH/DELETE /contacts/{id}` |
| Reports | `GET /reports/calls`, `GET /reports/queues`, `GET /reports/operators` |
| Billing | `GET /charges`, `GET /charges/{id}` |
| Wholesale | `GET/POST /customers`, `GET/PATCH /customers/{id}`, `GET/POST /customers/{id}/credit`, `GET /price-lists`, `GET /usage` |

## Good practice

- Calls that send SMS/WhatsApp or start calls cost the customer credit: confirm with the user before running them in bulk.
- Handle `noCredit` (402) and `operatorUnavailable` (409) explicitly in integrations.
- For events (a call arrived, was answered, missed…) use webhooks rather than polling: see the `robottino-webhooks` skill.
