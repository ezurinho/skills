---
name: aegis-quota
description: "Use when the user asks limit, quota, remaining usage, usage windows, how much subscription is left, or before choosing which model/pool to delegate work to. Shows Claude and Codex subscription usage windows in one screen where sources exist, plus a local OpenCode session ledger, and never treats unknown/stale data as empty. Triggers: limit, quota, kota, kalan hak, usage, subscription usage."
version: 1.0.0
author: aegis
triggers:
  - "limit"
  - "quota"
  - "usage"
  - "remaining usage"
  - "kota"
  - "kalan hak"
  - "kullanim"
  - "subscription usage"
---

# aegis-quota

Show subscription usage windows (Claude, Codex) in one screen and, when present, a local OpenCode session-usage ledger. Bundled `scripts/quota.py` is stdlib-only Python 3.11+ and cross-platform.

## Run

Resolve the script from this skill directory (never hardcode an absolute path):

```bash
python "<skill-dir>/scripts/quota.py" --color always
python "<skill-dir>/scripts/quota.py" --json
```

Useful flags:

| Flag | Purpose |
|---|---|
| `--json` | machine-readable output for routing decisions |
| `--color auto\|always\|never` | color control |
| `--claude-observation PATH` | fresh local observation JSON (see `references/sources.md`) |
| `--codex-account ID` | select one CodexBar account when multiple exist |
| `--no-live` | never call the Claude usage endpoint |
| `--no-opencode` | skip the local OpenCode ledger |
| `--home PATH` | override home directory (tests/fixtures) |
| `--max-age-minutes N` | staleness threshold (default 45) |

Show the output verbatim before summarizing it — do not paraphrase the numbers.

A source/window marked stale, expired, `live fetch failed`, or `UNKNOWN` is **unknown, not empty**. Do not treat its percentage as current.

## Acting on it

Each window has its own wall; the reset time matters as much as the percentage.

| Reading | Do |
|---|---|
| Both windows of a pool clear (valid, not stale, not expired) | Use the pool normally. Don't hedge or narrate the number. |
| A window within ~5 points of full | Narrow the work: fewer parallel jobs, cheapest model that can carry it, sequential. Say the number once. |
| 5-hour window at the wall and resets within ~30 min | Wait for the reset instead of starting a long run that will be cut in half. |
| Weekly window at the wall | It won't come back for days: hand the work to the other pool only if both of its windows are valid and clear; otherwise keep it in the main loop or queue it. |
| Both pools at a wall, or any binding window unknown | Delegate nothing. Report both numbers and ask. |
| `opencode` ledger | Local session estimate only — **not** a subscription quota. Never use it as a rate-limit signal for Claude/Codex. |

The fullest *valid* window in each pool is binding (e.g., 12% 5-hour next to an exhausted weekly window means the pool is exhausted). Keep a few percent in reserve for end-of-session handoff notes/summaries.

## Sources, in order

- **Claude**: live `https://api.anthropic.com/api/oauth/usage` using the OAuth token in `~/.claude/.credentials.json` (never logged or written; redirects refused) → optional `--claude-observation PATH` → `~/.claude.json` cache (`cachedUsageUtilization`, only refreshed by an interactive `/usage`, can be hours stale).
- **Codex**: CodexBar local cache (`%APPDATA%/CodexBar/codex-accounts/snapshots.json` on Windows, `~/Library/Application Support/CodexBar/...` on macOS, `$XDG_CONFIG_HOME/CodexBar/...` on Linux) → newest dated core `rate_limits` event in up to 40 recent files under `$CODEX_HOME/sessions/**/*.jsonl` (`~/.codex` default). File mtime bounds the search only; the event's own timestamp determines measurement time. Malformed trailing lines don't erase the last valid event; a newer empty measurement stays unknown.
- **OpenCode**: read-only aggregate of `~/.local/share/opencode/opencode.db` (`session_v2` or `session`): session count, cost, tokens (input/output/cache) for 24h and 7-day, top models. Skips silently if the DB is absent or incompatible.

CodexBar caches are not live fetches: older than 45 minutes, future-dated, undated or expired measurements are unknown. `limitReached` sentinels and `error` records contain no trustworthy percentages. Multiple accounts require `--codex-account ID` using the ID from the snapshot file; records from different accounts are never combined, and an unavailable selected account does not fall through to unscoped session data.

The Claude live path supports the credentials JSON file, not macOS Keychain-only credentials; in that case it falls back to observations/cache with a warning. The script never logs tokens or follows authenticated HTTP redirects.

Full source formats, observation schema and security notes: `references/sources.md`.

## Verification

```bash
python "<skill-dir>/scripts/quota.py" --home "<fixture-home>" --no-live --no-opencode --json
python "<skill-dir>/scripts/quota.py" --color never
```

Quick fixture check: create a temp home with `AppData/Roaming/CodexBar/codex-accounts/snapshots.json` and `.claude.json` (`cachedUsageUtilization`) and assert the JSON shows both windows; then age the timestamp past 45m and assert `stale: true`.

## Common mistakes

- Treating an expired/stale window percentage as live quota.
- Using the OpenCode ledger as a subscription rate-limit indicator.
- Selecting a Codex account by guessing; copy the exact ID from the snapshot file.
- Pasting tokens or credential file contents into the conversation — never needed; the script handles them locally.
