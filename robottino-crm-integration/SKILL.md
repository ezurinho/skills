---
name: robottino-crm-integration
description: Integrate the Robottino phone system with a CRM or business app - click-to-call from the CRM, open the customer's record when a call arrives (screen pop), log every call with outcome and recording, sync contacts to the Robottino phonebook, set operators available/paused. Use when connecting Robottino to Salesforce, HubSpot, Zoho, Pipedrive, a custom CRM or a helpdesk.
---

# Integrating Robottino with a CRM

Combine three pieces: the REST API (`robottino-api`), webhooks (`robottino-webhooks`) and, inside the operator panel,
the campaign CRM link.

## Click-to-call from the CRM

`POST /v1/calls` with `{ "operatorId": <id>, "number": "+39…" }`: the operator's phone rings first (the browser panel
answers by itself), then the number is dialled on the operator's outbound line. The answer is `202` with
`status: "ringingOperator"`; follow the call through webhooks or `GET /v1/calls`.

Map CRM users to Robottino operators: list them with `GET /v1/operators` (id, name, extension, email) and store the
operator id on the CRM user. Operators may also carry custom fields (set in the portal) such as their CRM id, which
webhooks deliver inside the `operator` object.

## Screen pop when a call arrives

Subscribe a webhook to `operator.call_ringing` or `operator.call_answer` (or `queue.call_answered`). The payload has the
caller (`contact`, `call`) and the `operator`: look the number up in the CRM and open the record for that CRM user
(through the CRM's own real-time channel).

## Logging calls

- Subscribe to `call.ended` (every call) and `operator.call_outcome` (the outcome the operator chose).
- Then `GET /v1/calls/{id}` for direction, numbers, times, duration, queue, operator and outcome.
- Missed calls: `call.missed` / `queue.call_abandoned`, ideal for a "call back" task.

## Contacts

Keep the Robottino phonebook in sync so callers show up by name: `GET /v1/contacts?search=…`, `POST /v1/contacts`,
`PATCH /v1/contacts/{id}`, `DELETE /v1/contacts/{id}`. Phonebooks: `GET /v1/phonebooks`.

## Operator state from the CRM

`PATCH /v1/operators/{id}/status` with `{ "paused": true|false }`; who is doing what now: `GET /v1/live/operators`.

## Outbound campaigns from the CRM

Push leads into a campaign list (see `robottino-campaigns`); results come back with `operator.call_outcome`.

## Tips

- Never expose the API key in the browser: call Robottino from the CRM's server side.
- Idempotency: webhooks may be retried, deduplicate on `Robottino-Event-Id`.
