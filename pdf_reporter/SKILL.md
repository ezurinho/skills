---
name: PDF_Reporter
description: Generates a branded PDF account report from CRM data. Use when: the user asks for a customer report, account summary, or QBR handout.
argument-hint: "[account-id]"
allowed-tools: Bash(python:*) Read Write
---

# PDF Reporter

When invoked with $ARGUMENTS as the account id:

1. Use the Bash tool to run `python scripts/fetch_crm.py $ARGUMENTS`. The script pulls the last 90 days of deals for the account from the CRM API and writes `deals.json`.
2. Run `python scripts/render_pdf.py deals.json` to build the PDF from the template in `assets/template.html` with the logo in `assets/logo.svg`.
3. Use the Read tool to check the generated `report.pdf`, then present a short summary and the file to the user.

If dependencies are missing, run `scripts/setup.ps1` first.

## Report rules

- Group deals by stage (Prospect, Proposal, Negotiation, Won, Lost).
- Show totals per stage and the overall win rate.
- Never include deals older than 90 days.
