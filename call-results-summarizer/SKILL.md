---
name: call-results-summarizer
description: Reads a leadloop event or lead CSV and writes a short Markdown report. It shows the funnel by status, contact and call rates, the best call hours and a list of clear next actions.
summary: Turn raw leadloop status or event rows into a funnel report with next actions.
version: 1.0.0
tags: [sales, reporting, analytics, leadloop, csv]
keywords: [call results, funnel report, lead status, event csv, leadloop]
use_cases: [summarize call outcomes, find where leads drop off, plan the next follow-up batch]
---

# Call results summarizer

Use this skill when the user has a leadloop export (leads with statuses, or event rows with timestamps) and wants a clear report.

## What it does

The script reads a CSV with either shape:

**Lead rows:** `status` column with values from leadloop: `new`, `bad_data`, `contacted`, `called`, `interested`, `not_interested`, `do_not_call`. Optional `email`, `phone`, `updated_at`.

**Event rows:** `event` column such as `imported`, `cleaned`, `email_sent`, `sms_sent`, `call_started`, `call_answered`, `call_result`, plus optional `status`, `timestamp`.

It then writes a Markdown report with:

1. Total rows and unique contacts (by email or phone).
2. Funnel counts by status or by event.
3. Contact rate and answer rate as percentages.
4. Best 3 hours for calls, based on `call_answered` or `call_result` events if timestamps exist.
5. Next actions: who to follow up, what to clean, and how many do-not-call leads to exclude.

## Rules

- Use only the data in the file. Do not add numbers that are not there.
- If a timestamp column is missing, skip the hours section and say so.
- Never include emails or phone numbers in the report except counts. This keeps the report safe to share.
- Do not send anything. This skill only writes the report file.

## Steps

1. Ask the user for the CSV path if it is not clear.
2. Run:

```bash
python summarize_results.py --input events.csv --output results_report.md
```

3. Show the user the Markdown report. Read out the top 3 next actions.

## Options

| Option | Meaning |
|--------|---------|
| `--input` | Events or leads CSV (required) |
| `--output` | Markdown report to write (required) |
| `--status-col` | Status column name (default `status`) |
| `--event-col` | Event column name (default `event`) |
| `--time-col` | Timestamp column name (default `timestamp` or `updated_at`) |
| `--contacted-statuses` | Comma list counted as contacted (default `contacted,called,interested,not_interested,do_not_call`) |
| `--answered-events` | Comma list counted as answered (default `call_answered,call_result`) |

## Example

Input `events.csv`:

```csv
lead_id,event,status,timestamp,email,phone
1,imported,new,2026-12-23T09:00:00Z,ada@example.com,+2348035550101
1,email_sent,contacted,2026-12-23T10:00:00Z,ada@example.com,+2348035550101
2,call_started,called,2026-12-23T11:00:00Z,tunde@example.org,+2348065550102
2,call_answered,called,2026-12-23T11:01:00Z,tunde@example.org,+2348065550102
```

The report shows 2 leads, 1 contact, 1 answered call, and next actions.
