---
name: turnstile-forms
description: Integrate, verify and audit Cloudflare Turnstile bot protection on web forms built with Cloudflare Workers, Astro, Next.js or Etch Studio. Use when adding Turnstile to a form, adopting an existing widget, debugging failed verifications or reviewing an integration. Covers widget adoption and provisioning, the front-end widget lifecycle, Wrangler secret management and server-side siteverify checks.
---

# Cloudflare Turnstile Integration

A working approach to integrating, auditing and debugging **Cloudflare Turnstile** bot protection on full-stack applications and static sites with backend Workers. It is not an official Cloudflare document: where it disagrees with [Cloudflare's Turnstile documentation](https://developers.cloudflare.com/turnstile/), follow Cloudflare.

---

## 1. Core Principles & Safety Rules

1. **Least-Privilege Secret Handling:**
   - **Never print, echo, or store Turnstile secret keys in plain text** in chat transcripts, git commits, `.env` files committed to repos, or unencrypted scratch artefacts.
   - Use `wrangler secret put` or the host's encrypted secrets store to bind `TURNSTILE_SECRET_KEY` directly to destination runtimes.
2. **Environment & Tools:**
   - Resolve Wrangler from `WRANGLER_BIN` when your agent instructions set it, otherwise use the project's `npx wrangler`:
     ```bash
     WRANGLER_BIN="${WRANGLER_BIN:-npx wrangler}"
     ```
   - Cloudflare Account ID: take it from your agent instructions, or confirm it with `wrangler whoami` before writing secrets or deploying.
3. **Avoid Honeypot Collisions:**
   - **Never combine Turnstile with honeypot fields named `company`, `phone`, `address`, or common profile fields.** Browser autofill and password managers can fill hidden inputs with those names, so a honeypot check silently drops genuine submissions before they're sent.
4. **Pre-Write Manifest Gate:**
   - Before writing secrets or deploying worker/frontend changes, present a summary to the user covering:
     - Target project & Worker name
     - Turnstile site key & mode (`managed`, `non-interactive`, `invisible`)
     - Allowed domain list
     - Bound secret names (`TURNSTILE_SECRET_KEY`)
     - Action name (`data-action="<action>"`)

---

## 2. Decision Gate: Flow A vs Flow B

* **Flow A: Existing Widget Flow** (User supplies a `sitekey`, or the widget already exists in the Cloudflare dashboard):
  - Skip widget creation.
  - Inspect Cloudflare account to validate allowed domains, clearance level, and widget mode.
  - Locate existing secret key or prompt user securely to bind it to destination Workers.
  - Configure frontend widget markup and backend `siteverify`.
* **Flow B: New Widget Provisioning Flow** (No widget exists yet):
  - Lookup Cloudflare account ID.
  - Create widget via Cloudflare API (`POST /client/v4/accounts/{account_id}/challenges/widgets`).
  - Capture sitekey and secret key, bind secret key immediately, and set allowed domains.

---

## 3. Flow A: Existing Widget Adoption (Step-by-Step)

### Step 1: Sitekey Validation
* Site keys usually start with `0x4AAAAAA` (for example `0x4AAAAAAA...`); confirm the key against the widget in the dashboard rather than by its shape.
* Cloudflare's documented test site keys for local development (check the current list in its docs):
  - `1x00000000000000000000AA` (Always passes, visible widget)
  - `2x00000000000000000000AB` (Always blocks, visible widget)
  - `1x00000000000000000000BB` (Always passes, invisible widget)

### Step 2: Metadata Inspection via Cloudflare API / Wrangler
Query the account's existing widgets to verify configuration:
```bash
curl -s -X GET "https://api.cloudflare.com/client/v4/accounts/${CLOUDFLARE_ACCOUNT_ID}/challenges/widgets" \
  -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" | jq '.result[] | select(.sitekey=="<SITEKEY>")'
```
Verify:
* `domains`: Includes production domain, staging domain, preview domains (`*.workers.dev`), and `localhost` (if local testing).
* `mode`: `managed` (a sensible default for general forms), `non-interactive` or `invisible`.
* `clearance_level`: usually `no_clearance` for plain form gating.

### Step 3: Secret Discovery & Binding
1. Check if the destination Worker or project already has `TURNSTILE_SECRET_KEY` bound:
   ```bash
   "$WRANGLER_BIN" secret list --config path/to/wrangler.toml
   ```
2. If the secret exists on another Worker within the same account (or was supplied during setup), bind it directly to the target Worker:
   ```bash
   echo "$SECRET_KEY" | "$WRANGLER_BIN" secret put TURNSTILE_SECRET_KEY --config path/to/wrangler.toml
   ```
3. Support both `TURNSTILE_SECRET_KEY` and `TURNSTILE_SECRET` in runtime code:
   ```javascript
   const turnstileSecret = env.TURNSTILE_SECRET_KEY || env.TURNSTILE_SECRET;
   ```

---

## 4. Front-End Integration

### 1. Head Script
Include the Turnstile script in document `<head>` (or root layout):
```html
<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>
```

### 2. Widget HTML
Place the widget inside `<form>` immediately before the submit button:
```html
<div 
  class="cf-turnstile" 
  data-sitekey="0x4AAAAAA..." 
  data-action="contact" 
  data-theme="dark"
></div>
<span class="form__error" data-error-for="turnstile" aria-live="polite"></span>
```

### 3. Container Dimension Guard (CSS)
Reserve space so the container doesn't collapse before the Turnstile iframe renders (the normal widget is about 65px tall):
```css
.cf-turnstile {
  min-block-size: 65px;
}
```

### 4. Client-Side Lifecycle & Reset Hooks (JavaScript)

Tokens are single-use and expire after 300 seconds (per Cloudflare's docs). Use implicit rendering only for
simple static forms that navigate away. For modal forms, multiple widgets or AJAX
submissions, use **explicit rendering**, retain each form's widget ID, and call
`turnstile.reset(widgetId)` after attempts, validation failures and form resets.
Never reset every widget on the page with an unscoped `turnstile.reset()`.

Load `https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit` once and
wait for its ready callback before rendering. Explicit containers should **not** have
`cf-turnstile`, which is the implicit auto-render selector. For a modal, render on
opening, when the container has dimensions; reuse/reset the widget on reopening.
Keep initialisation idempotent across `astro:after-swap` and scope state to each form.

Example after the API is ready, with `form`, `container`, `submit`, `sitekey` and
`ENDPOINT_URL` supplied by the host integration:

```javascript
let widgetId;
let sending = false;
const resetWidget = () => {
  submit.disabled = true;
  if (widgetId !== undefined) window.turnstile.reset(widgetId);
};
submit.disabled = true;
widgetId = window.turnstile.render(container, {
  sitekey, action: 'contact', size: 'flexible',
  callback: () => { submit.disabled = sending; },
  'expired-callback': resetWidget,
  'error-callback': () => {
    submit.disabled = true;
    showError('turnstile', 'Security check unavailable. Please retry.');
  },
});
form.addEventListener('invalid', resetWidget, true);
form.addEventListener('reset', resetWidget);
form.addEventListener('submit', async (event) => {
  event.preventDefault();
  if (sending) return;
  const body = new FormData(form);
  if (!body.get('cf-turnstile-response')) {
    showError('turnstile', 'Please complete the security check.');
    resetWidget();
    return;
  }
  sending = true;
  submit.disabled = true;
  try {
    const response = await fetch(ENDPOINT_URL, {
      method: 'POST', headers: { Accept: 'application/json' }, body,
      signal: AbortSignal.timeout(25_000),
    });
    const result = await response.json();
    if (response.ok && result.success) {
      form.reset();
      showSuccess('Thanks! Your message has been sent.');
    } else {
      showErrors(result.errors || { form: result.error || 'Unable to send.' });
    }
  } catch {
    showError('form', 'Unable to confirm sending. Check your connection before retrying.');
  } finally {
    sending = false;
    resetWidget();
  }
});
```

The success callback should enable submission; it must not clear the form's success
announcement when the refreshed widget passes. Retain values on failures. Keep a
visible, recoverable message if script/config loading fails. Without the script,
disable protected submission and provide an approved contact alternative.

Public site keys may be supplied at build time or from a same-origin runtime config
endpoint (`Cache-Control: no-store`); neither approach exposes the verification
secret. A runtime endpoint avoids rebuilding static HTML when a public key changes.

---

## 5. Server-Side `siteverify`

Turnstile tokens must be verified server-side against Cloudflare's verification endpoint.

### Verification Settings
* **URL:** `https://challenges.cloudflare.com/turnstile/v0/siteverify`
* **Method:** `POST` (`application/x-www-form-urlencoded`)
* **Timeout:** Set one so a slow response can't hang the request; this example uses 10 seconds (`AbortSignal.timeout(10_000)`).
* **Token length:** Cloudflare documents a maximum token length of 2048 characters, so reject longer values before calling `siteverify` (`400 Bad Request`).
* **Action and Hostname Matching:** Require `outcome.action === expectedAction` and membership in the deployment's explicit allowed hostname set. Reject absent/mismatched values. Do not include localhost in production allowances.

### Example: Cloudflare Worker / Node / Astro

```javascript
const TURNSTILE_VERIFY_URL = 'https://challenges.cloudflare.com/turnstile/v0/siteverify';

/**
 * Verify Cloudflare Turnstile token
 * @param {string} token - The cf-turnstile-response value
 * @param {string} secretKey - Cloudflare Turnstile secret key
 * @param {string} [clientIp] - Client IP from CF-Connecting-IP header
 * @returns {Promise<{ success: boolean, action?: string, errorCodes?: string[] }>}
 */
export async function verifyTurnstile(token, secretKey, clientIp) {
  const cleanToken = String(token || '').trim();
  if (!cleanToken) {
    return { success: false, errorCodes: ['missing-input-response'] };
  }
  if (cleanToken.length > 2048) {
    return { success: false, errorCodes: ['token-too-long'] };
  }

  const body = new URLSearchParams();
  body.append('secret', secretKey);
  body.append('response', cleanToken);
  if (clientIp) {
    body.append('remoteip', clientIp);
  }

  const res = await fetch(TURNSTILE_VERIFY_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    signal: AbortSignal.timeout(10_000),
    body: body.toString(),
  });

  if (!res.ok) {
    return { success: false, errorCodes: [`siteverify-http-${res.status}`] };
  }

  const data = await res.json();
  return {
    success: !!data.success,
    action: data.action,
    cdata: data.cdata,
    hostname: data.hostname,
    errorCodes: data['error-codes'] || [],
  };
}
```

### Handler Guard Pattern

```javascript
// Inside Worker / API Route fetch handler:
const turnstileSecret = env.TURNSTILE_SECRET_KEY || env.TURNSTILE_SECRET;
if (!turnstileSecret) {
  return new Response(JSON.stringify({ success: false, error: 'Turnstile secret not configured.' }), { status: 500 });
}

const clientIp = request.headers.get('CF-Connecting-IP') || '';
const token = payload['cf-turnstile-response'] || payload.turnstileToken;
const expectedAction = 'contact';
const expectedHostnames = new Set(
  String(env.TURNSTILE_HOSTNAMES || '').split(',').map(value => value.trim()).filter(Boolean)
);
let outcome;
try {
  outcome = await verifyTurnstile(token, turnstileSecret, clientIp);
} catch {
  return Response.json({ success: false, error: 'Security verification unavailable.' },
    { status: 503, headers: { 'Cache-Control': 'no-store' } });
}
if (!outcome.success || outcome.action !== expectedAction ||
    !expectedHostnames.has(outcome.hostname)) {
  return Response.json({
    success: false,
    errors: { turnstile: 'Security verification failed or expired. Please try again.' },
  }, { status: 400, headers: { 'Cache-Control': 'no-store' } });
}

// Proceed to email / database processing...
```

---

## 6. End-to-End Verification & Debugging

1. **Live Stream Tail:**
   Run `wrangler tail` on the destination Worker while testing live submissions:
   ```bash
   "$WRANGLER_BIN" tail <WORKER_NAME> --format json
   ```
   `tail` shows only live requests. To read failures after the fact, enable Workers Logs
   (`"observability": { "enabled": true }` in `wrangler.jsonc`) and check the Worker's **Logs**
   tab in the dashboard.
2. **Error Code Matrix (`error-codes` from siteverify):**
   * `missing-input-secret`: Secret key was not sent to `siteverify`.
   * `invalid-input-secret`: Secret key does not exist or is malformed.
   * `missing-input-response`: `response` token was empty.
   * `invalid-input-response`: Token is invalid or has expired.
   * `bad-request`: Request malformed.
   * `timeout-or-duplicate`: Token has already been validated, or has timed out.
   * `internal-error`: Cloudflare-side error; retry the verification.

   Check the current list in Cloudflare's docs before relying on these meanings.
3. **Autofill Check:**
   Test form submissions with browser autofill and a password manager enabled. Ensure no hidden honeypot intercepts the submission before `fetch()` fires.

4. **Submission verification:** Check expiration, retry/reset and retained values after
   failures, then send an authorised test through the real form. Automatic Turnstile
   verification does not require an agent to solve a challenge; if an interactive
   CAPTCHA appears, follow the applicable confirmation/handoff rules. Distinguish
   endpoint success, email-provider acceptance and recipient-confirmed delivery.
