---
name: robottino-call-audio
description: Stream the live audio of a Robottino call over WebSocket (/v1/calls/{id}/audio) - both sides apart (customer and company tracks), mu-law or PCM16 at 8 kHz - for real-time transcription, AI assistants, sentiment or compliance. Use when building anything that needs to hear a call while it happens.
---

# Live call audio

Endpoint: `wss://api.robottino.ai/v1/calls/{id}/audio?format=ulaw|pcm16` with `Authorization: Bearer <key>` (a wholesale
key adds `X-Customer-Id`). `{id}` is the call id (from webhooks, `GET /v1/live/calls` or `GET /v1/calls`).

## Protocol

1. The first message is text JSON:
   `{ "type": "start", "callId", "format", "sampleRate": 8000, "tracks": { "0": "customer", "1": "company" } }`
2. Then binary messages of about 100 ms each: **first byte = track** (`0` what the customer says, `1` what the customer
   hears: operator, voice menu, music on hold), the rest is audio in the chosen format (`ulaw` 8-bit mu-law, or `pcm16`
   16-bit little-endian), mono, 8000 Hz.
3. At the end: `{ "type": "end", "reason": "callEnded" }`, then close code `1000`.

## Close codes

`4401` missing/invalid key, `4403` key kind not allowed, `4400` invalid id or format, `4404` call not found or ended
(or, with a wholesale key, X-Customer-Id missing / not your customer), `4409` no outside line to listen to (e.g.
between two operators), `4429` more than 20 calls at once with one key, `4503`/`1011` audio did not arrive (retry).

Several connections to the same call share one stream; it stops when the last one closes.

## Example (Node)

```js
import WebSocket from 'ws';

const ws = new WebSocket(`wss://api.robottino.ai/v1/calls/${callId}/audio?format=pcm16`, {
  headers: { Authorization: `Bearer ${process.env.ROBOTTINO_TOKEN}` },
});
ws.on('message', (data, isBinary) => {
  if (!isBinary) return console.log(JSON.parse(data.toString()));
  const track = data[0] === 0 ? 'customer' : 'company';
  const pcm = data.subarray(1); // 16-bit LE, 8 kHz mono
  // feed pcm to a speech-to-text stream per track
});
```

Start streaming when a call is answered: subscribe a webhook to `operator.call_answer` or `queue.call_answered`.
