---
name: plane-sync
description: >-
  Read and update issues/tasks in a Plane.so project via its API — list issues and
  their states, move issues between states (e.g. Todo → In Progress → Done), add
  comments explaining what shipped, extract the affected-URL list from an issue's
  description, and verify those URLs against the live site. Use this whenever the
  user wants to "update Plane", "update the flow/board", "mark tasks done", "sync
  our issues", "update task status", reconcile a project tracker with completed
  work, or re-verify tickets against their attached URLs — even if they only paste
  a Plane URL or a token CSV without saying the word "Plane". Also use it to check
  a Plane project's current status.
---

# Plane sync

Update and verify tasks in a Plane.so project from the command line. Built around
`scripts/plane.py`, a curl-backed CLI (details below on why curl).

## What you need first

1. **The issues URL** — the user usually pastes it. Parse the workspace slug and
   project id from it:
   `https://app.plane.so/<workspace>/projects/<project_id>/issues/`
2. **An API key** — either a CSV the user exported from Plane's *Settings →
   Personal access tokens* (it has a `Secret key` column), or a raw token, or the
   `PLANE_API_KEY` env var. Pass the CSV with `--key-file`. **Treat the key as a
   secret**: never print it, echo it, or paste it into a comment or commit.

Set these once as shell vars so every call is short:

```bash
WS=<workspace>; PROJ=<project_id>; KEY=--key-file="/path/to/secret-key.csv"
PLANE="python3 <skills>/plane-sync/scripts/plane.py --workspace $WS --project $PROJ $KEY"
```

## Why curl (important, don't "fix" it back to requests)

Plane's API is behind Cloudflare, which **blocks Python's urllib/requests
user-agent on write requests** (you get `HTTP 403` with `{"error code": 1010}`)
while allowing curl. `plane.py` therefore issues every request through `curl` via
subprocess. If you rewrite it to use `urllib`/`requests`, reads may work but
`PATCH`/`POST` (state changes and comments) will start failing with 403. Keep curl.

## The core workflow

The usual request is "the work is done, update the board to match." Do it in this
order so the update is accurate and traceable:

1. **See the landscape.** List issues and states so you know the exact state names
   and each issue's short id:
   ```bash
   $PLANE states     # e.g. Backlog, Todo, In Progress, Done, Cancelled — with ids
   $PLANE list       # each issue: #<seq> <state> <name>  [N urls]
   ```
2. **Map each issue to reality, honestly.** For every issue decide: fully done →
   the completed state (often `Done`); genuinely partial → the started state (often
   `In Progress`); not begun → leave it. Resist the urge to over-mark: a ticket
   whose action was "do X and claim GBP" is *not* Done if GBP (an external step) is
   still open — that's In Progress. Accurate status is worth more than a green board.
3. **Move states by name** (the CLI resolves the name to its id, and the issue by
   its sequence number or UUID):
   ```bash
   $PLANE set-state --issue 14 --state "Done"
   $PLANE set-state --issue 5  --state "In Progress"
   ```
4. **Leave a comment that explains what actually shipped.** This is what makes the
   board useful later — a teammate reading the ticket should understand the change
   without this conversation. Be specific and self-contained: what you did, the
   numbers, and (if partial) exactly what remains. Plain text or simple HTML both
   work; the script wraps bare text in `<p>`.
   ```bash
   $PLANE comment --issue 14 --text "DONE: added Cache-Control on HTML at server level; removed redundant expires so assets emit one immutable header. Verified live."
   $PLANE comment --issue 5  --text "In progress: switcher + 24 FR titles done. REMAINING: /fr/locations dedup."
   ```

Do steps 3 and 4 together for each issue you touch — the state says *where it is*,
the comment says *why*.

## Verifying against attached URLs

Many issues carry an **Affected URLs** list in their description. When the user
says the tickets "now contain actual URLs" or asks you to re-verify, use those
URLs as the source of truth rather than trusting your own memory of what shipped:

```bash
$PLANE urls --issue 1                              # print the issue's URL list
$PLANE verify-urls --issue 1 --needle "Montreal team"   # GET each (follows redirects), check status + optional on-page string
```

`verify-urls` follows redirects on purpose. A `301` in a raw list is often *not* a
failure — if the audit listed trailing-slash URLs and the site canonicalizes to
no-slash, they correctly redirect to a live `200` page. Following redirects tells
you the real end state. Record the finding as a comment so the verification is on
the record.

## Batch updates

For several issues at once, drive the CLI from a short Python loop so it's one pass
and easy to review — define `{seq: (state, comment)}` and call `set-state` then
`comment` for each. Keep the mapping visible in your message so the user can sanity
-check what you're about to change before (or as) you run it. Report each result
(`HTTP 200`/`201` = success) so failures are obvious.

## Good judgment

- **Don't fabricate completion.** Only mark Done what you've actually verified —
  ideally against the live site or the issue's URLs, not just intent.
- **Comments are the deliverable.** A state change with no explanation ages badly;
  a clear comment makes the tracker trustworthy.
- **Respect the user's manual placements.** If they've moved a ticket to a custom
  state (a review/QA column), don't override it without reason — note status via a
  comment instead.
- **Ignore Plane's default onboarding items** ("Welcome to Plane", "Create
  Projects", etc.) unless asked — they aren't the user's real work.
