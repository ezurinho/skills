---
name: external-api-calls-and-rate-limits
description: Use when writing code that calls an external HTTP API, sends webhooks, or runs large batches of requests. Covers timeouts, rate limits, bounded parallelism, safe retries, and resuming. Do not use for designing your own endpoints (use multi-user-api-design).
---

# External API Calls and Rate Limits

Scripts that call external APIs often hang without timeouts, trigger `429` bans, repeat writes by accident, or lose progress halfway through a batch.

## Rules

- Set an explicit timeout on every request.
- Read the provider's documented limits and set concurrency from them. If none are documented, start at 5 or fewer parallel requests.
- Share one rate limiter across all workers so they slow down together.
- Retry only temporary failures: `429`, `502`, `503`, `504`, connection errors, and timeouts. Use exponential backoff with jitter, honor `Retry-After`, and set a maximum number of attempts.
- Do not retry other `4xx` errors. Fix the request or report the failure.
- Retry writes only when repeating them is safe. A `POST` that timed out may have succeeded, so send an idempotency key if the API supports one, or check whether the record exists first. Otherwise report the uncertain result.
- Reuse connections. Use one `requests.Session` per thread, because `requests` does not guarantee that a session is thread-safe. In async code, share one `httpx.AsyncClient` or `aiohttp.ClientSession`.
- Save progress in long batches so a rerun skips finished items. Record the failed items and report how many there were.
- Never log API keys, auth headers, or full URLs that contain tokens.

## Example

Bad:
Running `ThreadPoolExecutor(max_workers=200)` over 2,000 URLs with no timeout, retrying `401` forever, and resending a payment `POST` after each timeout.

Good:
```python
thread_state = threading.local()

def get_session():
    if not hasattr(thread_state, "session"):
        thread_state.session = requests.Session()
    return thread_state.session

def fetch(url):
    response = get_session().get(url, timeout=(5, 30))
    response.raise_for_status()
    return response.json()
```
`fetch` runs in `ThreadPoolExecutor(max_workers=5)` behind a shared rate limiter and a capped retry. Finished IDs are saved after each item.
