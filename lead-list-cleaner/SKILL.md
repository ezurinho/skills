---
name: lead-list-cleaner
description: Cleans a lead list CSV for leadloop or any outreach tool. Checks email and phone format, turns phones into E.164, removes duplicate rows, flags bad rows, and writes a clean CSV plus a short report.
summary: Clean and de-duplicate a lead CSV, with E.164 phone numbers and a quality report.
version: 1.0.0
tags: [sales, lead-gen, data-cleaning, csv, leadloop]
keywords: [clean leads, dedupe leads, e164 phone, csv cleaning, lead list]
use_cases: [prepare a lead CSV for import, remove duplicate leads, find bad emails and phone numbers]
---

# Lead list cleaner

Use this skill when the user has a CSV of leads and wants a clean file for import into leadloop or another outreach tool.

## What it does

1. Reads the CSV from `--input`.
2. Finds the email and phone columns by common header names (or uses `--email-col` and `--phone-col`).
3. Checks each email format and turns each phone into E.164 format (`+` and digits only).
4. Flags bad rows in a `bad_reason` column and removes exact duplicate rows.
5. Writes the clean rows to `--output` and a JSON report to `--report`.

## Rules

- A row with no valid email and no valid phone is moved to the bad rows list in the report.
- A row with a valid email or a valid phone stays in the clean file.
- Duplicates are found by the same email or the same phone. The first row wins; later ones move to `duplicates_removed` in the report.
- The script never guesses country codes. If `--default-country-code` is given (for example `234` for Nigeria), numbers without `+` or `00` get that code. If it is not given, such numbers are marked bad with reason `phone_no_country_code`.
- The script only reads and writes local files. It never sends data anywhere.

## Steps

1. Ask the user for the CSV path if it is not clear.
2. Run the script:

```bash
python clean_leads.py --input raw_leads.csv --output clean_leads.csv --report clean_report.json --default-country-code 234
```

3. Read `clean_report.json` and tell the user:
   - how many rows went in and how many are clean,
   - how many duplicates were removed,
   - the top bad reasons and how to fix them,
   - the first 5 rows of the clean file as a small table.
4. If the user wants only the clean file, give the path to `--output`.

## Options

| Option | Meaning |
|--------|---------|
| `--input` | Source CSV (required) |
| `--output` | Clean CSV to write (required) |
| `--report` | JSON report to write (optional) |
| `--email-col` | Name of the email column (optional) |
| `--phone-col` | Name of the phone column (optional) |
| `--default-country-code` | Digits to add to local numbers, for example `234` |

## Limits

- Valid email means one `@`, a dot in the domain, and no spaces. It does not prove the mailbox exists.
- Valid phone means 8 to 15 digits after the E.164 step.
- Very large files (over 200,000 rows) should be split first.

## Example prompt

> Clean `raw_leads.csv` with the lead list cleaner skill. Use Nigeria (+234) for local numbers and tell me what you removed.
