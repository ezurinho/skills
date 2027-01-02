---
name: robottino-webhooks
description: Receive Robottino phone system events (calls inbound, answered, missed, ended, queue abandon/timeout, operator login/pause/outcome, IVR keys, callbacks, WhatsApp messages) with webhooks, verify the Robottino-Signature header, and build a receiver endpoint. Use when integrating real-time call events into a CRM, helpdesk, database or automation.
---

# Robottino webhooks

Robottino calls the customer's HTTPS endpoint when something happens. Webhooks are created in the portal
(**Integrazioni › Webhook**): URL, method, events, optional filters (queues, operators, numbers, IVR menus), extra headers
and an optional body template. Each webhook has its own **signing secret**, shown in the portal.

## Events

- Calls: `call.inbound`, `call.ended`, `call.missed`, `call.limit_reached`
- Queues: `queue.call_inbound`, `queue.call_answered`, `queue.call_abandoned`, `queue.call_timeout`, `queue.call_full`
- Operators: `operator.login`, `operator.logout`, `operator.pause`, `operator.available`, `operator.call_ringing`,
  `operator.call_answer`, `operator.call_missed`, `operator.call_outbound`, `operator.call_outbound_answered`,
  `operator.call_transferred`, `operator.call_outcome`, `operator.call_conversion`
- IVR: `ivr.call_inbound`, `ivr.button_pressed`, `ivr.no_input`
- Others: `feedback.completed`, `callback.requested`, `chat.admin_message`, `whatsapp.message`,
  `whatsapp.template_status`, `user.login`, `user.export`, `advertising.*`

The payload carries objects such as `event`, `client`, `call`, `contact`, `queue`, `operator`, `outcome`, `ivr`
(which ones depends on the event; the portal shows an example payload for each event). Operators can have custom
key-value fields (e.g. their CRM id), delivered inside the `operator` object.

## Headers sent

- `Robottino-Event`: the event name, e.g. `queue.call_answered`
- `Robottino-Event-Id`: unique id of the event (use it to ignore duplicates: deliveries are retried on failure)
- `Robottino-Signature`: `t=<unix seconds>,v1=<hex>`
- `User-Agent: Robottino-Webhooks/1.0`, `Content-Type: application/json` (unless the webhook sets its own)

## Verifying the signature

`v1` is the HMAC-SHA256, keyed with the webhook's signing secret, of the string `"<t>.<raw request body>"`.
Compare in constant time and reject old timestamps (e.g. more than 5 minutes) to stop replays.

```js
import crypto from 'node:crypto';

export function verifyRobottino(rawBody, header, secret, toleranceSec = 300) {
  const parts = Object.fromEntries(header.split(',').map((p) => p.split('=')));
  const t = Number(parts.t);
  if (!t || Math.abs(Date.now() / 1000 - t) > toleranceSec) return false;
  const expected = crypto.createHmac('sha256', secret).update(`${t}.${rawBody}`).digest('hex');
  const got = Buffer.from(parts.v1 ?? '', 'hex');
  const want = Buffer.from(expected, 'hex');
  return got.length === want.length && crypto.timingSafeEqual(got, want);
}
```

Use the **raw** body bytes as received (not re-serialized JSON).

## Receiver checklist

1. Answer `2xx` quickly (within a few seconds); do heavy work asynchronously.
2. Deduplicate on `Robottino-Event-Id`.
3. Verify the signature before trusting the payload.
4. Store the secret in an environment variable.
5. For more data about a call after the event, call `GET /v1/calls/{id}` with an API key (see `robottino-api`).
