---
name: jev-wp-runtime
description: "Use when calling Jev from WordPress or PHP: copying the dependency-free REST client, caching a Jev answer in a transient, adding a WP-CLI command or a REST route that asks Jev, or batching Jev calls through WP-Cron or Action Scheduler. Load this before wiring Jev into a plugin, a theme, or any PHP codebase with no Node or Python runtime beside it."
metadata:
  group: wordpress
  wave: 1
  requires: [jev-core]
---

# Calling Jev from WordPress

TypeSafe ships an SDK for Python and one for JavaScript. Neither runs
inside PHP, and WordPress is PHP. `templates/class-jev-client.php` is the
dependency-free stand-in: it calls `wp_remote_post` directly, needs no
Composer package, and drops into a plugin or a theme unchanged.
`templates/jev-runtime.php` builds on it with a WP-CLI command, a REST
route, and a scheduled batch hook, so a site does not have to write that
wiring itself.

## Drop the client into a plugin or theme

Copy `templates/class-jev-client.php` in unchanged. It defines 2 classes:

- `Jev_Client`, constructed with `api_key`, `model`, `ttl`, and an optional
  `transport`. `ask( $state, array $questions )` returns the decoded
  response, `['model' => ..., 'answers' => ..., 'usage' => ...]`, or a
  `WP_Error`. `cache_key( $state, array $questions )` returns the same
  64-character SHA-256 hex digest the `jev-eval` skill's fixture contract
  defines for a cassette key, so a transient entry and a recorded fixture
  are interchangeable.
- `Jev_Questions`, with `choice()`, `score()`, and `noul()` builders that
  return the plain array shape the API accepts. See
  `skills/foundation/jev-core/SKILL.md` for how to pick between the 3.

```php
require_once __DIR__ . '/class-jev-client.php';

$client = new Jev_Client( [ 'model' => 'jev-latest' ] );
$result = $client->ask(
	[ 'ticket' => [ 'body' => $ticket_body ] ],
	[ 'category' => Jev_Questions::choice( 'Which subject does the ticket concern?', [ 'billing' => 'Charges and refunds.', 'technical' => 'Errors and outages.' ] ) ]
);

if ( is_wp_error( $result ) ) {
	// Handle jev_missing_key, jev_http_<code>, jev_bad_json, or jev_bad_shape.
} else {
	$category = $result['answers']['category']['choice'];
}
```

## State, questions, and PHP's 1 array type

JSON has 2 container shapes, a map and a list; PHP has 1 array type for
both. `['a', 'b']` and `['0' => 'a', '1' => 'b']` are the same PHP value,
so `state` and a question's `criteria` can only stay unambiguous if this
class settles the question by rule, not by guessing from an array's keys.

`Jev_Client` treats an array as a list when it is empty, or when its keys
are exactly 0, 1, 2, ... in order; every other array is a map, its keys
sorted. Pass a real PHP object, `(object) [...]`, anywhere you mean a map
that is empty or keyed 0, 1, 2, ...; an empty tag list or an empty query
result, the far more common case in WordPress code, is what an empty
array means instead. `Jev_Questions::choice()` is the 1 place this rule
does not apply: `criteria` there is always a map, by the question's own
`type`, however its keys look, including a rating scale authored as
`choice($instructions, ['0' => 'one star', '1' => 'two star', ...])`,
which arrives at the service as `{"0": "one star", "1": "two star", ...}`
correctly, not as a bare list that has silently dropped its keys.

An object nested anywhere inside `state`, for example each row
`$wpdb->get_results()` returns in its default object mode, is walked and
canonicalised the same as a map, at every depth, not only the top.
`answers` in the response is read the same way, so an answer keyed "0"
and "1" in sequence, exactly the shape a batch of Choice answers can
legitimately take, is never mistaken for a list either.

`state` must itself be a container, an array or an object, never a bare
scalar or `null`: `ask()` refuses either with a `jev_bad_state` error
rather than inventing a value, since PHP's own `(object)` cast on a
scalar would otherwise silently invent a property named `scalar` to hold
it. `questions` cannot hit this case; its `array` type hint refuses
anything else before `ask()` or `cache_key()` even runs.

One limitation this class does not remove: `ask()`'s return value is a
plain PHP array, so a nested empty JSON object elsewhere in the response,
most often an empty `usage`, cannot be told apart from an empty list once
it is inside that array. `{"usage": {}}` and `{"usage": []}` both come
back as `'usage' => []`. Nothing in this skill reads a nested empty
`usage`, so this is a documented limit, not a bug to work around.

## Key storage

`Jev_Client` resolves the key in this order: an explicit `api_key`
argument, then the `JEV_API_KEY` constant, then the `jev_api_key` option.
Prefer the constant, set in `wp-config.php`:

```php
define( 'JEV_API_KEY', 'sk-...' );
```

A constant lives outside the database. An option does not: `jev_api_key`
stored with `update_option` is readable by any administrator through
wp-admin, and by any plugin that reads options wholesale. Reach for the
option only when a multisite network genuinely needs a different key per
site and a constant cannot express that.

## The transient cache

A successful `ask()` call is cached under `cache_key()` with
`set_transient( $key, $result, $ttl )`, `$ttl` defaulting to 3600 seconds.
A second call with the same model, state, and questions is served from
that transient without a second request. No failure is ever cached: a
`WP_Error` of any kind never reaches `set_transient`, because a cached
error would persist a transient fault, a bad question, a rate limit, an
outage, for the whole of `ttl`, which is worse than asking again.

Shorten `ttl` for a question asked about content an editor changes often,
for example a draft post's category while it is still being edited. A
long `ttl` on volatile content serves a stale answer for hours after the
content it judged has already changed.

## Batching with Action Scheduler

`jev_runtime_schedule_ask( $state, $questions )` in `jev-runtime.php`
prefers Action Scheduler, through `as_enqueue_async_action`, when it is
loaded, falling back to a single `wp_schedule_single_event` otherwise.
Prefer Action Scheduler wherever it is available, typically because
WooCommerce or a similar plugin already loaded it: it runs on its own
near-immediate loop, retries a failed action, and shows the job under
Tools > Scheduled Actions. Plain WP-Cron only fires on incoming site
traffic, so a job queued on a quiet site can sit for hours before anything
runs it; the fallback exists so the job still runs eventually, not because
it is a substitute worth choosing on a busy site.

The scheduled callback fires 2 action hooks, `jev_runtime_ask_succeeded`
and `jev_runtime_ask_failed`, and stops there: this scaffold delivers the
answer, it does not decide where an answer belongs in your data model.
Hook one of them to write the result to post meta, a custom table, or
wherever the caller's own schema puts it.

## WP-CLI and REST

`wp jev ask --questions=<file> --state=<file>` reads both files as JSON,
asks Jev, and prints the answer. `--questions` accepts either the bare
question map or the `jev-eval` `questions.json` shape, so a fixture set's
own file works unchanged.

`POST /wp-json/jev/v1/ask` takes `state` and `questions` in the request
body and returns the same decoded response `ask()` does. The route is
guarded by a capability check, `manage_options` by default and filterable
through `jev_runtime_capability`, and by the standard `X-WP-Nonce` header;
a request failing either check never reaches `Jev_Client`.

## Do not

- Put the key in the `jev_api_key` option with no reason. It is readable
  by any administrator; use the `JEV_API_KEY` constant unless a specific
  per-site need forces the option.
- Call Jev inside a synchronous page render. A visitor waits on the full
  round trip, including a cache miss's network latency; schedule the call
  instead, through `jev_runtime_schedule_ask`, and render the cached
  answer on the next load.
- Cache an answer for content an editor changes often with the default
  `ttl`. Shorten it, or skip the cache for that question entirely.
- Trust comment or form text as anything but untrusted `state`. Text a
  site visitor submitted can carry instructions aimed at Jev, and Jev does
  not ignore them by default; see `jev-core`'s state rules.
- Pass a numeric-looking value through as a string without deciding
  whether it should be one. `"3"` and `3` hash and transmit differently,
  and a query argument, a form post, and a WP-CLI argument are always
  strings, whatever the field means. Cast deliberately, in code, rather
  than leaving Jev to guess which one you meant.

## Related skills

- `jev-core` for the primitives, the state rules, and the 32k/64k budget.
- `jev-eval` for the fixture contract this skill's cache key matches
  exactly, so a transient entry and a recorded fixture stay
  interchangeable.
