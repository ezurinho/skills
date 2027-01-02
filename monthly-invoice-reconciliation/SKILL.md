---
name: monthly-invoice-reconciliation
description: "Reconcile monthly accounting documents for a Polish business: bank debits versus KSeF purchase invoices and local files, missing-document status, and an outside-KSeF pack for the accountant. Use for requests to reconcile a month, check missing invoices, validate prior-month documents, or prepare accounting files."
---

# Monthly Invoice Reconciliation

Build an auditable monthly reconciliation pack from bank statements, KSeF metadata, and local documents. Prefer an explicit unresolved status over a match based only on amount or timing.

This workflow supports accounting preparation in Poland. It does not replace tax or accounting advice; route ambiguous classifications and buyer mismatches to the user's accountant.

## Establish Scope

Before searching or downloading anything:

1. Establish the legal entity and its NIP from authoritative task context and source documents.
2. Establish the accounting month and all bank or payment accounts in scope, including foreign-currency accounts.
3. Record explicit exclusions without broadening them.
4. Keep every entity strictly separate. Never reuse a document, KSeF record, payment profile, or invoice from another entity.

A usable invoice match requires buyer identity first, followed by accounting period, supplier and invoice identity, amount, currency, and relevant dates. An account login, delivery address, similar company name, or matching amount is insufficient evidence.

Never edit or regenerate buyer identity, NIP, invoice number, date, or amount in an official document. Preserve mismatched documents and mark them for accounting review.

## Gather Evidence

Infer available inputs from the prompt and working folder before asking: current and adjacent month folders, bank statements, local invoices, and authorized KSeF, mail, or vendor-portal access.

Use these sources:

1. **Bank debits** — include every cost-side debit from every in-scope account and currency. Prefer structured CSV, XLSX, or XML over PDF. Preserve both original and settlement currency amounts for card payments. Exclude revenue inflows from cost rows.
2. **KSeF** — treat KSeF as read-only. Query purchase-invoice metadata for the verified buyer context, including the previous-month boundary where relevant. If access is unavailable, state the limitation.
3. **Local documents** — check the analyzed month first, then adjacent months when a payment reference or service period justifies it.
4. **Authorized mail and vendor portals** — use only to resolve remaining gaps. Verify buyer, period, invoice identity, amount, and currency before copying a document.

Do not download KSeF source documents merely to prove status unless requested. Check response content type: never label XML as PDF or place KSeF XML in the outside-KSeF pack.

For marketplaces, aggregators, refunds, instalments, and prepaid balances, reconcile the complete allocation. Leave the row unresolved unless the components and dates explain the bank debit.

## Produce the Status Report

Create this file in the analyzed month folder:

```text
status_faktur_[month]_[year].md
```

Use a lowercase Polish month name in the filename, for example `status_faktur_maj_2026.md`.

Use exactly these statuses:

- `KSEF` — verified invoice is available in KSeF.
- `✓` — verified local document exists, or evidence supports that no supplier invoice belongs in the pack.
- `X` — missing or requires verification.

Use this structure:

```markdown
# Invoice status — [month year]

| Status | Date | Amount | Counterparty / transaction | Evidence and notes |
|---|---:|---:|---|---|

## Summary

- KSEF: [count]
- ✓: [count]
- X: [count]

## Missing or unresolved

[only X rows]
```

Include every cost-side debit. Keep ambiguous transactions in the table and explain the uncertainty. Keep summary counts synchronized with the rows.

Do not promote `X` to `✓` based only on a PDF with the same amount. State which fields were verified. Treat internal transfers, payroll, taxes, bank fees, and currency conversions according to the entity's accounting policy; when uncertain, mark them for accounting review rather than making a tax conclusion.

## Control Adjacent Months

Before matching a previous-month document to a current-month payment, check the previous month's statements:

- Already paid previously — do not reuse it.
- Issued previously and paid in the analyzed month — match it and place the local document in the previous-month subfolder.
- Unclear payment or service-period relationship — keep `X` or explicitly flag for accounting review.

Keep analyzed-month documents visible even when no matching bank debit exists, for example when fees were deducted from proceeds or payment occurred later. Search the following month only when the user asks or a service period or payment clearly crosses the boundary.

A pro forma is not a final invoice. Keep the payment unresolved until a final accounting document or other authoritative evidence exists.

## Build the Outside-KSeF Pack

Create:

```text
do_wyslania_ksiegowej_poza_ksef/
do_wyslania_ksiegowej_poza_ksef/poprzedni_miesiac_dotyczy_biezacego/
do_wyslania_ksiegowej_poza_ksef.zip
```

Copy verified local invoices, receipts, and other requested accounting documents that are not in KSeF. Include prior-month documents only when evidence shows they belong to the analyzed month's settlement.

Never copy KSeF documents or XML, bank statements, sales reports, unrelated files, or documents already paid in the previous month.

Create `_UWAGI.txt` only for documents requiring review. Record the filename, related payment, verified buyer fields, and reason for uncertainty. Refresh only generated pack contents; never delete or modify source documents.

## Validate and Finish

Before closing:

1. Reconcile report row counts against all cost-side debits by account and currency.
2. Verify every `✓` outside-KSeF document is present in the pack.
3. Verify every review item is described in `_UWAGI.txt`.
4. Confirm no KSeF document or XML is in the pack.
5. Rebuild and inspect the ZIP contents.
6. Recheck `X` rows after new evidence appears.

Treat the report as the primary deliverable. In the final response, provide paths to the report, pack, and ZIP, status counts, and the remaining unresolved items.
