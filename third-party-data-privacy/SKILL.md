---
name: third-party-data-privacy
description: Prevents sensitive data (PII, biometric data, financial data, health data, credentials) from leaking to third-party APIs and LLMs — including calls made by Claude itself during a task. Use this skill whenever code sends data to an external API, SDK, or LLM (OpenAI, DeepSeek, Anthropic, analytics, error trackers, logging services, webhooks); whenever a prompt or payload is being built that includes user records; whenever reviewing or writing integration code for third-party services; and whenever the user mentions "data leak", "PII", "privacy", "compliance", "POPIA", "GDPR", "sensitive data", "redact", "anonymize", or "third-party API" in the context of code or system design. Trigger even if the user doesn't say "privacy" explicitly — e.g. "send this user data to the OpenAI API", "log the request payload", "call the DeepSeek endpoint with the form submission" are all data-flow tasks this skill should review before code is written or executed.
---

# Third-Party Data Privacy Guard

Stops sensitive data from silently crossing a trust boundary into a third-party
API, SDK, or LLM. The core failure mode this skill defends against: a
developer (or Claude, acting on the developer's behalf) wires up a call to an
external service and, without meaning to, includes a field that shouldn't
leave the system — a national ID number, a face embedding, a bank account
number, a raw email body, an API key in a log line.

This is a **general-purpose** skill — apply the same discipline regardless of
stack, but calibrate to what "third party" means in context: LLM APIs
(OpenAI, DeepSeek, Anthropic, Gemini), analytics/telemetry (Sentry, PostHog,
Mixpanel), logging/observability (Datadog, LogRocket), and any outbound
webhook or SDK call.

## When to actually stop and use this

Not every external call needs a full review. Use judgement:

- **Always check**: any payload built from user-submitted or user-record data
  (form data, DB rows, uploaded files, session data) that gets sent to an LLM
  prompt, an analytics event, a log statement, or a third-party SDK call.
- **Skip the full workflow**: calls that only ever carry data the third party
  is contractually meant to hold (e.g. a payment processor SDK receiving card
  data through its own PCI-compliant field, using their prescribed method) —
  but still worth a quick sanity check that nothing extra is attached.
- **Especially scrutinize**: LLM prompts. It's easy to paste a whole DB row,
  a full form submission, or an uploaded document into a prompt "just to be
  safe" or "for context" — this is the single most common leak vector in
  LLM-integrated apps, because prompts don't look like code that "sends
  data" the way an HTTP call obviously does.

## Workflow

### 1. Classify the data before it moves

Before writing or approving any call that sends data externally, identify
every field in the outbound payload and classify it. Read
`references/data-categories.md` for the full classification table
(identity, biometric, financial, health, credentials, behavioral) — it also
covers South Africa's POPIA and, where relevant, GDPR, since those set the
bar for what counts as sensitive.

Quick gut-check questions:
- Would this field alone or combined with others identify a specific person?
- Is it biometric, health, financial, or a government ID number?
- Would the data subject be surprised or upset to learn this left the system?

If yes to any — it needs handling before it goes out, not after.

### 2. Minimize before you send

Default to the smallest payload that accomplishes the task:

- **Field allowlisting, not blocklisting.** Explicitly select the fields the
  third party needs; never pass a whole object/row through and hope nothing
  sensitive is in it. Blocklists rot as schemas change; allowlists fail safe.
- **For LLM prompts specifically**: summarize or template instead of pasting
  raw records. "Attendee checked in at 09:14" beats forwarding the full
  attendance row with a face-embedding vector and ID number attached.
- **Strip before, not after.** Redact/transform in the code that builds the
  payload — not as a downstream cleanup step that's easy to forget to call.
- **Biometric data (face embeddings, fingerprints) should generally never
  leave the system that captured it** unless the third party is the
  specific, contracted processor for that biometric function and you have a
  lawful basis. Route biometric matching through on-device or
  self-hosted inference where at all possible instead of a general-purpose
  third-party API.

### 3. Transform what must be identifiable-adjacent

When some signal is genuinely needed but the raw identifier isn't:
- **Pseudonymize**: swap the real ID for a stable per-record token so
  downstream analytics can still group by "user" without knowing who it is.
- **Hash + salt** identifiers you need to match later, never send raw.
- **Truncate/generalize**: birthdate → age band, address → city, timestamp →
  date only, where precision isn't the point.
- **Never put pseudonymization/hash keys in the same payload as the data
  they protect** — that defeats the purpose.

### 4. Scan the actual payload before it ships

Don't just reason about it — check it. Use
`scripts/scan_for_pii.py` against the literal object/string that's about to
be sent (a JSON payload, a prompt string, a log line) to catch what manual
review misses: emails, phone numbers, SA ID numbers, credit card numbers,
common credential/secret patterns (API keys, tokens, connection strings).

```bash
python3 scripts/scan_for_pii.py --stdin < payload.json
# or
python3 scripts/scan_for_pii.py --file path/to/payload.json
```

Treat any hit as a hard stop: fix the payload builder, don't just delete the
flagged value from this one instance.

### 5. Check the destination, not just the payload

The same field can be fine to send to one third party and not another.
Before finalizing, confirm:
- Does this provider offer zero data retention / no-training-on-inputs, or
  does it store and potentially train on what you send? (This matters a lot
  for LLM APIs — see the DeepSeek data-handling discussion pattern: free
  consumer tiers and unofficial free-hosted mirrors are the least trustworthy
  destination for anything sensitive; paid tiers with an explicit ZDR
  agreement, or self-hosting, are the safe end of the spectrum.)
- Is the data leaving the country/region in a way that conflicts with POPIA
  or GDPR data-residency expectations for this data subject?
- Is there a data processing agreement in place, or is this an ad-hoc call to
  a public API with no contractual backing?

If the destination is a free tier, an unofficial mirror, or has undocumented
retention terms, that alone should downgrade what's allowed to be sent —
regardless of how well-minimized the payload is.

### 6. Logging and error tracking are third parties too

The most common accidental leak isn't the main API call — it's the
`console.log`, the error tracker breadcrumb, or the request/response logger
that captures the *entire* payload for debugging, including the fields that
were carefully minimized for the real call. When reviewing code:
- Check what error trackers (Sentry etc.) capture by default — request
  bodies and headers often go in whole unless explicitly scrubbed.
- Check logging middleware for full request/response logging in
  non-production and production alike.
- Apply the same allowlist discipline to what gets logged as to what gets
  sent to the primary third party.

## Output expectations

When this skill is invoked during code review or code generation:
1. State plainly which fields in the payload are sensitive and why.
2. Show the minimized/redacted version of the payload or prompt.
3. If a scan flagged something, show the flag and the fix, not just the fix.
4. If a destination looks unsuitable for the data's sensitivity, say so
   explicitly and suggest an alternative (paid ZDR tier, self-hosted model,
   on-device processing) rather than silently proceeding.

Don't be performative about it — a two-line "these three fields are PII,
here's the trimmed payload" is more useful than a lecture. Match the depth of
review to the sensitivity of the data actually in play.

## Reference files

- `references/data-categories.md` — classification table for identity,
  biometric, financial, health, credential, and behavioral data, plus a
  POPIA/GDPR quick-reference on what triggers extra obligations.
- `scripts/scan_for_pii.py` — regex-based scanner for common PII/secret
  patterns in a payload, prompt string, or log line before it ships.
