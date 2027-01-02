---
name: buddyreport
description: Publish HTML reports with the BuddyReport CLI, to documents.buddytools.org or any self-hosted BuddyReport server. Use when a finished task needs a hosted report, when asked to publish, update, list, open, archive or change the visibility of a report, when a headless agent needs a publishing token, or when someone wants to host BuddyReport on their own Cloudflare account.
---

# BuddyReport

`buddyreport` uploads a folder that contains an `index.html` to a BuddyReport server and prints the report URL. On Francesco's Mac the binary is `~/.local/bin/buddyreport`, and the saved server is `https://documents.buddytools.org`. Source: `/Volumes/T6-7/Coding/Personal/BuddyReport`, public at https://github.com/OxFrancesco/BuddyReport.

## Publish

```bash
buddyreport publish ./report --slug beegreat-outbox-20260925 --project BeeGreat
```

- stdout is the report URL and nothing else. Progress goes to stderr. Add `--json` to get the report object instead.
- New reports are private. Pass `--public` only when Francesco asks for a public report. Never change visibility on your own.
- Publishing to an existing slug replaces every file in it and keeps its visibility. Use a new slug unless you mean to update that report.
- Slugs use lowercase letters, numbers and dashes, up to 80 characters. Use `<project>-<topic>-<yyyymmdd>`.
- The title comes from the `<title>` of `index.html`. Override it with `--title`.
- Hidden files and `node_modules` are skipped. Each file can be up to 95 MB.
- Francesco’s reports must include his website logo as the favicon. Add `<link rel="icon" href="https://oddofrancesco.com/favicon.ico" sizes="48x48">`, plus the website’s `favicon-32x32.png` and `favicon-16x16.png` links with their matching PNG sizes in `<head>`. Do this for every generated report unless Francesco requests another icon. The hosted instance enforces this same logo in every HTML report response at `/favicon.ico`, including older reports. Report authors do not need to remember the favicon for hosted pages; keep the links in generated HTML so exported copies also have the logo.
- Use relative links inside the report (`assets/shot.png`, `details/`). The report is served under `/<slug>/`, so links starting with `/` break.

## Other commands

```bash
buddyreport list [--archived] [--json]
buddyreport open <slug> [--print]
buddyreport visibility <slug> public|private
buddyreport archive <slug>
buddyreport unarchive <slug>
buddyreport whoami
```

- `open` signs the browser in with a one-time link when the report is private. `--print` prints that link instead of opening it. It works for owner logins, not agent tokens.
- `archive` hides a report without deleting it.

## Auth

- Check the login with `buddyreport whoami`. If it says you're not signed in, ask Francesco to run `buddyreport login`.
- Agents on other machines need two variables: `BUDDYREPORT_URL` (the server) and `BUDDYREPORT_TOKEN`. Francesco creates tokens with `buddyreport token create <name>` and revokes them with `buddyreport token revoke <id>`. Agent tokens can publish and change visibility but can't manage tokens or open private reports.
- Never print a token, log it or write it into a repository.
- A failed command exits with code 1 and explains the problem on stderr.

## Hosting a new server

`buddyreport setup` deploys BuddyReport to the Cloudflare account Wrangler is signed in to: an R2 bucket, a D1 database and the Worker on workers.dev, or on `--domain`. It is safe to run again to upgrade.

## After publishing

Send the URL to Francesco on Telegram with the `telegram-notify` skill.
